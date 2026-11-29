"""Which vector each paper holds in each release of the local Semantic Scholar store, and the reader of those vectors.

Usage:
    uv run python -m deeper_research.s2_versions build VECTORS_DIR RELEASE [--work LOCAL_DIR]

VECTORS_DIR holds the float16 shards of deeper_research/s2_vectors.py (`s2/<release>/`) and deeper_research/s2_embed.py
(`ours/<release>/`). `build` writes the table for a first release, `VECTORS_DIR/versions.sqlite`:

    vector    one row per vector: its paper (`corpusid`), the first release it is current in (`from_release`), the
              release that superseded it or retired its paper (`to_release`, null while current), the shard and row
              that hold it, and for ours the hash of its input text (`input_hash`, deeper_research/s2_embed.py)
    shard     each shard file, by its path under VECTORS_DIR, with its source (`s2` or `ours`) and model
    model     each model a vector came from, with what identifies it: for ours, the pinned revisions and versions
    release   each release, in order, with what was added to it

Releases are numbered in the order added, and their names, the dates of Semantic Scholar's releases, must increase. A
vector is never overwritten. An update adds the new release, then its vectors: a new vector of a paper closes the row
current before it, and a paper deleted from the release has its row closed with none after it. So a pass that recorded
its release reads exactly the vectors it saw, by `Versions.vectors(..., release=...)`.

The rule for which vector wins is the user's (docs/roadmap.md, `Local embeddings`): Semantic Scholar's where it has
one, else ours from title and abstract, else none. So `add` refuses a vector of ours for a paper whose current vector
is Semantic Scholar's. The input hash is an unsigned 64-bit integer, kept in SQLite's signed integer column by its bits.
The table is built on local disk and copied into place, since SQLite writes poorly over NFS; it is read immutable,
taking no lock, like the lookup files of deeper_research/s2_lookup.py.
"""

import argparse
import json
import shutil
import sqlite3
import sys
import tempfile
import time
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import numpy as np

SCHEMA = """
CREATE TABLE release (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, at TEXT NOT NULL, info TEXT NOT NULL);
CREATE TABLE model (id INTEGER PRIMARY KEY, source TEXT NOT NULL, info TEXT UNIQUE NOT NULL);
CREATE TABLE shard (id INTEGER PRIMARY KEY, path TEXT UNIQUE NOT NULL, source TEXT NOT NULL, model INTEGER NOT NULL);
CREATE TABLE vector (
    corpusid INTEGER NOT NULL,
    from_release INTEGER NOT NULL,
    to_release INTEGER,
    shard INTEGER NOT NULL,
    row INTEGER NOT NULL,
    input_hash INTEGER,
    PRIMARY KEY (corpusid, from_release)
) WITHOUT ROWID;
"""
S2_MODEL = {"name": "specter_v2", "from": "Semantic Scholar dataset embeddings-specter_v2"}
SOURCES = ("s2", "ours")
INSERT_BATCH = 1_000_000
CURRENT = "to_release IS NULL"
AT = "from_release <= ? AND (to_release IS NULL OR to_release > ?)"


class RuleError(ValueError):
    """A vector of ours offered for a paper whose current vector is Semantic Scholar's."""


def log(msg: str) -> None:
    """Print a timestamped progress line."""
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}", flush=True)


def signed(h: np.ndarray) -> np.ndarray:
    """Unsigned 64-bit hashes as the signed integers of the same bits, which SQLite stores."""
    return h.astype(np.uint64).view(np.int64)


def create(path: Path) -> sqlite3.Connection:
    """A new, empty table at `path`."""
    db = sqlite3.connect(path)
    db.executescript("PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF;" + SCHEMA)
    return db


def add_release(db: sqlite3.Connection, name: str, info: dict[str, Any]) -> int:
    """Add the release `name`, later than every release before it; return its number."""
    last = db.execute("SELECT max(name) FROM release").fetchone()[0]
    if last is not None and name <= last:
        raise ValueError(f"release {name} is not later than {last}, the last in the table")
    cur = db.execute(
        "INSERT INTO release (name, at, info) VALUES (?, ?, ?)",
        [name, time.strftime("%Y-%m-%dT%H:%M:%S"), json.dumps(info, sort_keys=True)],
    )
    return int(cur.lastrowid or 0)


