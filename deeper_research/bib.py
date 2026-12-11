"""Regenerate bib/<topic>.bib from the paper IDs in surveys/<topic>.md.

Usage: uv run python -m deeper_research.bib <topic>

The survey's Coreset section is the source of truth; the pool
has no bib entries. Every coreset ID gets an entry, and entries for IDs no longer
in it are dropped, so survey and bib
cannot drift apart. Existing entries are kept verbatim, which keeps citation
keys stable across regenerations; only missing IDs are fetched: from the arXiv
API, or for a paper without an arXiv ID (CorpusId:<n>) from the Semantic Scholar Graph API. Where the
arXiv API fails after its retries, or leaves a paper out, that paper's entry is read from its arXiv
abstract page instead, whose citation metadata is arXiv's own, and a note says how many: the API is one
host, which can be down or refuse one, while the pages are the site the full texts come from. An
entry carries `eprint` for an arXiv paper and `corpusid` for any other, which is how
deeper_research/check.py matches it.
Run deeper_research/check.py afterwards.
"""

import html
import re
import sys
import time
import urllib.error
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, cast

from deeper_research.check import ARXIV_ID, ROOT, bib_ids, link, row_id, sections, table_rows
from deeper_research.net import ARXIV_API_PAUSE, MIN_RETRIES, TRANSIENT, arxiv_site_turn, get_json, request, time_left

API = "https://export.arxiv.org/api/query?max_results=100&id_list="
NS = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
STOP = {"a", "an", "the", "on", "of", "in", "for", "to", "and", "is", "are", "do", "does", "can", "how", "when", "why"}


def survey_ids(topic: str) -> list[str]:
    """Return the IDs of the survey's coreset rows, in table order, each once; exit if there is no coreset."""
    # The bib covers the coreset only, so read the Coreset section and not
    # the pool below it. Preserve table order, so the bib reads in the
    # same order as the survey. A row's ID is its first link, as deeper_research/check.py reads it; a later link in
    # the row, say to a paper it cites, is not a coreset paper.
    path = ROOT / "surveys" / f"{topic}.md"
    if not path.exists():
        sys.exit(f"surveys/{topic}.md does not exist; there is no coreset to write a bib for")
    secs = sections(path.read_text())
    if "Coreset" not in secs:
        sys.exit(
            f"surveys/{topic}.md has no `## Coreset` section; add the five section headings first (docs/formats.md)"
        )
    # The filter drops rows without an ID, so every ID listed is a str.
    return cast(
        "list[str]",
        list(
            dict.fromkeys(
                row_id(line) for h, _, _, line in table_rows(secs["Coreset"]) if h and h[0] == "paper" and row_id(line)
            )
        ),
    )


def existing_entries(path: Path) -> dict[str, str]:
    """Return the bib file's entries, keyed by the paper ID each carries, verbatim; empty if there is no file."""
    if not path.exists():
        return {}
    entries = {}
    for chunk in re.split(r"\n(?=@)", path.read_text()):
        found = bib_ids(chunk)
        if chunk.startswith("@") and found:
            entries[found[0]] = chunk.strip()
    return entries


def drop(topic: str, ids: list[str]) -> list[str]:
    """Drop the entries of `ids` from the topic's bib file, keeping its header and the other entries verbatim.

    For deeper_research/assign.py `remove`, which deletes a paper's coreset row: the coreset and the bib stay in
    parity without a fetch. Returns the IDs whose entries were dropped.
    """
    path = ROOT / "bib" / f"{topic}.bib"
    have = existing_entries(path)
    gone = [i for i in ids if i in have]
    if gone:
        lines = path.read_text().splitlines(keepends=True)
        header = "".join(lines[: next((n for n, line in enumerate(lines) if not line.startswith("%")), len(lines))])
        path.write_text(header + "\n" + "\n\n".join(e for i, e in have.items() if i not in gone) + "\n")
    return gone


