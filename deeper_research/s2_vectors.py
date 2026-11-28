"""The vector master of the local Semantic Scholar store: Semantic Scholar's SPECTER2 vectors, as float16 shards.

Usage:
    uv run python -m deeper_research.s2_vectors convert RELEASE_DIR OUT_DIR [--workers N]

RELEASE_DIR is a release downloaded by deeper_research/s2_download.py, holding `embeddings-specter_v2`. Each of its
gzip JSON files (one record per line: `corpusid`, `model`, and `vector` as a JSON list in a string) becomes two arrays
in `OUT_DIR/s2/<release>/`:

    NNNN.npy       the vectors, float16, one row of 768 per paper, as given (not normalised)
    NNNN.ids.npy   the corpusids of those rows, int64

NNNN is the file's position in `files.txt`. float16 keeps the vectors' search results: measured on 1.4M vectors of
2026-11-17, its nearest neighbours match float32's within a cosine of 0.002. Records with no vector are counted and left
out. Each pair is written under a temporary name and renamed into place, so a stopped run resumes with the files not yet
converted.

The vectors of papers Semantic Scholar has none for are ours, computed on the server's GPU from title and abstract by
the same model, and kept apart from these; papers with neither a vector nor an abstract get none (docs/roadmap.md,
`Local embeddings`).
"""

import argparse
import gzip
import json
import sys
import time
from collections.abc import Iterable
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

DATASET = "embeddings-specter_v2"
DIM = 768
MODEL = "specter_v2"


def log(msg: str) -> None:
    """Print a timestamped progress line."""
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}", flush=True)


def parse(lines: Iterable[str]) -> tuple[np.ndarray, np.ndarray, int]:
    """Corpusids, float16 vectors and the count of records without a vector, from the dump's JSON lines."""
    ids: list[int] = []
    rows: list[np.ndarray] = []
    empty = 0
    for line in lines:
        rec = json.loads(line)
        vec = rec.get("vector")
        if not vec:
            empty += 1
            continue
        if rec.get("model") != MODEL:
            raise ValueError(f"corpusid {rec['corpusid']}: model {rec.get('model')!r}, expected {MODEL!r}")
        row = np.array(vec[1:-1].split(","), dtype=np.float32)
        if row.shape != (DIM,):
            raise ValueError(f"corpusid {rec['corpusid']}: {row.shape[0]} values, expected {DIM}")
        ids.append(rec["corpusid"])
        rows.append(row.astype(np.float16))
    vectors = np.stack(rows) if rows else np.zeros((0, DIM), np.float16)
    return np.array(ids, dtype=np.int64), vectors, empty


def convert_one(src: Path, out: Path, stem: str) -> tuple[int, int]:
    """Convert one dump file to `stem.npy` and `stem.ids.npy` in `out`; return (vectors, records without one)."""
    with gzip.open(src, "rt") as f:
        ids, vectors, empty = parse(f)
    for name, arr in ((f"{stem}.ids.npy", ids), (f"{stem}.npy", vectors)):
        tmp = out / f".{name}.tmp"
        with tmp.open("wb") as f:
            np.save(f, arr)
        tmp.rename(out / name)
    return len(ids), empty


def convert(release: Path, out_root: Path, workers: int) -> bool:
    """Convert every file of the release's embeddings dataset not yet converted; return False if any failed."""
    folder = release / DATASET
    names = (folder / "files.txt").read_text().split()
    out = out_root / "s2" / release.name
    out.mkdir(parents=True, exist_ok=True)
    jobs = {f"{i:04d}": folder / n for i, n in enumerate(names)}
    todo = {s: p for s, p in jobs.items() if not (out / f"{s}.npy").exists()}
    log(f"converting {len(todo)} of {len(jobs)} files to {out}, {workers} at a time")
    failed = total = empty = 0
    with ProcessPoolExecutor(workers) as pool:
        running = {pool.submit(convert_one, p, out, s): s for s, p in todo.items()}
        for done, job in enumerate(as_completed(running), 1):
            try:
                n, e = job.result()
                total, empty = total + n, empty + e
                log(f"{running[job]}: {n} vectors, {e} without ({done}/{len(todo)})")
            except Exception as exc:  # noqa: BLE001
                # One bad file must not stop the others; it is reported and the run fails at the end.
                failed += 1
                log(f"{running[job]}: FAILED: {type(exc).__name__}: {exc}")
    (out / "meta.json").write_text(json.dumps({"files": len(jobs), "this_run": {"vectors": total, "empty": empty}}))
    if failed:
        log(f"{failed} files failed; fix the cause and run again, which converts only the files missing")
        return False
    log(f"done: {total} vectors, {empty} records without one, in this run")
    return True


def main(argv: list[str] | None = None) -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("convert")
    c.add_argument("release", type=Path)
    c.add_argument("out", type=Path)
    c.add_argument("--workers", type=int, default=10)
    args = parser.parse_args(argv)
    return 0 if convert(args.release, args.out, args.workers) else 1


if __name__ == "__main__":
    sys.exit(main())