def add_shard(db: sqlite3.Connection, path: str, source: str, model: dict[str, Any]) -> int:
    """Register a shard file (its path under the vectors folder) and its model; return the shard's number."""
    if source not in SOURCES:
        raise ValueError(f"source {source!r}, expected one of {SOURCES}")
    info = json.dumps(model, sort_keys=True)
    db.execute("INSERT OR IGNORE INTO model (source, info) VALUES (?, ?)", [source, info])
    mid = db.execute("SELECT id FROM model WHERE info = ?", [info]).fetchone()[0]
    cur = db.execute("INSERT INTO shard (path, source, model) VALUES (?, ?, ?)", [path, source, mid])
    return int(cur.lastrowid or 0)


def add(db: sqlite3.Connection, release: int, shard: int, ids: np.ndarray, hashes: np.ndarray | None) -> int:
    """Make row i of the shard the vector of paper ids[i] from `release` on, closing the row current before it.

    Return how many current rows were closed. A vector of ours for a paper whose current vector is Semantic Scholar's
    raises RuleError, and nothing of the shard is added.
    """
    source = db.execute("SELECT source FROM shard WHERE id = ?", [shard]).fetchone()[0]
    keys = [int(c) for c in ids]
    current: dict[int, tuple[int, str]] = {}
    for i in range(0, len(keys), 500):
        part = keys[i : i + 500]
        # Only placeholders are interpolated.
        sql = (
            "SELECT v.corpusid, v.from_release, s.source FROM vector v JOIN shard s ON s.id = v.shard"  # noqa: S608
            f" WHERE v.{CURRENT} AND v.corpusid IN ({','.join('?' * len(part))})"
        )
        current.update((c, (f, s)) for c, f, s in db.execute(sql, part))
    if source == "ours":
        theirs = [c for c, (_, s) in current.items() if s == "s2"]
        if theirs:
            raise RuleError(f"{len(theirs)} papers already hold Semantic Scholar's vector, first {theirs[:3]}")
    hs = signed(hashes).tolist() if hashes is not None else [None] * len(keys)
    with db:
        db.executemany(
            "UPDATE vector SET to_release = ? WHERE corpusid = ? AND from_release = ?",
            [(release, c, f) for c, (f, _) in current.items()],
        )
        db.executemany(
            "INSERT INTO vector (corpusid, from_release, shard, row, input_hash) VALUES (?, ?, ?, ?, ?)",
            [(c, release, shard, r, h) for r, (c, h) in enumerate(zip(keys, hs, strict=True))],
        )
    return len(current)


def retire(db: sqlite3.Connection, release: int, corpusids: Iterable[int]) -> int:
    """Close the current rows of papers deleted in `release`; return how many were closed."""
    with db:
        cur = db.executemany(
            f"UPDATE vector SET to_release = ? WHERE corpusid = ? AND {CURRENT}",  # noqa: S608  # fixed text only
            [(release, int(c)) for c in corpusids],
        )
    return cur.rowcount


def shards_of(vectors: Path, source: str, release: str) -> list[Path]:
    """The vector files of one source and release, in order, with their `.ids.npy` beside each."""
    return sorted(p for p in (vectors / source / release).glob("[0-9]*.npy") if p.name.count(".") == 1)