def fetch(ids: list[str]) -> dict[str, dict[str, Any]]:
    """Return metadata for arXiv papers from the arXiv API, keyed by arXiv ID."""
    # arXiv throttles bursts with transient 406/429/503 responses, so retry
    # with backoff before treating a batch as failed.
    _, _, body = request(
        API + urllib.parse.quote(",".join(ids), safe=",/."),
        headers={"User-Agent": "deeper-research bib tool"},
        attempts=4,
        wait=lambda a: 5 * 2**a,
        transient=TRANSIENT | {406},
        timeout=60,
    )
    # The XML is the arXiv API's answer to a fixed https query.
    root = ET.fromstring(body)  # noqa: S314
    out: dict[str, dict[str, Any]] = {}
    for e in root.findall("a:entry", NS):
        # The casts are for mypy alone: the code takes every field below to be present in each entry.
        aid = cast(
            "re.Match[str]", re.search(rf"abs/({ARXIV_ID})", cast("str", cast("ET.Element", e.find("a:id", NS)).text))
        ).group(1)
        out[aid] = {
            "title": " ".join(cast("str", cast("ET.Element", e.find("a:title", NS)).text).split()),
            "authors": [cast("ET.Element", a.find("a:name", NS)).text for a in e.findall("a:author", NS)],
            "published": cast("ET.Element", e.find("a:published", NS)).text,
            "category": cast("ET.Element", e.find("x:primary_category", NS)).attrib["term"],
            "journal_ref": (
                cast("ET.Element", e.find("x:journal_ref", NS)).text
                if e.find("x:journal_ref", NS) is not None
                else None
            ),
        }
    return out


ABS = "https://arxiv.org/abs/"
META = re.compile(r'<meta name="citation_(title|author|date|arxiv_id)" content="([^"]*)"')
PRIMARY = re.compile(r'class="primary-subject">[^<]*\(([^()<]+)\)')
# The report number's cell has the same class, and comes first: anchor on the label.
JREF = re.compile(r'Journal&nbsp;reference:</td>\s*<td class="tablecell jref">([^<]*)</td>')


def parse_abs(page: str, aid: str) -> dict[str, Any] | None:
    """Return an arXiv abstract page's metadata in `fetch`'s form, or None where it lacks any, or is another paper's.

    The page's `citation_*` meta tags are arXiv's own record: the authors in full, as "Last, First", and the first
    version's date, as the API gives `published`; the primary category and the authors' journal-ref are in its body.
    """
    fields: dict[str, list[str]] = {}
    for name, value in META.findall(page):
        fields.setdefault(name, []).append(html.unescape(value))
    if not fields.get("title") or not fields.get("author") or not fields.get("date"):
        return None
    if fields.get("arxiv_id", [aid])[0] != aid:  # a redirect to another paper's page
        return None
    primary, jref = PRIMARY.search(page), JREF.search(page)
    return {
        "title": " ".join(fields["title"][0].split()),
        "authors": [" ".join(reversed(a.split(", ", 1))) for a in fields["author"]],
        "published": fields["date"][0].replace("/", "-"),
        "category": primary.group(1).strip() if primary else None,
        "journal_ref": " ".join(html.unescape(jref.group(1)).split()) if jref else None,
    }


PAGE_TIMEOUT = 60  # seconds for one abstract page
RERUN = 4  # the exit status of a run stopped by its time budget, as deeper_research/fulltext.py's
# The longest one page can take before net.request gives up near the deadline: the attempts it always makes, each up
# to PAGE_TIMEOUT, and the waits between them (10 and 20 s); with arxiv.org's 15 s turn, the margin a page needs.
WORST_PAGE = (MIN_RETRIES + 1) * PAGE_TIMEOUT + 30 + 15


