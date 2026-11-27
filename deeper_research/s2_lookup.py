"""Row stores for per-paper lookups in the local Semantic Scholar store, built from its DuckDB tables, and their reader.

Usage:
    uv run --extra snapshot python -m deeper_research.s2_lookup build STORE_DIR [--workers N]

STORE_DIR is a store written by deeper_research/s2_build.py (`<release>/store`). DuckDB keeps each column in blocks of
many rows, so fetching a few hundred scattered papers decompresses nearly every block of a table: minutes for a
`paper/batch` call. These SQLite files keep each paper as one row instead, found by its key in a few page reads:

    lookup/papers-NN.sqlite   by ranges of corpusid (lookup/meta.json lists them): one zlib-compressed JSON record per
                              paper, with its metadata, abstract, open-access information and TLDR
    lookup/ids-H.sqlite       by the first hex digit H of the paperId: each 40-hex paperId (as 20 bytes) to its
                              corpusid, with the dataset's `primary` flag
    lookup/arxiv.sqlite       each arXiv ID to its corpusid

The tldrs dataset holds a few exact duplicates (three in the first 20M papers of 2026-11-17), so each paper takes one
abstract row and one TLDR row at most. A record drops the keys whose value is null, and `externalIds` its `CorpusId`,
which is the key; empty strings and lists are kept, as the API tells them from a missing value. Each file is built by a
process of its own and renamed into place once complete, so a stopped build resumes with the files not yet built. The
files are opened read-only and immutable, which takes no lock, as SQLite on NFS needs.
"""

import argparse
import json
import sqlite3
import sys
import time
import zlib
from collections.abc import Iterable
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

PAPER_SHARDS = 12
HEX = "0123456789abcdef"
BATCH = 100_000
STEP = 1_000_000
DUCKDB_MEMORY = "3GB"
RECORD = """
SELECT p.corpusid, to_json(struct_pack(
    paperId := p.paperid, title := p.title, authors := p.authors, venue := p.venue, year := p.year,
    publicationDate := p.publicationdate, citationCount := p.citationcount, referenceCount := p.referencecount,
    externalIds := p.externalids, fields := p.fields, abstract := a.abstract,
    oa := CASE WHEN a.corpusid IS NULL THEN NULL ELSE struct_pack(url := a.oa_url, status := a.oa_status,
        license := a.oa_license, disclaimer := a.oa_disclaimer) END,
    tldr := CASE WHEN t.corpusid IS NULL THEN NULL ELSE struct_pack(model := t.model, text := t.text) END))::VARCHAR
FROM papers p
LEFT JOIN (SELECT DISTINCT ON (corpusid) * FROM abstracts WHERE corpusid BETWEEN $lo AND $hi) a
    ON a.corpusid = p.corpusid
LEFT JOIN (SELECT DISTINCT ON (corpusid) * FROM tldrs WHERE corpusid BETWEEN $lo AND $hi) t
    ON t.corpusid = p.corpusid
WHERE p.corpusid BETWEEN $lo AND $hi ORDER BY p.corpusid"""


def log(msg: str) -> None:
    """Print a timestamped line at once."""
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}", flush=True)


def strip(value: Any) -> Any:  # noqa: ANN401
    """`value` without the keys of its objects, at any depth, whose value is null."""
    if isinstance(value, dict):
        return {k: strip(v) for k, v in value.items() if v is not None}
    if isinstance(value, list):
        return [strip(v) for v in value]
    return value


def pack(text: str) -> bytes:
    """A paper's record, as DuckDB renders it, stripped of nulls and its own corpusid, compact and compressed."""
    rec = strip(json.loads(text))
    rec.get("externalIds", {}).pop("CorpusId", None)
    return zlib.compress(json.dumps(rec, separators=(",", ":"), ensure_ascii=False).encode(), 6)


def unpack(blob: bytes) -> dict[str, Any]:
    """A record as `pack` stored it."""
    out: dict[str, Any] = json.loads(zlib.decompress(blob))
    return out


def new_db(path: Path, schema: str) -> sqlite3.Connection:
    """A new SQLite file for a one-pass bulk load: no journal, no syncing, no other user."""
    path.unlink(missing_ok=True)
    db = sqlite3.connect(path)
    db.executescript(
        "PRAGMA page_size=8192; PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF; PRAGMA locking_mode=EXCLUSIVE;"
        + schema
    )
    return db


def duck(store: Path) -> Any:  # noqa: ANN401
    """A read-only connection to the DuckDB store, sized for one of several workers."""
    import duckdb  # noqa: PLC0415

    con = duckdb.connect(str(store / "s2.duckdb"), read_only=True)
    con.execute(f"SET threads=1; SET memory_limit='{DUCKDB_MEMORY}'; SET enable_progress_bar=false")
    return con


