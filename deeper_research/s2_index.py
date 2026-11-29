"""The nearest-neighbour index over the vectors of a release of the local Semantic Scholar store, and its search.

Usage:
    uv run --extra snapshot --extra embed python -m deeper_research.s2_index build VECTORS_DIR RELEASE_DIR [--work DIR]
    uv run --extra snapshot python -m deeper_research.s2_index rows VECTORS_DIR RELEASE_DIR

A vector of 768 numbers has no order that keeps neighbours together, as a B-tree's keys have, so the index trades
exactness for speed in two ways, by the FAISS recipe FACTORY. `IVF4096` sorts the vectors into 4,096 clusters, and a
query scans only the NPROBE clusters nearest it. `PQ64` stores each vector in 64 bytes instead of 1,536: cut into 64
slices, each slice kept as the number of the nearest of 256 patterns learnt for it. `OPQ64` first rotates the vectors,
learnt too, so that the slices carry equal shares of their information. The index's top CANDIDATES papers are then
scored again exactly, against the float16 vectors (deeper_research/s2_versions.py). Measured on 1.4M vectors of
2026-11-17: 96% of the exact top 100, 99.9% counting near-ties within a cosine of 0.002, as these vectors crowd close
together. Vectors are unit length, so the index's L2 distance ranks as cosine similarity does.

`build` indexes the vectors current in the release (`VECTORS_DIR/versions.sqlite`) of papers in the release's store,
since Semantic Scholar's embeddings dump also holds vectors of papers not in its papers dataset. It trains on TRAIN of
them, drawn with a fixed seed, and writes `VECTORS_DIR/index/<release>/`:

    ivfpq.faiss    the index, ids being corpusids; read whole into memory, about 72 bytes a paper
    ids.npy        the indexed corpusids, sorted, int64
    loc.npy        the shard and row of each one's vector, int32 pairs: held in memory, so a candidate's vector is found
                   without a query of the version table, which takes about 0.3 s for 1,000 candidates over NFS
    meta.json      the recipe, the parameters of search, the counts, the seed, and the library's version

`rows` writes ids.npy and loc.npy alone, for an index built before they were. A search runs the index over its lists
in parallel (FAISS `parallel_mode` 1: 37 ms a query against 387 ms over queries, on 104.8M vectors) and reads the
candidates' vectors with READERS threads, as the reads are scattered over NFS: about 180 ms a query in all.

The index is built under `--work`, local disk, and copied into place.
"""

import argparse
import json
import shutil
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from pathlib import Path
from typing import Any

import numpy as np

from deeper_research.s2_versions import AT, Versions

FACTORY = "OPQ64,IVF4096,PQ64"
NPROBE = 256
CANDIDATES = 1000
TRAIN = 1_000_000
READERS = 64
SEED = 0
DIM = 768


def log(msg: str) -> None:
    """Print a timestamped progress line."""
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}", flush=True)


def unit(x: np.ndarray) -> np.ndarray:
    """Rows scaled to unit length, as float32."""
    x = np.asarray(x, dtype=np.float32)
    out: np.ndarray = x / np.linalg.norm(x, axis=1, keepdims=True)
    return out


def release_papers(release: Path) -> np.ndarray:
    """The sorted corpusids of the release's papers, from its store."""
    import duckdb  # noqa: PLC0415  # the snapshot extra, needed by this command only

    con = duckdb.connect(str(release / "store" / "s2.duckdb"), read_only=True)
    ids = con.execute("SELECT corpusid FROM papers ORDER BY corpusid").fetchnumpy()["corpusid"]
    return np.asarray(ids, dtype=np.int64)


def current_rows(versions: Versions, release: str) -> np.ndarray:
    """(corpusid, shard, row) of every vector current in the release, ordered by shard and row."""
    r = versions.release_no(release)
    cur = versions.db.execute(f"SELECT corpusid, shard, row FROM vector WHERE {AT}", [r, r])  # noqa: S608  # fixed text
    parts = []
    while batch := cur.fetchmany(1_000_000):  # in batches: 100M rows as Python tuples would fill the memory
        parts.append(np.array(batch, dtype=np.int64))
    rows = np.concatenate(parts) if parts else np.zeros((0, 3), np.int64)
    return rows[np.lexsort((rows[:, 2], rows[:, 1]))]


def gather(versions: Versions, rows: np.ndarray) -> np.ndarray:
    """The unit vectors of (corpusid, shard, row) rows, in their order."""
    out = np.zeros((len(rows), DIM), np.float32)
    for s in np.unique(rows[:, 1]):
        mine = np.flatnonzero(rows[:, 1] == s)
        shard = np.load(versions.root / versions.shards[int(s)][0], mmap_mode="r")
        out[mine] = unit(shard[rows[mine, 2]])
    return out


def indexed_rows(versions: Versions, release_dir: Path) -> np.ndarray:
    """(corpusid, shard, row) of the vectors current in the release whose papers are in its store."""
    rows = current_rows(versions, release_dir.name)
    return rows[np.isin(rows[:, 0], release_papers(release_dir))]


