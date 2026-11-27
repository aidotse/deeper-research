"""Build the local Semantic Scholar store from a downloaded release (design/s2-snapshot.md, "What to build", 2).

Usage:
    uv run --extra snapshot python -m deeper_research.s2_build RELEASE_DIR [--tables a,b,...] [--threads N]

RELEASE_DIR is a release folder written by deeper_research/s2_download.py, such as `<dest>/2026-11-17`. The store is
one DuckDB database, `RELEASE_DIR/store/s2.duckdb`, holding only the fields the harness reads from the Graph API, in
tables that answer its calls fast:

    papers      one row per corpusid, sorted by it: paperId, title, authors, venue, year, publication date, counts,
                and externalIds as the dataset gives them (JSON)
    paper_ids   every 40-hex paperId (as 20 bytes) to its corpusid, with the dataset's `primary` flag
    arxiv_ids   every arXiv ID in papers.externalids to its corpusid
    abstracts   abstract and open-access information, by corpusid
    tldrs       TLDR model and text, by corpusid
    refs        citation edges sorted by citing paper: a paper's references, in one range read; with each edge's
                citationid, which a diff's delete files name
    cites       the same edges sorted by cited paper: a paper's citations; edges with no cited paper are left out
    meta        the release ID, and when each table was built from how many files

Each table is built by itself, replacing any earlier build of it, so a table can be rebuilt, or built once its dataset
has finished downloading, without touching the others. A dataset is built only once every file in its `files.txt` is
complete, as checked against its `manifest.json`. Each raw file is first converted to Parquet, with only the columns the
table needs, by one process per file (`store/stage/<table>/`, removed once the table is built; a stopped build resumes
with the files not yet converted), and the table is then sorted from the Parquet files, which DuckDB reads in parallel.
Sorting spills to `store/tmp/`, removed after the build. `papers` also keeps the fields of study (`fields`), for the
order in which our own embeddings are computed.
"""

import argparse
import json
import shutil
import sys
import time
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path

try:
    import duckdb
except ImportError:  # pragma: no cover
    sys.exit("error: the store needs DuckDB; run with `uv run --extra snapshot ...`")

MEMORY = "36GB"
# Each staging worker's memory; 12 of them stay well inside the server's 62 GB.
STAGE_MEMORY = "2GB"
# Some records are long (a paper with thousands of authors); read_json's default limit is 16 MB.
MAX_OBJECT = 64 << 20


def log(msg: str) -> None:
    """Print a timestamped line at once."""
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}", flush=True)


def run_of(name: str) -> str:
    """The export run a dataset file comes from: the first four parts of its name, `<date>_<time>_<n>_<tag>`."""
    return "_".join(name.split("_")[:4])


class MixedRunsError(ValueError):
    """A dataset's files come from more than one export run, which may hold the same records twice."""


def complete(folder: Path, runs: dict[str, str]) -> list[Path]:
    """The dataset's files, if every file listed in `files.txt` is on disk at its manifest size; else raise.

    The files of one dataset should come from one export run. Release 2026-11-17 listed two for `citations`, the second
    repeating nine-tenths of the first's edges, so a dataset with more than one is refused unless `runs` names the one
    to build from.
    """
    listed = (folder / "files.txt").read_text().split()
    found = sorted({run_of(n) for n in listed})
    if len(found) > 1:
        chosen = runs.get(folder.name)
        if chosen not in found:
            msg = (
                f"{folder.name}: files from {len(found)} export runs ({', '.join(found)}), which may hold the same "
                f"records twice; check them, then name the run to build from with --run {folder.name}=<run>"
            )
            raise MixedRunsError(msg)
        listed = [n for n in listed if run_of(n) == chosen]
    sizes: dict[str, int] = json.loads((folder / "manifest.json").read_text())
    missing = [n for n in listed if not (folder / n).exists() or (folder / n).stat().st_size != sizes.get(n)]
    if missing or not listed:
        msg = f"{folder.name}: {len(missing)} of {len(listed)} files not yet complete; download it first"
        raise FileNotFoundError(msg)
    return [folder / n for n in listed]