def build(vectors: Path, release: str, work: Path) -> int:
    """Write `versions.sqlite` for a first release from all its shards, built under `work`; return its row count."""
    out = vectors / "versions.sqlite"
    if out.exists():
        raise FileExistsError(f"{out} exists; a later release is added as an update, not built")
    ours_meta = json.loads((vectors / "ours" / release / "meta.json").read_text())
    ours_model = {k: ours_meta[k] for k in ("model", "model_revision", "adapter", "adapter_revision", "input")}
    ours_model |= {"max_tokens": ours_meta["max_tokens"], "versions": ours_meta["versions"]}
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        local = Path(tmp) / "versions.sqlite"
        db = create(local)
        rel = add_release(db, release, {"s2": S2_MODEL, "ours": ours_meta})
        ids, shard_no, rows, hashes = [], [], [], []
        for source, model in (("s2", S2_MODEL), ("ours", ours_model)):
            files = shards_of(vectors, source, release)
            for f in files:
                sid = add_shard(db, str(f.relative_to(vectors)), source, model)
                i = np.load(f.with_suffix(".ids.npy"))
                ids.append(i)
                shard_no.append(np.full(len(i), sid, np.int32))
                rows.append(np.arange(len(i), dtype=np.int32))
                h = f.with_suffix(".hash.npy")
                hashes.append(signed(np.load(h)) if h.exists() else np.zeros(len(i), np.int64))
            log(f"{source}: {len(files)} shards")
        all_ids = np.concatenate(ids)
        order = np.argsort(all_ids, kind="stable")
        all_ids = all_ids[order]
        if (dup := np.flatnonzero(all_ids[1:] == all_ids[:-1])).size:
            raise ValueError(f"{dup.size} papers have two vectors, first corpusid {all_ids[dup[0]]}")
        sh, rw, hs = (np.concatenate(a)[order] for a in (shard_no, rows, hashes))
        is_ours = np.isin(sh, [r[0] for r in db.execute("SELECT id FROM shard WHERE source = 'ours'")])
        log(f"inserting {len(all_ids)} rows")
        for k in range(0, len(all_ids), INSERT_BATCH):
            s = slice(k, k + INSERT_BATCH)
            db.executemany(
                "INSERT INTO vector (corpusid, from_release, shard, row, input_hash) VALUES (?, ?, ?, ?, ?)",
                (
                    (c, rel, a, b, h if o else None)
                    for c, a, b, h, o in zip(
                        all_ids[s].tolist(),
                        sh[s].tolist(),
                        rw[s].tolist(),
                        hs[s].tolist(),
                        is_ours[s].tolist(),
                        strict=True,
                    )
                ),
            )
        db.commit()
        db.close()
        log("copying into place")
        part = vectors / ".versions.sqlite.tmp"
        shutil.copyfile(local, part)
        part.rename(out)
    return len(all_ids)


class Versions:
    """Read access to the table and the vectors it points to."""

    def __init__(self, vectors: Path) -> None:
        """Open `vectors/versions.sqlite` read-only and immutable; shards are opened when first read."""
        self.root = vectors
        self.db = sqlite3.connect(
            f"file:{vectors / 'versions.sqlite'}?mode=ro&immutable=1", uri=True, check_same_thread=False
        )
        self.releases: dict[str, int] = {n: int(i) for n, i in self.db.execute("SELECT name, id FROM release")}
        self.shards = {i: (p, s) for i, p, s in self.db.execute("SELECT id, path, source FROM shard")}
        self.open: dict[int, np.ndarray] = {}

    def release_no(self, release: str | None) -> int:
        """The number of the named release, or of the latest."""
        if release is None:
            return max(self.releases.values())
        if release not in self.releases:
            raise KeyError(f"release {release} not in the table; it has {', '.join(sorted(self.releases))}")
        return self.releases[release]

    def where(self, corpusids: list[int], release: str | None = None) -> dict[int, tuple[int, int, int | None]]:
        """{corpusid: (shard, row, input hash or None)} of the vectors current in the release; others left out."""
        r = self.release_no(release)
        out: dict[int, tuple[int, int, int | None]] = {}
        for i in range(0, len(corpusids), 500):
            part = corpusids[i : i + 500]
            # Only placeholders and fixed text are interpolated.
            sql = (
                "SELECT corpusid, shard, row, input_hash FROM vector"  # noqa: S608
                f" WHERE {AT} AND corpusid IN ({','.join('?' * len(part))})"
            )
            for c, s, w, h in self.db.execute(sql, [r, r, *part]):
                out[c] = (s, w, None if h is None else h & (2**64 - 1))
        return out

    def vectors(self, corpusids: list[int], release: str | None = None) -> dict[int, np.ndarray]:
        """{corpusid: float16 vector} current in the release, the latest by default; papers with none left out."""
        out: dict[int, np.ndarray] = {}
        for c, (s, w, _) in self.where(corpusids, release).items():
            if s not in self.open:
                self.open[s] = np.load(self.root / self.shards[s][0], mmap_mode="r")
            out[c] = np.array(self.open[s][w])
        return out

    def source(self, corpusids: list[int], release: str | None = None) -> dict[int, str]:
        """{corpusid: 's2' or 'ours'} for the vectors current in the release."""
        return {c: self.shards[s][1] for c, (s, _, _) in self.where(corpusids, release).items()}


def main(argv: list[str] | None = None) -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("vectors", type=Path)
    b.add_argument("release")
    b.add_argument("--work", type=Path, default=Path.home(), help="local disk to build on (default: home)")
    args = parser.parse_args(argv)
    log(f"done: {build(args.vectors, args.release, args.work)} vectors")
    return 0


if __name__ == "__main__":
    sys.exit(main())