def load(db: sqlite3.Connection, sql: str, rows: Iterable[tuple[Any, ...]]) -> int:
    """Insert `rows` with `sql` in batches; how many."""
    n = 0
    batch: list[tuple[Any, ...]] = []
    for row in rows:
        batch.append(row)
        if len(batch) == BATCH:
            db.executemany(sql, batch)
            n += len(batch)
            batch = []
    db.executemany(sql, batch)
    db.commit()
    return n + len(batch)


def fetch(cur: Any, size: int = BATCH) -> Iterable[tuple[Any, ...]]:  # noqa: ANN401
    """The rows of a DuckDB cursor, fetched `size` at a time."""
    while rows := cur.fetchmany(size):
        yield from rows


def build_papers(store: Path, out: Path, lo: int, hi: int) -> int:
    """Write the paper records with corpusid in [lo, hi] to `out`; how many."""
    tmp = out.with_suffix(".tmp")
    db = new_db(tmp, "CREATE TABLE paper (corpusid INTEGER PRIMARY KEY, rec BLOB NOT NULL);")
    con = duck(store)
    n = 0
    # In steps of STEP corpusids, so that the join with the abstracts holds a few hundred MB at most, whatever the
    # range: a whole range's abstracts outgrow a worker's memory, and a read-only connection cannot spill.
    top = con.execute("SELECT max(corpusid) FROM papers").fetchone()
    for start in range(lo, min(hi, top[0] if top else 0) + 1, STEP):
        cur = con.execute(RECORD, {"lo": start, "hi": min(start + STEP - 1, hi)})
        n += load(db, "INSERT INTO paper VALUES (?, ?)", ((c, pack(r)) for c, r in fetch(cur)))
    db.close()
    tmp.replace(out)
    return n


def build_ids(store: Path, out: Path, digit: str) -> int:
    """Write the paperIds whose first hex digit is `digit` to `out`; how many."""
    tmp = out.with_suffix(".tmp")
    db = new_db(tmp, "CREATE TABLE ids (sha BLOB PRIMARY KEY, corpusid INTEGER, main INTEGER) WITHOUT ROWID;")
    lo = bytes([HEX.index(digit) * 16])
    hi = bytes([HEX.index(digit) * 16 + 15]) + b"\xff" * 19
    cur = duck(store).execute(
        'SELECT sha, corpusid, "primary" FROM paper_ids WHERE sha BETWEEN $lo AND $hi ORDER BY sha',
        {"lo": lo, "hi": hi},
    )
    n = load(db, "INSERT INTO ids VALUES (?, ?, ?)", fetch(cur))
    db.close()
    tmp.replace(out)
    return n


def build_arxiv(store: Path, out: Path) -> int:
    """Write the arXiv IDs to `out`; how many."""
    tmp = out.with_suffix(".tmp")
    db = new_db(tmp, "CREATE TABLE arxiv (arxiv TEXT PRIMARY KEY, corpusid INTEGER) WITHOUT ROWID;")
    cur = duck(store).execute("SELECT DISTINCT ON (arxiv) arxiv, corpusid FROM arxiv_ids ORDER BY arxiv, corpusid")
    n = load(db, "INSERT INTO arxiv VALUES (?, ?)", fetch(cur))
    db.close()
    tmp.replace(out)
    return n


def ranges(store: Path, shards: int) -> list[tuple[int, int]]:
    """`shards` ranges of corpusid, holding about as many papers each, covering every paper."""
    con = duck(store)
    # The ranges only balance the work, so approximate cuts do, in constant memory.
    con.execute("SET threads=12")
    cuts = con.execute(
        "SELECT approx_quantile(corpusid, $q::FLOAT[]) FROM papers", {"q": [i / shards for i in range(1, shards)]}
    ).fetchone()
    # The last range is open, so that papers a diff adds past today's highest corpusid still have a shard.
    bounds = [0, *sorted(int(c) for c in (cuts[0] if cuts else [])), 2**62]
    return [(bounds[i] + (i > 0), bounds[i + 1]) for i in range(shards)]


