"""The phrase index of a release of the local Semantic Scholar store, for `search/bulk`, and its search.

Usage:
    uv run --extra snapshot python -m deeper_research.s2_search build STORE_DIR [--workers N]

STORE_DIR is a store written by deeper_research/s2_build.py (`<release>/store`), with its lookup files
(deeper_research/s2_lookup.py). `build` writes `STORE_DIR/search/`:

    fts-NN.sqlite   SQLite FTS5 indexes of each paper's title and abstract, one per corpusid range of the lookup files'
                    paper shards; contentless (the text is not kept, only where each word occurs), rowids corpusids
    counts.npy      each paper's corpusid and citationCount, sorted by corpusid, int64 pairs: the order of answers

Words are stemmed (Porter) and folded to lower case without diacritics, as the live API's matching appears to be: on
13 phrases captured on 2026-11-27, matching plurals and other inflections lifted the share of the live answer's top
1,000 found from 18% to 98% for "large language model". A phrase of stopwords alone matches nothing, as `"the"`
matched nothing live. Each file is built by a process of its own and renamed into place once complete, so a stopped
build resumes with the files not yet built; the index is read immutable, taking no lock.

How the answers differ from the live API's is listed in deeper_research/s2_service.py: the live API also matches the
abstracts Semantic Scholar holds but does not redistribute, so totals run lower here.
"""

import argparse
import base64
import json
import re
import sqlite3
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

TOKENIZE = "porter unicode61 remove_diacritics 2"
STEP = 200_000  # papers read at a time: 1M, with abstracts, held about 5 GB per worker
DUCKDB_MEMORY = "3GB"
PAGE = 1000
# Lucene's English stopwords, as Elasticsearch's default analyzer drops them.
STOPWORDS = set(
    "a an and are as at be but by for if in into is it no not of on or such that the their then there these they this "
    "to was will with".split()
)
WORD = re.compile(r"\w+", re.UNICODE)


def log(msg: str) -> None:
    """Print a timestamped progress line."""
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}", flush=True)


def build_one(store: Path, name: str, lo: int, hi: int) -> int:
    """Index the titles and abstracts of papers with corpusid in [lo, hi] into `search/name`; return the paper count."""
    import duckdb  # noqa: PLC0415  # the snapshot extra, needed by the build only

    out = store / "search" / name
    tmp = out.with_name(f".{name}.tmp")
    tmp.unlink(missing_ok=True)
    db = sqlite3.connect(tmp)
    db.executescript("PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF; PRAGMA page_size=65536;")
    db.execute(f"CREATE VIRTUAL TABLE fts USING fts5(title, abstract, content='', columnsize=0, tokenize='{TOKENIZE}')")
    con = duckdb.connect(str(store / "s2.duckdb"), read_only=True)
    con.execute(f"SET threads=1; SET memory_limit='{DUCKDB_MEMORY}'")
    top = con.execute("SELECT max(corpusid) FROM papers").fetchone()
    hi = min(hi, int(top[0]) if top and top[0] is not None else lo)  # the last shard's range is open-ended
    n = 0
    for start in range(lo, hi + 1, STEP):
        end = min(start + STEP - 1, hi)
        rows = con.execute(
            "SELECT p.corpusid, p.title, a.abstract FROM papers p LEFT JOIN (SELECT DISTINCT ON (corpusid) corpusid,"
            " abstract FROM abstracts WHERE corpusid BETWEEN $lo AND $hi) a USING (corpusid)"
            " WHERE p.corpusid BETWEEN $lo AND $hi",
            {"lo": start, "hi": end},
        ).fetchall()
        db.executemany("INSERT INTO fts(rowid, title, abstract) VALUES (?, ?, ?)", rows)
        n += len(rows)
    db.commit()
    db.execute("INSERT INTO fts(fts) VALUES ('optimize')")
    db.commit()
    db.close()
    tmp.rename(out)
    return n


def write_counts(store: Path) -> int:
    """Write counts.npy, every paper's corpusid and citationCount sorted by corpusid; return the paper count."""
    import duckdb  # noqa: PLC0415  # the snapshot extra, needed by the build only

    con = duckdb.connect(str(store / "s2.duckdb"), read_only=True)
    got = con.execute("SELECT corpusid, coalesce(citationcount, 0) AS n FROM papers ORDER BY corpusid").fetchnumpy()
    arr = np.stack([np.asarray(got["corpusid"], np.int64), np.asarray(got["n"], np.int64)], axis=1)
    tmp = store / "search" / ".counts.npy.tmp"
    with tmp.open("wb") as f:
        np.save(f, arr)
    tmp.rename(store / "search" / "counts.npy")
    return len(arr)


