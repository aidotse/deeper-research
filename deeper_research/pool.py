"""Fetch the metadata a topic's clustering needs, straight from the Semantic Scholar API.

Usage: uv run python -m deeper_research.pool <topic> [--refresh]

For every paper in surveys/<topic>.md (coreset and pool), by arXiv ID or CorpusId, fetches its publication date,
citation count, full reference list (as Semantic Scholar paper IDs, not only arXiv IDs within the set) and its SPECTER2
embedding. Writes them to the pool sidecar graphs/<topic>/pool.json, saving after every batch of 100, so a failed run
keeps what it fetched. Each record carries the date it was fetched. Later runs fetch only papers missing from the file;
--refresh refetches all.

For a coreset survey, it then fills the Pool table's `year`, `citations` and `cites` columns from that data, so they
are never filled by hand. `cites` lists the other pool papers each paper cites. A legacy survey has no Pool table and
is left untouched.

Each record also keeps the paper's arXiv ID where Semantic Scholar knows it, from `externalIds` or an open-access PDF
on arXiv, which deeper_research/check.py uses to catch a CorpusId row for a paper that has an arXiv ID. A record fetched
before it kept the arXiv ID has no `arxiv` key; each run backfills that key and `corpus` for such records, by one light
call per 100 papers, and leaves the rest of the record, and its fetch date, as it was. It ends by printing the retrieval
log's `Pool` line: the papers in scope, how many of them have an arXiv ID, and the fetch dates.

Every run reads each record's references through pool.json's `aliases`, {merged record's S2 ID: kept record's S2 ID},
which deeper_research/assign.py `merge` writes: a reference to a merged record counts as one to the kept paper, for
`cites`, the in-degree and the clustering. The references as fetched stay in `refs_fetched`, and are what every run
rewrites from, so an alias whose merged record is again a pool paper no longer applies, and nothing is lost. Aliases are
a decision, not fetched data, so they survive --refresh, and apply to every record fetched later.

This runs outside any model's context, so it costs no tokens.

Calls go through `net`, which paces them to the rate limit and sends the S2_API_KEY key, which it requires; no other
key and no user identifier is sent.
"""

import json
import sys
import time
from collections.abc import Callable, Iterable
from typing import Any, cast

from deeper_research.check import ARXIV_ONLY, LINK, ROOT, arxiv_of, cells_of, s2_ref, sections
from deeper_research.graph import parse, topic_dir
from deeper_research.net import get_json

FIELDS = (
    "externalIds,openAccessPdf,publicationDate,year,citationCount,referenceCount,references.paperId,authors,"
    "embedding.specter_v2"
)
S2_BATCH = f"https://api.semanticscholar.org/graph/v1/paper/batch?fields={FIELDS}"
S2_IDS = "https://api.semanticscholar.org/graph/v1/paper/batch?fields=externalIds,openAccessPdf,authors"

# A paper's record in pool.json, as `fetch` writes it.
type Record = dict[str, Any]
# Called with each batch of {paper id: record} as it arrives.
type Saver = Callable[[dict[str, Record]], None]


def fetch(ids: list[str], save: Saver) -> None:
    """Fetch in batches of 100, passing each batch's records to `save` as soon as it arrives."""
    for i in range(0, len(ids), 100):
        batch = ids[i : i + 100]
        # net paces Graph API calls to the rate limit and retries a 429.
        data = get_json(S2_BATCH, {"ids": [s2_ref(a) for a in batch]})
        out: dict[str, Record]
        today, out = time.strftime("%Y-%m-%d"), {}
        for aid, rec in zip(batch, data, strict=False):
            if rec is None:
                continue
            emb = rec.get("embedding") or {}
            ext = rec.get("externalIds") or {}
            out[aid] = {
                "s2": rec.get("paperId"),
                "arxiv": arxiv_of(rec),
                "corpus": f"CorpusId:{ext['CorpusId']}" if ext.get("CorpusId") else None,
                "date": rec.get("publicationDate"),
                "year": rec.get("year"),
                "citations": rec.get("citationCount"),
                "reference_count": rec.get("referenceCount"),
                "refs": sorted({x["paperId"] for x in rec.get("references") or [] if x.get("paperId")}),
                "authors": author_ids(rec),
                "embedding_model": emb.get("model"),
                "embedding": [round(v, 5) for v in emb.get("vector") or []],
                "fetched": today,
            }
        save(out)
        print(f"  {min(i + 100, len(ids))}/{len(ids)}")


