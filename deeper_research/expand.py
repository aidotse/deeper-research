"""Collect expansion's candidates by script, onto a screening sheet for agents to judge (docs/process.md, "Step 2").

Usage:
  uv run python -m deeper_research.expand collect <topic>
  uv run python -m deeper_research.expand collect <topic> [--targeted <id>[,<id> ...]] --query "<theme>" --why "<why>"
  uv run python -m deeper_research.expand judge <topic> < lines      (one `<s2><TAB>yes|no|maybe<TAB><reason>` per line)
  uv run python -m deeper_research.expand verdicts <topic>

`collect`, on a pass's first expansion, reads the seeds, the frontier candidates and the themes from the latest pass's
`Orientation` line, and calls the Semantic Scholar Graph API:

  backward   the references of every seed and frontier candidate
  forward    every citer of every seed and frontier candidate
  search     one search per theme, on the bulk search endpoint: the theme as an exact phrase in a paper's title or
             abstract (stemmed, so "model collapse" also matches "modeling collapse"), keeping the SEARCH_LIMIT (50)
             most-cited matches. The relevance search endpoint ranks by relevance, but refused every unauthenticated
             call for hours on 2026-10-13, while the bulk endpoint answered. A theme that is a description rather than
             a phrase papers use may match nothing; the `Expansion` line gives each theme's matches.

Both traversals come from the batch endpoint, up to 500 papers per call. A list shorter than the paper's own count is
paged from the paper's references or citations endpoint instead, up to that endpoint's limit (about 10,000), where the
traversal is marked `capped`. With `--query` and `--why`, for a targeted expansion in step 3, it searches the region's
theme and, with `--targeted`, traverses backward from the papers given, which are the region's. The region is named by
the first paper given, or, for an expected theme with no cluster and so no papers, by the theme.

It does not put on the screening sheet a candidate already in the pool, by ID or by title (a second record of a pool
paper, such as its venue version); one already in graphs/<topic>/rejected.md, by ID or by title; one already on the
sheet, by ID or by title; a second record of another new candidate, by ID or by title, keeping the one with an arXiv ID;
one Semantic Scholar does not know; or one with nothing to screen from, which is not screened from its title alone.
Titles match by check.same_title, through screen.Papers. A kept record without an abstract (an abstract with no
letter, or a stub such as `and`, counts as none) takes one from another record of the paper; else from its arXiv
record, fetched by `ARXIV:<id>` (arxiv_texts); else it shows Semantic Scholar's tldr, labelled by screen.TLDR. With
none, it is `no abstract`. A record with arXiv's DOI has that arXiv ID (check.arxiv_of). It records every source's
full result, and which candidates it did not put on the sheet and why, in graphs/<topic>/expand.json, and appends the
rest to the screening sheet graphs/<topic>/expand-screen.md, one numbered row each, with title and abstract. The sheet
only grows: a row keeps its number and its verdict. Rerunning a collection in the same pass replaces its record and
appends only what is new, and any candidate of expand.json that has lost its row gets it back.

Progress is saved in expand.json after every batch and every search. If the Graph API stays busy past its retries,
`collect` stops and says so, and the same command run again resumes where it stopped.

`judge` writes screening verdicts into the sheet. It is the shared judge of deeper_research/screen.py, which says what
it refuses, and it locks the sheet while it writes, so that agents judging disjoint rows may run at once; `collect`
takes the same lock to append. Then `uv run python -m deeper_research.assign add-expand <topic>` adds each `yes` to the
pool, records each `no` in rejected.md, and prints the log's `Expansion` line.

`verdicts` prints the sheet without its abstracts, one line per row (number, title, verdict, reason), for the agent that
reconciles the verdicts before the add step (docs/process.md, "Reconciling the verdicts").

Calls go through `net`, which paces them to the rate limit and sends the S2_API_KEY key, which it requires; no other
key and no user identifier is sent.
"""