def fetch_abs(ids: list[str]) -> tuple[dict[str, dict[str, Any]], list[str]]:
    """Metadata for arXiv papers from their abstract pages, one request each, 15 seconds apart, and what failed.

    A page that is missing or refused (an HTTP error) leaves its paper out, for `main` to report as unresolved. A page
    that still fails after its retries means the site itself is failing: no more pages are tried, so the script ends
    within the time a step has, rather than retrying page after page. Nor is a page tried once the time a step has is
    nearly spent: running the script again fetches only the entries still missing.
    """
    out: dict[str, dict[str, Any]] = {}
    problems: list[str] = []
    for n, aid in enumerate(ids):
        if n and time_left() < WORST_PAGE:
            problems.append(f"time budget reached; {len(ids) - n} more pages not tried: run bib again to continue")
            break
        arxiv_site_turn()  # arxiv.org's robots.txt: 15 s between requests, across runs
        try:
            _, _, body = request(ABS + aid, headers={"User-Agent": "deeper-research bib tool"}, timeout=PAGE_TIMEOUT)
        except urllib.error.HTTPError as e:
            problems.append(f"{aid}: HTTP {e.code}")
            continue
        except urllib.error.URLError as e:  # a GaveUpError: the site is failing, not the page
            problems.append(f"{aid}: {e.reason}; {len(ids) - n - 1} more pages not tried")
            break
        meta = parse_abs(body.decode("utf-8", "replace"), aid)
        if meta:
            out[aid] = meta
        else:
            problems.append(f"{aid}: no citation metadata for this ID on the page")
    return out, problems


def fetch_arxiv(ids: list[str]) -> tuple[dict[str, dict[str, Any]], str | None, int, list[str]]:
    """Metadata for arXiv papers: (entries, why the API failed or None, how many came from pages, the pages' problems).

    From the API, 50 IDs a request, three seconds apart; once a request fails after its retries, no more are sent. Any
    paper the API did not answer for, failed or not, is read from its abstract page instead.
    """
    out: dict[str, dict[str, Any]] = {}
    failed: str | None = None
    for i in range(0, len(ids), 50):
        try:
            out.update(fetch(ids[i : i + 50]))
        except urllib.error.URLError as e:  # an HTTPError, such as a 403, or a GaveUpError
            failed = f"HTTP {e.code}" if isinstance(e, urllib.error.HTTPError) else str(e.reason)
            break
        time.sleep(ARXIV_API_PAUSE)  # arXiv API etiquette: one request every 3 seconds
    pages, problems = fetch_abs([x for x in ids if x not in out])
    out.update(pages)
    return out, failed, len(pages), problems


S2_META = (
    "https://api.semanticscholar.org/graph/v1/paper/batch?fields=title,authors,year,venue,publicationDate,externalIds"
)


def fetch_s2(ids: list[str]) -> dict[str, dict[str, Any]]:
    """Metadata for papers without an arXiv ID (CorpusId:<n>), from the Semantic Scholar Graph API."""
    out: dict[str, dict[str, Any]] = {}
    for i in range(0, len(ids), 100):
        batch = ids[i : i + 100]
        for pid, rec in zip(batch, get_json(S2_META, {"ids": batch}), strict=False):
            if not rec or not rec.get("title") or not rec.get("authors"):
                continue
            out[pid] = {
                "title": " ".join(rec["title"].split()),
                "authors": [a["name"] for a in rec["authors"]],
                "published": rec.get("publicationDate") or f"{rec.get('year') or '0000'}-00-00",
                "venue": rec.get("venue") or "",
                "doi": (rec.get("externalIds") or {}).get("DOI"),
            }
    return out


def make_key(meta: dict[str, Any], taken: set[str]) -> str:
    """Return a citation key not yet in `taken`, first author, year and first title word, and add it to `taken`."""
    last = re.sub(r"[^a-z]", "", meta["authors"][0].split()[-1].lower())
    words = [w for w in re.findall(r"[a-z0-9]+", meta["title"].lower()) if w not in STOP]
    base = f"{last}{meta['published'][:4]}{words[0] if words else ''}"
    key, n = base, 1
    while key in taken:
        n += 1
        key = f"{base}{chr(ord('a') + n - 1)}"
    taken.add(key)
    return key