def resolve(aliases: dict[str, str], s2: str) -> str:
    """The Semantic Scholar ID that `s2` stands for: itself, or, following `aliases`, the record it was merged into."""
    seen = {s2}
    while s2 in aliases and aliases[s2] not in seen:
        s2 = aliases[s2]
        seen.add(s2)
    return s2


def apply_aliases(records: dict[str, Record], aliases: dict[str, str], in_pool: set[str] | None = None) -> int:
    """Point every record's references to a merged record at the record it was merged into; returns records changed.

    deeper_research/assign.py `merge` records {merged record's S2 ID: kept record's S2 ID}. A paper citing either
    version of one work then cites the kept paper, for `cites`, the in-degree and the reference similarity alike. A
    paper's reference to itself, as one version citing the other, is dropped. The references as fetched are kept in
    `refs_fetched` and always rewritten from, so that the change can be undone: an alias whose merged record is again a
    pool paper (`in_pool`, its S2 IDs) no longer applies, and a record no alias touches gets its fetched references
    back.
    """
    active = {k: v for k, v in aliases.items() if k not in (in_pool or set())}
    changed = 0
    for rec in records.values():
        fetched: list[str] = rec.get("refs_fetched") or rec.get("refs") or []
        refs = sorted({resolve(active, x) for x in fetched} - {rec.get("s2")})
        if refs == fetched:
            if "refs_fetched" in rec:
                rec["refs"] = rec.pop("refs_fetched")
                changed += 1
            continue
        if refs != rec.get("refs") or "refs_fetched" not in rec:
            rec["refs_fetched"], rec["refs"] = fetched, refs
            changed += 1
    return changed


def author_ids(rec: dict[str, Any]) -> list[str | None]:
    """A Semantic Scholar record's author IDs, in order; None for an author without an ID, who still counts."""
    return [a.get("authorId") or None for a in rec.get("authors") or []]


def backfill(ids: list[str], records: dict[str, Record], save: Saver) -> None:
    """Add the arXiv and corpus IDs and the author IDs to older records, in batches of 100.

    Add `arxiv`, `corpus` and `authors` to records fetched before they were kept, changing nothing else: the citations,
    references and embedding stay those the clustering was computed from. A paper Semantic Scholar does not return is
    left without `arxiv`, to be tried again on the next run, but given no authors, so that it is not asked for them on
    every run.
    """
    for i in range(0, len(ids), 100):
        batch = ids[i : i + 100]
        out: dict[str, Record] = {}
        for aid, rec in zip(batch, get_json(S2_IDS, {"ids": [s2_ref(a) for a in batch]}), strict=False):
            if rec is None:
                if "authors" not in records[aid]:
                    out[aid] = dict(records[aid], authors=[])
                continue
            ext = rec.get("externalIds") or {}
            corpus = f"CorpusId:{ext['CorpusId']}" if ext.get("CorpusId") else None
            out[aid] = dict(
                records[aid], arxiv=arxiv_of(rec), corpus=records[aid].get("corpus") or corpus, authors=author_ids(rec)
            )
        save(out)
        print(f"  {min(i + 100, len(ids))}/{len(ids)}")


def fetched_range(records: dict[str, Record], ids: Iterable[str]) -> str:
    """The fetch dates of the given papers' records: one date, `<first> to <last>`, or `unknown` if none has one."""
    dates = sorted(cast("set[str]", {records[a].get("fetched") for a in ids if a in records} - {None}))
    return "unknown" if not dates else dates[0] if len(dates) == 1 else f"{dates[0]} to {dates[-1]}"


def fill_pool(topic: str, records: dict[str, Record]) -> int | None:  # noqa: C901
    """Rewrite the Pool table's year, citations and cites cells in place. Returns the number of rows changed."""
    path = ROOT / "surveys" / f"{topic}.md"
    lines = path.read_text().splitlines(keepends=True)
    s2_to_id = {r["s2"]: a for a, r in records.items() if r.get("s2")}
    header: list[str] | None
    rows: list[tuple[int, str, list[str]]]
    in_pool, header, changed, rows = False, None, 0, []
    for i, line in enumerate(lines):
        if line.startswith("## "):
            in_pool, header = line[3:].strip() == "Pool", None
            continue
        if not in_pool or not line.startswith("|"):
            header = None if in_pool and not line.startswith("|") else header
            continue
        if header is None:
            header = cells_of(line.rstrip("\n"))
            continue
        if line.startswith(("| --", "|--")):
            continue
        m = LINK.search(line)
        if m:
            rows.append((i, m.group(1), header))
    pool_ids = {aid for _, aid, _ in rows}
    for i, aid, header in rows:
        rec = records.get(aid)
        if rec is None:
            continue
        cells = cells_of(lines[i].rstrip("\n"))
        new = dict(zip(header, cells, strict=False))
        if rec.get("year"):
            new["year"] = str(rec["year"])
        if rec.get("citations") is not None:
            new["citations"] = str(rec["citations"])
        new["cites"] = " ".join(sorted({s2_to_id[x] for x in rec["refs"] if s2_to_id.get(x) in pool_ids} - {aid}))
        out = [new.get(h, c) for h, c in zip(header, cells, strict=False)]
        if out != cells:
            lines[i] = "| " + " | ".join(c.replace("\0", "\\|") for c in out) + " |\n"
            changed += 1
    if changed:
        path.write_text("".join(lines))
    return changed if rows else None