import fcntl
import http.client
import json
import re
import sys
import time
import urllib.error
import urllib.parse
from collections.abc import Callable
from pathlib import Path
from typing import Any, NoReturn, cast

from deeper_research.assign import pool_ids, rejected_papers, survey_path, topic_dir
from deeper_research.check import BARE_ID, ID, arxiv_of, s2_ref, sections
from deeper_research.net import get_json
from deeper_research.screen import (
    Papers,
    abstract_cell,
    clean,
    judge,
    judged,
    pool_titles,
    tldr_cell,
    verdict_table,
    verdicts,
)

ROOT = Path(__file__).resolve().parent.parent

API = "https://api.semanticscholar.org/graph/v1"
SEARCH_LIMIT = 50  # results kept per theme search, as Asta's relevance search returns by default
PAGE = 1000  # the most the references and citations endpoints return per call
BATCH = 500  # the most IDs the batch endpoint takes per call
LISTS = "citationCount,referenceCount,references.paperId,citations.paperId"
META = "title,abstract,externalIds,openAccessPdf,tldr"
# Why a collected paper was not put on the screening sheet. Not to be confused with a pool paper outside the coreset.
NOT_ON_SHEET = (
    "already in the pool",
    "rejected earlier",
    "already on the sheet",
    "another record",
    "not found",
    "no abstract",
)
SHEET = """# Expansion screening sheet

Candidates for `{topic}` from expansion, one numbered row each (`uv run python -m deeper_research.expand collect`). \
Mark `in scope` as
`yes` or `no`, with a reason of at least two words tied to the topic (`uv run python -m deeper_research.expand \
judge {topic}`).

| # | s2 | title | abstract | in scope | reason |
| -- | -- | -- | -- | -- | -- |
"""


# The parsed JSON of a Graph API response: an object, or a list of them for the batch endpoint.
def call(url: str, body: dict[str, Any] | None = None) -> Any:  # noqa: ANN401
    """`net.get_json`, which paces Graph API calls to the rate limit and retries a 429."""
    return get_json(url, body)


def orientation_parts(line: str) -> list[list[str]]:
    """(seeds, frontier candidates, themes) from an `Orientation` line, each in order and without repeats."""
    seeds: list[str]
    frontier: list[str]
    themes: list[str]
    seeds, frontier, themes = [], [], []
    for piece in line.split(";"):
        part = piece.strip()
        if part.startswith("seeds from the input:"):
            seeds = BARE_ID.findall(part)
        elif part.startswith("frontier candidates:"):
            frontier = BARE_ID.findall(part)
        elif part.startswith("themes:"):
            themes = re.findall(r'"([^"]+)"', part)
    return [list(dict.fromkeys(x)) for x in (seeds, frontier, themes)]


def latest_entry(topic: str) -> tuple[str, str]:
    """(date, Orientation line) of the retrieval log's latest pass entry."""
    # local: import cycle with gates
    from deeper_research.gates import log_entries  # noqa: PLC0415

    entries = log_entries(sections(survey_path(topic).read_text()).get("Retrieval log", ""))
    if not entries:
        sys.exit("the retrieval log has no pass entry; run steps 0 and 1 of docs/process.md first")
    return entries[-1]["date"], " ".join(entries[-1]["lines"].get("Orientation", []))


def paged(pid: str, direction: str) -> tuple[list[dict[str, Any]], bool]:
    """Every entry of one paper's references or citations list, from its own endpoint: (entries, capped)."""
    endpoint = "references" if direction == "backward" else "citations"
    out: list[dict[str, Any]]
    out, offset = [], 0
    while True:
        try:
            d = call(
                f"{API}/paper/{urllib.parse.quote(s2_ref(pid), safe=':')}/{endpoint}?fields=paperId&limit={PAGE}"
                f"&offset={offset}"
            )
        except urllib.error.HTTPError as e:
            if e.code == 400 and offset:
                return out, True  # past the endpoint's limit on offset plus limit
            raise
        out += d.get("data") or []
        if d.get("next") is None:
            return out, False
        offset = d["next"]