def write_rows(out: Path, rows: np.ndarray) -> None:
    """Write ids.npy and loc.npy of the indexed rows into the index folder `out`."""
    order = np.argsort(rows[:, 0], kind="stable")
    for name, arr in (("ids.npy", rows[order, 0]), ("loc.npy", rows[order, 1:].astype(np.int32))):
        tmp = out / f".{name}.tmp"
        with tmp.open("wb") as f:
            np.save(f, arr)
        tmp.rename(out / name)


def build(vectors: Path, release_dir: Path, work: Path) -> dict[str, Any]:
    """Build and write the index of the release; return its meta."""
    import faiss  # noqa: PLC0415  # the embed extra, needed by this command only

    release = release_dir.name
    versions = Versions(vectors)
    keep = indexed_rows(versions, release_dir)
    log(f"{len(keep)} vectors current in {release} of papers in its store")
    rng = np.random.default_rng(SEED)
    sample = keep[np.sort(rng.choice(len(keep), min(TRAIN, len(keep)), replace=False))]
    index = faiss.index_factory(DIM, FACTORY, faiss.METRIC_L2)
    t = time.time()
    index.train(gather(versions, sample))
    log(f"trained on {len(sample)} vectors in {time.time() - t:.0f} s")
    t = time.time()
    for n, s in enumerate(np.unique(keep[:, 1])):
        mine = keep[keep[:, 1] == s]
        shard = np.load(versions.root / versions.shards[int(s)][0], mmap_mode="r")
        index.add_with_ids(unit(shard[mine[:, 2]]), mine[:, 0])
        if n % 50 == 0:
            log(f"added {index.ntotal} vectors, {time.time() - t:.0f} s")
    meta = {
        "release": release,
        "factory": FACTORY,
        "metric": "L2 on unit vectors",
        "nprobe": NPROBE,
        "candidates": CANDIDATES,
        "train": len(sample),
        "seed": SEED,
        "vectors": int(index.ntotal),
        "faiss": version("faiss-cpu"),
        "built": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    out = vectors / "index" / release
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        local = Path(tmp) / "ivfpq.faiss"
        faiss.write_index(index, str(local))
        log("copying into place")
        part = out / ".ivfpq.faiss.tmp"
        shutil.copyfile(local, part)
        part.rename(out / "ivfpq.faiss")
    write_rows(out, keep)
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    return meta


class Index:
    """Nearest-neighbour search over a release's vectors, re-scored exactly."""

    def __init__(self, vectors: Path, release: str) -> None:
        """Read the release's index and its rows into memory, and open every shard of vectors."""
        import faiss  # noqa: PLC0415  # the embed extra, needed by this class only

        folder = vectors / "index" / release
        self.index = faiss.read_index(str(folder / "ivfpq.faiss"))
        faiss.ParameterSpace().set_index_parameter(self.index, "nprobe", NPROBE)
        faiss.extract_index_ivf(self.index).parallel_mode = 1
        self.ids = np.load(folder / "ids.npy")
        self.loc = np.load(folder / "loc.npy")
        versions = Versions(vectors)
        self.shards = {s: np.load(vectors / path, mmap_mode="r") for s, (path, _) in versions.shards.items()}

    def read(self, corpusids: np.ndarray) -> np.ndarray:
        """The unit vectors of indexed papers, in their order, read in parallel."""
        loc = self.loc[np.searchsorted(self.ids, corpusids)]
        with ThreadPoolExecutor(READERS) as pool:
            rows = list(pool.map(lambda sr: np.array(self.shards[int(sr[0])][int(sr[1])]), loc))
        return unit(np.stack(rows)) if rows else np.zeros((0, DIM), np.float32)

    def search(self, queries: np.ndarray, k: int, candidates: int = CANDIDATES) -> list[list[tuple[int, float]]]:
        """For each query vector, its k nearest papers as (corpusid, cosine), nearest first."""
        q = unit(queries)
        _, found = self.index.search(q, max(candidates, k))
        out: list[list[tuple[int, float]]] = []
        for qi, ids in zip(q, found, strict=True):
            cids = ids[ids >= 0]
            sims = self.read(cids) @ qi
            top = np.argsort(-sims)[:k]
            out.append([(int(cids[i]), float(sims[i])) for i in top])
        return out


def main(argv: list[str] | None = None) -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("vectors", type=Path)
    b.add_argument("release_dir", type=Path)
    b.add_argument("--work", type=Path, default=Path.home(), help="local disk to build on (default: home)")
    r = sub.add_parser("rows")
    r.add_argument("vectors", type=Path)
    r.add_argument("release_dir", type=Path)
    args = parser.parse_args(argv)
    if args.cmd == "rows":
        rows = indexed_rows(Versions(args.vectors), args.release_dir)
        write_rows(args.vectors / "index" / args.release_dir.name, rows)
        log(f"done: {len(rows)} rows")
    else:
        log(f"done: {build(args.vectors, args.release_dir, args.work)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