def read_json(file: Path, columns: dict[str, str]) -> str:
    """A read_json call over one raw file that parses only `columns`, with their types."""
    cols = "{" + ", ".join(f"'{k}': '{v}'" for k, v in columns.items()) + "}"
    return (
        f"read_json('{file}', format='newline_delimited', compression='gzip', columns={cols}, "
        f"maximum_object_size={MAX_OBJECT})"
    )


def stage_one(file: Path, columns: dict[str, str], out: Path) -> None:
    """Convert one raw file to Parquet with only `columns`, in this process alone.

    Written to a temporary name and renamed once complete, so a stopped build resumes with the files not yet staged.
    """
    tmp = out.with_suffix(".tmp")
    con = duckdb.connect()
    con.execute(f"SET threads=1; SET memory_limit='{STAGE_MEMORY}'; SET preserve_insertion_order=false")
    con.execute("SET enable_progress_bar=false")
    # The paths are this module's own listing of the release, the columns its fixed text.
    sql = f"COPY (SELECT * FROM {read_json(file, columns)}) TO '{tmp}' (FORMAT parquet, COMPRESSION zstd)"  # noqa: S608
    con.execute(sql)
    con.close()
    tmp.replace(out)


def stage(files: list[Path], columns: dict[str, str], folder: Path, workers: int) -> str:
    """Stage every raw file as Parquet in `folder`, `workers` files at once; a read_parquet call over them all.

    DuckDB reads a gzip file with one thread, and few such files at once, so a build that reads the raw files directly
    leaves most cores idle; each worker here is a process of its own, and the Parquet files are read in parallel.
    """
    folder.mkdir(parents=True, exist_ok=True)
    outs = [folder / f"{f.name.removesuffix('.gz')}.parquet" for f in files]
    todo = [(f, o) for f, o in zip(files, outs, strict=True) if not o.exists()]
    if todo:
        log(f"  staging {len(todo)} of {len(files)} files as Parquet, {workers} at a time")
        with ProcessPoolExecutor(workers) as pool:
            jobs = [pool.submit(stage_one, f, columns, o) for f, o in todo]
            for n, job in enumerate(as_completed(jobs), 1):
                job.result()
                if n % 50 == 0 or n == len(jobs):
                    log(f"  staged {n} of {len(jobs)}")
    return "read_parquet([" + ", ".join(f"'{o}'" for o in outs) + "])"


def select(columns: str, src: str, order: str, where: str = "") -> str:
    """A SELECT of `columns` from `src`, filtered by `where` if given, ordered by `order`."""
    clause = f" WHERE {where}" if where else ""
    # Every part is fixed text of this module or a path it listed itself, never outside input.
    return f"SELECT {columns} FROM {src}{clause} ORDER BY {order}"  # noqa: S608


@dataclass(frozen=True)
class Table:
    """How a table is built: the dataset and raw columns it reads, if any, and its query over them (`src`)."""

    dataset: str
    columns: dict[str, str] | None
    query: Callable[[str], str]