def traversal(pid: str, direction: str, rec: dict[str, Any] | None) -> dict[str, Any]:
    """A source record for one traversal, from the paper's batch record."""
    src: dict[str, Any] = {"kind": direction, "from": pid, "ids": [], "unresolved": 0}
    key, count, inner = (
        ("references", "referenceCount", "citedPaper")
        if direction == "backward"
        else ("citations", "citationCount", "citingPaper")
    )
    if not rec:
        src["error"] = "not found"
        print(f"  WARNING: Semantic Scholar does not know {pid}; nothing to traverse")
    else:
        items = [{inner: x} for x in rec.get(key) or []]
        if len(items) < (rec.get(count) or 0):
            items, capped = paged(pid, direction)
            if capped:
                src["capped"] = True
        for item in items:
            x = (item.get(inner) or {}).get("paperId")
            if x:
                src["ids"].append(x)
            else:
                src["unresolved"] += 1
    src["ids"] = list(dict.fromkeys(src["ids"]))
    src["returned"] = len(src["ids"])
    return src


def phrase(query: str) -> str:
    """The exact phrase a theme is searched as.

    A theme as the phrase searched: quotes dropped, whitespace collapsed; hyphens kept, which the endpoint matches.
    """
    return " ".join(query.replace('"', " ").split())


def search(query: str) -> dict[str, Any]:
    """One theme's search: the theme as an exact phrase in title or abstract, its SEARCH_LIMIT most-cited matches."""
    q = urllib.parse.quote('"' + phrase(query) + '"')
    d = call(f"{API}/paper/search/bulk?query={q}&fields=paperId&sort=citationCount:desc")
    ids = list(dict.fromkeys(p["paperId"] for p in (d.get("data") or [])[:SEARCH_LIMIT] if p.get("paperId")))
    return {
        "kind": "search",
        "endpoint": "search/bulk",
        "query": query,
        "ids": ids,
        "unresolved": 0,
        "returned": len(ids),
        "matched": d.get("total") or 0,
    }


def lite(rec: dict[str, Any] | None) -> dict[str, str | None] | None:
    """What a candidate keeps of its batch record: title, abstract, tldr and canonical IDs; None for a paper not found.

    An abstract with no letter, a stub, or a reference list, counts as none (screen.abstract_cell); the tldr is
    labelled as one (screen.tldr_cell).
    """
    if not rec or not rec.get("title"):
        return None
    ext = rec.get("externalIds") or {}
    return {
        "title": clean(rec["title"]),
        "abstract": abstract_cell(rec.get("abstract")),
        "tldr": tldr_cell(rec),
        "arxiv": arxiv_of(rec),
        "corpus": f"CorpusId:{ext['CorpusId']}" if ext.get("CorpusId") else None,
    }


# Any: the endpoint's parsed JSON, as `call` returns it
def arxiv_texts(
    fetch: Callable[[str, dict[str, Any] | None], Any], ids: list[str], api: str = API
) -> dict[str, list[str]]:
    """{arXiv ID: [abstract, tldr cell]} from each paper's arXiv record, fetched by `ARXIV:<id>` from `api`.

    For a candidate with an arXiv ID and no abstract on any of its records: its record may be a second record of the
    arXiv paper (an arXiv DOI and no abstract, check.ARXIV_DOI), and the arXiv record has one. An ID Semantic Scholar
    does not resolve gets two empty strings.
    """
    out = {a: ["", ""] for a in ids}
    for i in range(0, len(ids), BATCH):
        batch = ids[i : i + BATCH]
        recs = fetch(f"{api}/paper/batch?fields=abstract,tldr", {"ids": [f"ARXIV:{a}" for a in batch]})
        for a, rec in zip(batch, recs, strict=False):
            if rec:
                out[a] = [abstract_cell(rec.get("abstract")), tldr_cell(rec)]
    return out