def build(store: Path, workers: int) -> bool:
    """Build every lookup file not yet built, `workers` at a time, and write `lookup/meta.json`; whether all were."""
    folder = store / "lookup"
    folder.mkdir(exist_ok=True)
    meta_path = folder / "meta.json"
    if meta_path.exists():
        meta = json.loads(meta_path.read_text())
    else:
        meta = {
            "papers": [[f"papers-{i:02d}.sqlite", lo, hi] for i, (lo, hi) in enumerate(ranges(store, PAPER_SHARDS))]
        }
        meta_path.write_text(json.dumps(meta, indent=1))
    jobs: list[tuple[str, Any, tuple[Any, ...]]] = [
        (name, build_papers, (store, folder / name, lo, hi)) for name, lo, hi in meta["papers"]
    ]
    jobs += [(f"ids-{h}.sqlite", build_ids, (store, folder / f"ids-{h}.sqlite", h)) for h in HEX]
    jobs.append(("arxiv.sqlite", build_arxiv, (store, folder / "arxiv.sqlite")))
    todo = [j for j in jobs if not (folder / j[0]).exists()]
    log(f"building {len(todo)} of {len(jobs)} lookup files, {workers} at a time")
    with ProcessPoolExecutor(workers) as pool:
        running = {pool.submit(fn, *args): name for name, fn, args in todo}
        failed = 0
        for job in as_completed(running):
            # Logged as each ends: the pool raises a job's error only once every other job has finished.
            try:
                log(f"{running[job]}: {job.result()} rows")
            except Exception as e:  # noqa: BLE001
                failed += 1
                log(f"{running[job]}: FAILED: {type(e).__name__}: {e}")
    if failed:
        log(f"{failed} files failed; fix the cause and run again, which builds only the files missing")
        return False
    meta["built"] = time.strftime("%FT%T")
    meta_path.write_text(json.dumps(meta, indent=1))
    log("done")
    return True


class Lookup:
    """Read access to the lookup files of a store: papers by corpusid, and paperIds and arXiv IDs to corpusids."""

    def __init__(self, store: Path) -> None:
        """Open every lookup file of `store`, read-only and immutable."""
        folder = store / "lookup"
        meta = json.loads((folder / "meta.json").read_text())
        self.shards = [(lo, hi, self.open(folder / name)) for name, lo, hi in meta["papers"]]
        self.ids = {h: self.open(folder / f"ids-{h}.sqlite") for h in HEX}
        self.arxiv_db = self.open(folder / "arxiv.sqlite")

    @staticmethod
    def open(path: Path) -> sqlite3.Connection:
        """A read-only connection that takes no lock, usable from any thread."""
        return sqlite3.connect(f"file:{path}?mode=ro&immutable=1", uri=True, check_same_thread=False)

    def papers(self, corpusids: list[int]) -> dict[int, dict[str, Any]]:
        """The records of the papers with these corpusids, by corpusid; an unknown one is left out."""
        out: dict[int, dict[str, Any]] = {}
        for lo, hi, db in self.shards:
            mine = [c for c in corpusids if lo <= c <= hi]
            for i in range(0, len(mine), 500):
                part = mine[i : i + 500]
                # Only placeholders are interpolated.
                sql = f"SELECT corpusid, rec FROM paper WHERE corpusid IN ({','.join('?' * len(part))})"  # noqa: S608
                out.update((c, unpack(r)) for c, r in db.execute(sql, part))
        return out

    def by_sha(self, shas: list[str]) -> dict[str, tuple[int, bool]]:
        """For each known 40-hex paperId, its corpusid and whether it is the paper's primary paperId."""
        out: dict[str, tuple[int, bool]] = {}
        for h, db in self.ids.items():
            mine = [bytes.fromhex(s) for s in shas if s[:1] == h]
            for i in range(0, len(mine), 500):
                part = mine[i : i + 500]
                # Only placeholders are interpolated.
                sql = f"SELECT sha, corpusid, main FROM ids WHERE sha IN ({','.join('?' * len(part))})"  # noqa: S608
                out.update((sha.hex(), (c, bool(m))) for sha, c, m in db.execute(sql, part))
        return out

    def by_arxiv(self, ids: list[str]) -> dict[str, int]:
        """For each known arXiv ID, its corpusid."""
        out: dict[str, int] = {}
        for i in range(0, len(ids), 500):
            part = ids[i : i + 500]
            # Only placeholders are interpolated.
            sql = f"SELECT arxiv, corpusid FROM arxiv WHERE arxiv IN ({','.join('?' * len(part))})"  # noqa: S608
            out.update(self.arxiv_db.execute(sql, part).fetchall())
        return out


def main(argv: list[str] | None = None) -> int:
    """Run the command in `argv`."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("store", type=Path)
    b.add_argument("--workers", type=int, default=12)
    args = parser.parse_args(argv)
    return 0 if build(args.store, args.workers) else 1


if __name__ == "__main__":
    sys.exit(main())