def build(store: Path, workers: int) -> bool:
    """Build every index file not yet built, then the counts; return False if any failed."""
    (store / "search").mkdir(exist_ok=True)
    shards = json.loads((store / "lookup" / "meta.json").read_text())["papers"]
    jobs = [(f"fts-{i:02d}.sqlite", lo, hi) for i, (_, lo, hi) in enumerate(shards)]
    todo = [j for j in jobs if not (store / "search" / j[0]).exists()]
    log(f"building {len(todo)} of {len(jobs)} index files, {workers} at a time")
    failed = 0
    with ProcessPoolExecutor(workers) as pool:
        running = {pool.submit(build_one, store, *j): j[0] for j in todo}
        for job in as_completed(running):
            try:
                log(f"{running[job]}: {job.result()} papers")
            except Exception as e:  # noqa: BLE001
                # One failed file must not stop the others; it is reported and the build fails at the end.
                failed += 1
                log(f"{running[job]}: FAILED: {type(e).__name__}: {e}")
    if failed:
        log(f"{failed} files failed; fix the cause and run again, which builds only the files missing")
        return False
    log(f"counts: {write_counts(store)} papers")
    (store / "search" / "meta.json").write_text(json.dumps({"files": [j[0] for j in jobs], "tokenize": TOKENIZE}))
    log("done")
    return True


def fts_query(query: str) -> str | None:
    """The FTS5 query for a search: each quoted phrase as a phrase, other words each required; None if only stopwords.

    The scripts send one quoted phrase (deeper_research/expand.py); the live API's other operators are not served.
    """
    parts = re.findall(r'"([^"]*)"|(\S+)', query)
    terms = []
    for phrase, word in parts:
        words = WORD.findall((phrase or word).lower())
        if words and not all(w in STOPWORDS for w in words):
            terms.append('"' + " ".join(words) + '"')
    return " AND ".join(terms) if terms else None


class Search:
    """Phrase search over a release's titles and abstracts, its answers ordered by citation count."""

    def __init__(self, store: Path) -> None:
        """Open every index file read-only and immutable, and the counts."""
        folder = store / "search"
        meta = json.loads((folder / "meta.json").read_text())
        self.dbs = [
            sqlite3.connect(f"file:{folder / name}?mode=ro&immutable=1", uri=True, check_same_thread=False)
            for name in meta["files"]
        ]
        self.counts = np.load(folder / "counts.npy", mmap_mode="r")

    def matches(self, query: str) -> np.ndarray:
        """The corpusids of every paper matching the query."""
        q = fts_query(query)
        if q is None:
            return np.zeros(0, np.int64)
        found = [
            np.array([r[0] for r in db.execute("SELECT rowid FROM fts WHERE fts MATCH ?", [q])], np.int64)
            for db in self.dbs
        ]
        return np.concatenate(found) if found else np.zeros(0, np.int64)

    def search(self, query: str, sort: str | None, token: str | None) -> tuple[int, list[int], str | None]:
        """(total, one page of corpusids, the next page's token or None), by citationCount as asked, else corpusid."""
        ids = np.unique(self.matches(query))
        if sort and sort.startswith("citationCount"):
            pos = np.searchsorted(self.counts[:, 0], ids)
            pos = np.minimum(pos, len(self.counts) - 1)
            cites = np.where(self.counts[pos, 0] == ids, self.counts[pos, 1], 0)
            sign = 1 if sort.endswith(":asc") else -1
            ids = ids[np.lexsort((ids, sign * cites))]
        start = int(base64.urlsafe_b64decode(token.encode()).decode()) if token else 0
        page = ids[start : start + PAGE].tolist()
        more = start + PAGE < len(ids)
        return len(ids), page, base64.urlsafe_b64encode(str(start + PAGE).encode()).decode() if more else None


def main(argv: list[str] | None = None) -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("store", type=Path)
    b.add_argument("--workers", type=int, default=12)
    args = parser.parse_args(argv)
    return 0 if build(args.store, args.workers) else 1


if __name__ == "__main__":
    sys.exit(main())