def canonical(c: dict[str, Any]) -> str | None:
    """A candidate's canonical ID (docs/formats.md, "Paper IDs"): its arXiv ID, or failing that its corpus ID."""
    return cast("str | None", c.get("arxiv") or c.get("corpus"))


def pass_rounds(data: dict[str, Any], since: str) -> list[int]:
    """The indices of the rounds collected in the pass begun on `since`."""
    return [i for i, r in enumerate(data["rounds"]) if r["collected"] >= since]


def pass_candidates(data: dict[str, Any], since: str) -> set[str]:
    """The candidates first put on the sheet by a round of this pass."""
    rounds = set(pass_rounds(data, since))
    return {x for x, c in data["candidates"].items() if c.get("round") in rounds}


def append_rows(topic: str, data: dict[str, Any]) -> tuple[int, int, dict[str, tuple[str, str]]]:
    """Append a numbered row for every candidate in expand.json without one, under the sheet's lock."""
    sheet = topic_dir(topic) / "expand-screen.md"
    if not sheet.exists():
        sheet.write_text(SHEET.format(topic=topic))
    with open(sheet, "r+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)  # released when the file closes
        text = f.read()
        have = verdicts(text)
        missing = [x for x in data["candidates"] if x not in have]
        first = len(have) + 1
        c = data["candidates"]
        f.seek(0)
        f.write(
            text.rstrip("\n")
            + "\n"
            + "".join(
                f"| {n} | {x} | {c[x]['title']} | {c[x]['abstract']} |  |  |\n" for n, x in enumerate(missing, first)
            )
        )
        f.truncate()
    return first, len(missing), {**have, **dict.fromkeys(missing, ("", ""))}


def collect(  # noqa: C901
    topic: str, targeted: list[str] | None = None, query: str | None = None, why: str | None = None
) -> int:
    """Collect a round of candidates onto the sheet: the pass's first expansion, or with `query` a targeted one.

    Returns the exit status; exits with a message when there is nothing to collect from or the Graph API fails.
    """
    d = topic_dir(topic)
    since, line = latest_entry(topic)
    seeds, frontier, themes = orientation_parts(line)
    directions: tuple[str, ...]
    if query:
        # main passes a list of IDs, empty without --targeted, whenever it passes a query
        starts, directions, queries, kind = cast("list[str]", targeted), ("backward",), [query], "targeted"
    else:
        starts = list(dict.fromkeys(seeds + frontier))
        if not starts:
            sys.exit(
                "STOP: H14 — the latest `Orientation` line names neither seeds nor frontier candidates, so "
                'there is nothing to traverse from (docs/process.md, "When a pass ends")'
            )
        if any(not phrase(x) for x in themes):
            sys.exit("the latest `Orientation` line has an empty theme; each theme is a phrase to search")
        if not themes:
            sys.exit(
                'the latest `Orientation` line names no themes (`themes: "<phrase>", ...`), so there is nothing '
                "to search"
            )
        directions, queries, kind = ("backward", "forward"), themes, "first"
    region = (targeted[0] if targeted else f'"{query}"') if query else None
    key = [kind, region, query]
    d.mkdir(parents=True, exist_ok=True)
    path = d / "expand.json"
    data = json.loads(path.read_text()) if path.exists() else {"rounds": [], "candidates": {}}
    rounds, cands = data["rounds"], data["candidates"]
    part = data.get("partial")
    if not (part and part["key"] == key and part["since"] == since):
        part = data["partial"] = {"key": key, "since": since, "sources": {}, "meta": {}}
    elif part["sources"] or part["meta"]:
        print(f"resuming: {len(part['sources'])} source(s) and {len(part['meta'])} record(s) already fetched")

    def save() -> int:
        return path.write_text(json.dumps(data, indent=1))

    def busy(e: Exception) -> NoReturn:
        save()
        sys.exit(
            f"the Graph API failed after its retries ({e}). What was fetched is saved in {path.relative_to(ROOT)}: "
            "run the same command again to resume. If it fails again, the pass halts (H3)."
        )

    labels = [f"{k} {p}" for k in directions for p in starts] + [f"search {q}" for q in queries]
    # The same collection rerun in the same pass replaces its record; its candidates on the sheet stay its own.
    idx = next(
        (
            i
            for i in pass_rounds(data, since)
            if [rounds[i]["kind"], rounds[i].get("region"), rounds[i].get("query")] == key
        ),
        len(rounds),
    )
    try:
        todo = [p for p in starts if any(f"{k} {p}" not in part["sources"] for k in directions)]
        for i in range(0, len(todo), BATCH):
            batch = todo[i : i + BATCH]
            for p, rec in zip(
                batch, call(f"{API}/paper/batch?fields={LISTS}", {"ids": [s2_ref(x) for x in batch]}), strict=False
            ):
                for k in directions:
                    part["sources"][f"{k} {p}"] = traversal(p, k, rec)
                    print(f"{k} from {p}: {part['sources'][f'{k} {p}']['returned']}")
            save()
        for q in queries:
            # A search saved before the move to the bulk endpoint has no `endpoint`, and is run again.
            if "endpoint" not in part["sources"].get(f"search {q}", {}):
                part["sources"][f"search {q}"] = search(q)
                s = part["sources"][f"search {q}"]
                print(f'query "{q}": {s["returned"]} of {s["matched"]} matched')
                save()
        sources = [part["sources"][label] for label in labels]

        own = {x for x, c in cands.items() if c.get("round") == idx}
        on_sheet = {x for x in cands if x not in own}
        pool_json = d / "pool.json"
        in_pool_s2 = (
            {r["s2"] for r in json.loads(pool_json.read_text())["papers"].values()} if pool_json.exists() else set()
        )
        off_sheet: dict[str, list[str]] = {k: [] for k in NOT_ON_SHEET}
        todo = []
        for x in dict.fromkeys(x for s in sources for x in s["ids"]):
            if x in own:
                continue
            elif x in in_pool_s2:
                off_sheet["already in the pool"].append(x)
            elif x in on_sheet:
                off_sheet["already on the sheet"].append(x)
            else:
                todo.append(x)
        need = [x for x in todo if x not in part["meta"]]
        if need:
            print(f"fetching titles and abstracts of {len(need)} candidate(s)...")
        for i in range(0, len(need), BATCH):
            batch = need[i : i + BATCH]
            part["meta"].update(
                zip(batch, map(lite, call(f"{API}/paper/batch?fields={META}", {"ids": batch})), strict=False)
            )
            save()
    except (urllib.error.URLError, http.client.HTTPException, TimeoutError, ConnectionError) as e:
        busy(e)

    # Records of one paper (screen.Papers: a shared ID, or the same title by check.same_title) count as one candidate.
    pool, rej = Papers(pool_ids(topic), pool_titles(topic)), rejected_papers(topic)
    sheet, seen = Papers(), Papers()  # earlier rounds' rows; this round's papers, a rerun's own rows among them
    for x, c in cands.items():
        (sheet if x in on_sheet else seen).add(x, (c.get("arxiv"), c.get("corpus")), c["title"])
    paper: dict[str, str | None]
    keep: dict[str | None, str]
    abstract: dict[str | None, str]
    tldr: dict[str | None, str]
    # candidate -> the paper it is a record of; paper -> the record kept: the first with an arXiv ID, else the first;
    # and paper -> the first abstract, and the first tldr, any of its records has.
    # A rerun's own row is kept already, so a match to it is not put on the sheet again.
    paper, keep, abstract, tldr = {}, {}, {}, {}
    for x in todo:
        m = part["meta"].get(x)
        if m:
            found, paper[x] = seen.find((m["arxiv"], m["corpus"]), m["title"])
            if not found:
                seen.add(x, (m["arxiv"], m["corpus"]), m["title"])
                paper[x] = keep[x] = x
            elif paper[x] in keep and m["arxiv"] and not part["meta"][keep[paper[x]]]["arxiv"]:
                keep[paper[x]] = x
            if m["abstract"]:
                abstract.setdefault(paper[x], m["abstract"])
            if m.get("tldr"):
                tldr.setdefault(paper[x], cast("str", m["tldr"]))
    # Why a candidate is not put on the sheet, short of an abstract; None for one that goes on it if it has one.
    off_reason: dict[str, str | None] = {}
    for x in todo:
        m = part["meta"].get(x)
        ids = (m["arxiv"], m["corpus"]) if m else ()
        if not m:
            off_reason[x] = "not found"
        elif pool.find(ids, m["title"])[0]:
            off_reason[x] = "already in the pool"
        elif rej.find(ids, m["title"])[0]:
            off_reason[x] = "rejected earlier"
        elif sheet.find(ids, m["title"])[0]:
            off_reason[x] = "already on the sheet"
        elif keep.get(paper[x]) != x:
            off_reason[x] = "another record"
        else:
            off_reason[x] = None
    # A paper bound for the sheet with no abstract on any record, but an arXiv ID: the abstract of its arXiv record,
    # which may be another record than any collected (arxiv_texts). Saved with the progress, so that a resumed run
    # does not fetch it again.
    arx = part.setdefault("arxiv", {})
    want = sorted(
        {
            a
            for x, reason in off_reason.items()
            if reason is None and not abstract.get(paper[x]) and (a := part["meta"][x]["arxiv"])
        }
        - set(arx)
    )
    if want:
        print(f"fetching the arXiv records of {len(want)} candidate(s) with no abstract...")
        try:
            arx.update(arxiv_texts(call, want))
        except (urllib.error.URLError, http.client.HTTPException, TimeoutError, ConnectionError) as e:
            busy(e)
        save()
    for pid, x in keep.items():
        a_abstract, a_tldr = arx.get(part["meta"][x]["arxiv"] or "", ["", ""])
        if a_abstract:
            abstract.setdefault(pid, a_abstract)
        if a_tldr:
            tldr.setdefault(pid, a_tldr)
    new: list[str] = []
    for x, reason in off_reason.items():
        m = part["meta"].get(x)
        if reason or not m:
            off_sheet[reason or "not found"].append(x)
        elif not (text := m["abstract"] or abstract.get(paper[x]) or tldr.get(paper[x])):
            # Not screened from its title alone, which too often misleads (the user's decision, 2026-11-10).
            off_sheet["no abstract"].append(x)
        else:
            # The abstract: its own, another record's, its arXiv record's; failing all, the labelled tldr (2026-11-12).
            cands[x] = dict(m, abstract=text, round=idx)
            new.append(x)
    record = {
        "collected": time.strftime("%Y-%m-%d"),
        "kind": kind,
        "region": region,
        "query": query,
        "why": why,
        "sources": sources,
        "not on the sheet": off_sheet,
    }
    if idx < len(rounds):
        rounds[idx] = record
    else:
        rounds.append(record)
    del data["partial"]
    save()
    first, added, v = append_rows(topic, data)
    print("not put on the sheet: " + ", ".join(f"{k} {len(x)}" for k, x in off_sheet.items()))
    print(
        f"wrote {path.relative_to(ROOT)}; {len(new)} new candidate(s); appended {added} row(s) to "
        f"graphs/{topic}/expand-screen.md" + (f", numbered {first} to {first + added - 1}" if added else "")
    )
    print(
        f"unjudged on the sheet: {sum(1 for a, r in v.values() if not judged(a, r))} of {len(v)}; next, have them "
        f'screened in blocks of at most 100 rows (docs/dispatch.md, "Screening"), then run '
        f"`uv run python -m deeper_research.assign add-expand {topic}`"
    )
    return 0


def expansion_line(data: dict[str, Any], verdict_of: dict[str, tuple[str, str]], since: str) -> str:
    """The log's `Expansion` line for the pass begun on `since`.

    The log's `Expansion` line, from expand.json and the sheet's verdicts, over the rounds of the pass begun on
    `since`. Each round is one part; a targeted round opens with `targeted, <region> (<why>):`.
    """
    parts: list[str] = []
    for i, r in enumerate(data["rounds"]):
        if r["collected"] < since:
            continue
        src = r["sources"]
        bits: list[str] = []
        for kind in ("backward", "forward"):
            items = [s for s in src if s["kind"] == kind]
            if items:
                bits.append(
                    f"{kind} from "
                    + ", ".join(
                        f"{s['from']} ({s['returned']}"
                        + (f", {s['error']}" if s.get("error") else "")
                        + (", capped" if s.get("capped") else "")
                        + ")"
                        for s in items
                    )
                )
        items = [s for s in src if s["kind"] == "search"]
        if items:
            bits.append(
                "queries "
                + ", ".join(
                    f'"{s["query"]}" ({s["returned"]}' + (f" of {s['matched']}" if "matched" in s else "") + ")"
                    for s in items
                )
            )
        mine = [x for x, c in data["candidates"].items() if c.get("round") == i]
        said = [verdict_of.get(x, ("", ""))[0] for x in mine]
        unique = len({x for s in src for x in s["ids"]})
        bits.append(
            f"{unique} unique, not put on the sheet: "
            + ", ".join(f"{k} {len(r['not on the sheet'][k])}" for k in NOT_ON_SHEET)
            + f"; {sum(s.get('unresolved', 0) for s in src)} without a paper ID"
        )
        bits.append(
            f"screened {len(mine)}: in scope {sum(v.startswith('yes') for v in said)}, rejected "
            f"{sum(v.startswith('no') for v in said)}"
        )
        text = "; ".join(bits)
        parts.append(
            f"targeted, {r['region']} ({r.get('why') or 'no reason given'}): {text}"
            if r["kind"] == "targeted"
            else text
        )
    return "- **Expansion:** " + "; ".join(parts)


def main(argv: list[str]) -> int:
    """Run the command line; returns the exit status."""
    if len(argv) < 2 or argv[0] not in ("collect", "judge", "verdicts"):
        print(__doc__.strip())
        return 2
    topic = argv[1]
    if not survey_path(topic).exists():
        sys.exit(f"surveys/{topic}.md does not exist; run steps 0 and 1 of docs/process.md first")
    if argv[0] in ("judge", "verdicts"):
        if len(argv) != 2 or (argv[0] == "judge" and sys.stdin.isatty()):
            print(__doc__.strip())
            return 2
        run = judge if argv[0] == "judge" else verdict_table
        return run(topic_dir(topic) / "expand-screen.md", f"`uv run python -m deeper_research.expand collect {topic}`")
    opts: dict[str, str] | None
    try:
        opts = {argv[i]: argv[i + 1] for i in range(2, len(argv), 2)}
    except IndexError:
        opts = None
    if (
        opts is None
        or set(opts) - {"--targeted", "--query", "--why"}
        or (opts and not {"--query", "--why"} <= set(opts))
        or not all(opts.values())
    ):
        print(__doc__.strip())
        return 2
    if opts:
        ids = [x.strip() for x in opts.get("--targeted", "").split(",") if x.strip()]
        bad = [x for x in ids if not ID.match(x)]
        if bad or ("--targeted" in opts and not ids):
            sys.exit(f"--targeted takes canonical paper IDs, comma-separated; got {bad or 'none'}")
        if not phrase(opts["--query"]):
            sys.exit("--query takes a theme to search as a phrase; got an empty one")
        return collect(topic, ids, opts["--query"], opts["--why"])
    return collect(topic)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
