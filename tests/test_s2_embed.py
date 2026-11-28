"""Our vectors' queue and input, `deeper_research/s2_embed.py`: who is embedded, in what order, from what text."""

from pathlib import Path

import numpy as np
import pytest

duckdb = pytest.importorskip("duckdb")

from deeper_research import s2_embed as se  # noqa: E402

# corpusid: (year, arXiv ID, fields, abstract, has a vector from Semantic Scholar)
PAPERS: dict[int, tuple[int, str | None, list[str], str | None, bool]] = {
    1: (2020, None, ["Biology"], "old biology", False),
    2: (2024, None, ["Biology"], "new biology", False),
    3: (2019, "1901.00001", [], "old arXiv", False),
    4: (2025, None, ["Computer Science"], "new CS", False),
    5: (2026, None, ["Computer Science"], "has a vector", True),
    6: (2026, None, ["Computer Science"], None, False),
    7: (2026, None, ["Computer Science"], "", False),
}


def make_release(root: Path) -> Path:
    """A release with a store of PAPERS and Semantic Scholar's vector ids, under `root/2026-11-17`."""
    release = root / "2026-11-17"
    (release / "store" / "tmp").mkdir(parents=True)
    con = duckdb.connect(str(release / "store" / "s2.duckdb"))
    con.execute(
        "CREATE TABLE papers (corpusid BIGINT, title VARCHAR, year INTEGER, externalids JSON,"
        " fields STRUCT(category VARCHAR, source VARCHAR)[])"
    )
    con.execute("CREATE TABLE abstracts (corpusid BIGINT, abstract VARCHAR)")
    for cid, (year, arxiv, fields, abstract, _) in PAPERS.items():
        ext = f'{{"ArXiv": "{arxiv}"}}' if arxiv else "{}"
        con.execute(
            "INSERT INTO papers VALUES (?, ?, ?, ?, ?)",
            [cid, f"title {cid}", year, ext, [{"category": f, "source": "s2"} for f in fields]],
        )
        if abstract is not None:
            con.execute("INSERT INTO abstracts VALUES (?, ?)", [cid, abstract])
    con.close()
    s2 = root / "vectors" / "s2" / "2026-11-17"
    s2.mkdir(parents=True)
    np.save(s2 / "0000.ids.npy", np.array([c for c, p in PAPERS.items() if p[4]], dtype=np.int64))
    return release


def test_queue_holds_papers_with_abstract_and_no_vector_cs_and_arxiv_first(tmp_path: Path) -> None:
    """Papers with a vector or no abstract are left out; arXiv and Computer Science come first, each newest first."""
    release = make_release(tmp_path)
    assert se.queue(release, tmp_path / "vectors") == 4
    q = str(tmp_path / "vectors" / "ours" / "2026-11-17" / "queue.parquet")
    rows = duckdb.execute("SELECT pos, corpusid FROM read_parquet(?) ORDER BY pos", [q]).fetchall()
    assert [(pos, cid) for pos, cid in rows] == [(0, 4), (1, 3), (2, 2), (3, 1)]


def test_input_text_and_hash() -> None:
    """The input is title, separator, abstract; its hash changes with either, and is the same on every run."""
    assert se.text_of("A title", "An abstract", "[SEP]") == "A title[SEP]An abstract"
    assert se.text_of(None, "An abstract", "[SEP]") == "[SEP]An abstract"
    h = se.text_hash("A title[SEP]An abstract")
    assert h == se.text_hash("A title[SEP]An abstract")
    assert h != se.text_hash("A title[SEP]An abstract, revised")
    assert 0 <= h < 2**64