TABLES: dict[str, Table] = {
    "papers": Table(
        "papers",
        {
            "corpusid": "BIGINT",
            "url": "VARCHAR",
            "externalids": "JSON",
            "title": "VARCHAR",
            "authors": "STRUCT(authorId VARCHAR, name VARCHAR)[]",
            "venue": "VARCHAR",
            "year": "INTEGER",
            "publicationdate": "VARCHAR",
            "citationcount": "INTEGER",
            "referencecount": "INTEGER",
            "s2fieldsofstudy": "STRUCT(category VARCHAR, source VARCHAR)[]",
        },
        lambda src: select(
            "corpusid, regexp_extract(url, '[0-9a-f]{40}$') AS paperid, externalids, title, authors, venue, year, "
            "publicationdate, citationcount, referencecount, s2fieldsofstudy AS fields",
            src,
            "corpusid",
        ),
    ),
    # From the papers table already built.
    "arxiv_ids": Table(
        "papers",
        None,
        lambda _: select(
            "externalids->>'ArXiv' AS arxiv, corpusid", "papers", "arxiv", "externalids->>'ArXiv' IS NOT NULL"
        ),
    ),
    # Each 40-hex paperId, as 20 bytes.
    "paper_ids": Table(
        "paper-ids",
        {"sha": "VARCHAR", "corpusid": "BIGINT", "primary": "BOOLEAN"},
        lambda src: select('unhex(sha) AS sha, corpusid, "primary"', src, "sha"),
    ),
    "abstracts": Table(
        "abstracts",
        {
            "corpusid": "BIGINT",
            "abstract": "VARCHAR",
            "openaccessinfo": "STRUCT(url VARCHAR, status VARCHAR, license VARCHAR, disclaimer VARCHAR)",
        },
        lambda src: select(
            "corpusid, abstract, openaccessinfo.url AS oa_url, openaccessinfo.status AS oa_status, "
            "openaccessinfo.license AS oa_license, openaccessinfo.disclaimer AS oa_disclaimer",
            src,
            "corpusid",
        ),
    ),
    "tldrs": Table(
        "tldrs",
        {"corpusid": "BIGINT", "model": "VARCHAR", "text": "VARCHAR"},
        lambda src: select("corpusid, model, text", src, "corpusid"),
    ),
    # Citation edges without their contexts and intents. Each keeps its citationid, which the diffs delete by, and an
    # edge whose cited paper is unknown is kept, as the API lists it among the references.
    "refs": Table(
        "citations",
        {"citationid": "BIGINT", "citingcorpusid": "BIGINT", "citedcorpusid": "BIGINT"},
        lambda src: select("citingcorpusid AS citing, citedcorpusid AS cited, citationid", src, "citing, cited"),
    ),
    # From the refs table already built: the edges with a known cited paper, by cited paper.
    "cites": Table("citations", None, lambda _: select("cited, citing", "refs", "cited, citing", "cited IS NOT NULL")),
}


def build(release_dir: Path, tables: list[str], threads: int, runs: dict[str, str] | None = None) -> None:
    """Build each of `tables` into the store of `release_dir`, in the order given; `runs` as for `complete`."""
    runs = runs or {}
    store = release_dir / "store"
    tmp = store / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(store / "s2.duckdb"))
    con.execute(f"SET threads={threads}; SET memory_limit='{MEMORY}'; SET temp_directory='{tmp}'")
    con.execute("SET preserve_insertion_order=false; SET enable_progress_bar=false")
    con.execute("CREATE TABLE IF NOT EXISTS meta (key VARCHAR PRIMARY KEY, value VARCHAR)")
    con.execute("INSERT OR REPLACE INTO meta VALUES ('release', ?)", [release_dir.name])
    for table in tables:
        spec = TABLES[table]
        files = complete(release_dir / spec.dataset, runs)
        began = time.monotonic()
        log(f"{table}: building from {len(files)} files of {spec.dataset}")
        src = stage(files, spec.columns, store / "stage" / table, threads) if spec.columns else ""
        con.execute(f"CREATE OR REPLACE TABLE {table} AS {spec.query(src)}")
        rows = con.execute("SELECT estimated_size FROM duckdb_tables() WHERE table_name = ?", [table]).fetchone()
        built = json.dumps(
            {
                "files": len(files),
                "runs": sorted({run_of(f.name) for f in files}),
                "rows": rows[0] if rows else 0,
                "at": time.strftime("%FT%T"),
            }
        )
        con.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", [f"built:{table}", built])
        log(f"{table}: {built} in {(time.monotonic() - began) / 60:.1f} min")
        con.execute("CHECKPOINT")
        shutil.rmtree(store / "stage" / table, ignore_errors=True)
    con.execute("CHECKPOINT")
    con.close()
    shutil.rmtree(tmp, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    """Run the build named in `argv`."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("release_dir", type=Path)
    parser.add_argument("--tables", default=",".join(TABLES), help="comma-separated, built in this order")
    parser.add_argument("--threads", type=int, default=12)
    parser.add_argument(
        "--run",
        action="append",
        default=[],
        metavar="DATASET=RUN",
        help="the export run to build a dataset from, when its files come from more than one",
    )
    args = parser.parse_args(argv)
    runs = dict(r.split("=", 1) for r in args.run)
    tables = args.tables.split(",")
    unknown = [t for t in tables if t not in TABLES]
    if unknown:
        parser.error(f"unknown tables: {', '.join(unknown)}; known: {', '.join(TABLES)}")
    try:
        build(args.release_dir, tables, args.threads, runs)
    except (FileNotFoundError, MixedRunsError) as e:
        log(f"error: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