def entry(aid: str, meta: dict[str, Any], key: str) -> str:
    """Return the BibTeX entry for a paper from its fetched metadata."""
    if aid.startswith("CorpusId:"):
        fields = [("title", meta["title"]), ("author", " and ".join(meta["authors"])), ("year", meta["published"][:4])]
        if meta["published"][5:7] not in ("", "00"):
            fields.append(("month", meta["published"][5:7]))
        if meta["venue"]:
            fields.append(("note", meta["venue"]))
        if meta["doi"]:
            fields.append(("doi", meta["doi"]))
        fields += [("url", link(aid)), ("corpusid", aid.split(":")[1])]
        body = ",\n".join(f"  {k:<13} = {{{v}}}" for k, v in fields)
        return f"@misc{{{key},\n{body}\n}}"
    fields = [
        ("title", meta["title"]),
        ("author", " and ".join(meta["authors"])),
        ("year", meta["published"][:4]),
        ("month", meta["published"][5:7]),
        ("eprint", aid),
        ("archivePrefix", "arXiv"),
        ("primaryClass", meta["category"]),
        ("url", f"https://arxiv.org/abs/{aid}"),
    ]
    fields = [(k, v) for k, v in fields if v]  # an abstract page may lack a primary category
    if meta["journal_ref"]:
        fields.append(("note", " ".join(meta["journal_ref"].split())))
    body = ",\n".join(f"  {k:<13} = {{{v}}}" for k, v in fields)
    return f"@misc{{{key},\n{body}\n}}"


def main(topic: str) -> int:
    """Write the topic's bib file, fetching only the entries it lacks.

    Returns RERUN if the time budget stopped the abstract pages, 1 if any entry had no metadata, else 0.
    """
    path = ROOT / "bib" / f"{topic}.bib"
    ids = survey_ids(topic)
    have = existing_entries(path)
    missing = [i for i in ids if i not in have]
    taken = {m.group(1) for c in have.values() for m in [re.match(r"@\w+\{([^,]+),", c)] if m}

    fetched: dict[str, dict[str, Any]] = {}
    on_arxiv = [i for i in missing if not i.startswith("CorpusId:")]
    from_arxiv, failed, pages, problems = fetch_arxiv(on_arxiv)
    fetched.update(from_arxiv)
    if failed or pages:
        print(
            f"note: {pages} of {len(on_arxiv)} arXiv entries read from their abstract pages"
            + (f", since the arXiv API failed ({failed})" if failed else ", since the arXiv API left them out")
        )
    if problems:
        print(f"note: abstract pages not read: {'; '.join(problems)}")
    fetched.update(fetch_s2([i for i in missing if i.startswith("CorpusId:")]))
    unresolved = [i for i in missing if i not in fetched]
    for pid in missing:
        if pid in fetched:
            have[pid] = entry(pid, fetched[pid], make_key(fetched[pid], taken))

    dropped = sorted(set(have) - set(ids))
    header = (
        f"% BibTeX for surveys/{topic}.md\n"
        f"% Generated by deeper_research/bib.py from the arXiv API, and from Semantic Scholar for papers\n"
        f"% without an arXiv ID; regenerated {time.strftime('%Y-%m-%d')}.\n"
        "% `note` carries the arXiv journal-ref where the authors supplied one; the survey\n"
        "% table records peer-reviewed venues as reported by Semantic Scholar.\n"
    )
    path.write_text(header + "\n" + "\n\n".join(have[i] for i in ids if i in have) + "\n")
    print(
        f"bib: {len(ids) - len(unresolved)} entries ({len(missing) - len(unresolved)} fetched, {len(dropped)} dropped)"
    )
    if any(p.startswith("time budget reached") for p in problems):
        print(f"rerun:   {len(unresolved)} entries not fetched yet; run bib again, which fetches only these")
        return RERUN
    if unresolved:
        print(f"FAIL  no metadata returned for: {unresolved}")
        return 1
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__.strip())
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