def main(argv: list[str], offline: bool = False) -> int:
    """Run the command line; returns the exit status.

    `offline`, for deeper_research/assign.py `remove` and `merge`: fetch and backfill nothing, only refresh the Pool
    table from pool.json and print the `Pool` line.
    """
    if not argv or argv[0].startswith("-") or any(a != "--refresh" for a in argv[1:]):
        print(__doc__.strip())
        return 2
    topic, refresh = argv[0], "--refresh" in argv and not offline
    survey = ROOT / "surveys" / f"{topic}.md"
    if not survey.exists():
        sys.exit(
            f"surveys/{topic}.md does not exist; write it first, with its five section headings (docs/process.md, "
            "step 0), and add the pool's papers with `uv run python -m deeper_research.assign add`"
        )
    if "Coreset" not in sections(survey.read_text()):
        sys.exit(
            f"surveys/{topic}.md has no `## Coreset` section; add the five section headings first (docs/formats.md)"
        )
    papers = parse(topic)[4]
    path = topic_dir(topic) / "pool.json"
    on_disk = json.loads(path.read_text()) if path.exists() else {}
    cache = {} if refresh else on_disk
    records = cache.get("papers", {})
    # Kept across --refresh: a merge is a decision, not fetched data.
    aliases: dict[str, str] = on_disk.get("aliases", {})
    # Files written before records carried their own date had one date for the whole file.
    old = cache.pop("fetched", None)
    for r in records.values():
        r.setdefault("fetched", old)

    def save(batch: dict[str, Record]) -> None:
        records.update(batch)
        path.parent.mkdir(parents=True, exist_ok=True)
        out: dict[str, Any] = {"papers": records} | ({"aliases": aliases} if aliases else {})
        path.write_text(json.dumps(out, separators=(",", ":"), sort_keys=True))

    missing = [] if offline else sorted(a for a in papers if a not in records)
    if missing:
        print(f"fetching {len(missing)} paper(s) from Semantic Scholar...")
        fetch(missing, save)
    elif old:
        save({})
    stale = [] if offline else sorted(a for a in papers if a in records and not {"arxiv", "authors"} <= set(records[a]))
    if stale:
        print(f"backfilling the arXiv and author IDs of {len(stale)} record(s) fetched before they were kept...")
        backfill(stale, records, save)
    in_pool = {r["s2"] for a, r in records.items() if a in papers and r.get("s2")}
    if (aliases or any("refs_fetched" in r for r in records.values())) and apply_aliases(records, aliases, in_pool):
        save({})
    unresolved = sorted(a for a in papers if a not in records)
    no_emb = sorted(a for a in papers if a in records and not records[a]["embedding"])
    short = sum(1 for a in papers if a in records and len(records[a]["refs"]) < 10)
    when = fetched_range(records, papers)
    print(f"{path.relative_to(ROOT)}: {len(records)} papers, fetched {when}")
    print(f"unresolved: {len(unresolved)} {unresolved}")
    print(f"no embedding: {len(no_emb)} {no_emb}")
    print(f"fewer than 10 resolved references: {short}")
    filled = fill_pool(topic, records)
    print(
        "no Pool table (legacy survey); survey left untouched"
        if filled is None
        else f"Pool table: {filled} row(s) updated (citations as of {when})"
    )
    # A paper has an arXiv ID if its canonical ID is one, or, for a CorpusId row, if its record knows one.
    on_arxiv = sum(1 for a in papers if ARXIV_ONLY.match(a) or (records.get(a) or {}).get("arxiv"))
    print("\nlog line:")
    print(f"- **Pool:** {len(papers)} papers in scope, {on_arxiv} with an arXiv ID; metadata fetched {when}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
