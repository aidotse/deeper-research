"""The phrase index, `deeper_research/s2_search.py`: stemmed phrases, stopwords, order by citations, paging."""

import json
from pathlib import Path

import pytest

duckdb = pytest.importorskip("duckdb")

from deeper_research import s2_search as ss  # noqa: E402

# corpusid: (title, abstract or None, citationCount)
PAPERS = {
    1: ("Large language models collapse", None, 10),
    2: ("On protein folds", "We study the large language model of proteins.", 500),
    3: ("Unrelated", "A large language and a model.", 1000),
    150: ("Protein folding at scale", None, 3),
}


def make_store(root: Path) -> Path:
    """A store of PAPERS, with lookup shards split at corpusid 100."""
    store = root / "store"
    (store / "lookup").mkdir(parents=True)
    con = duckdb.connect(str(store / "s2.duckdb"))
    con.execute("CREATE TABLE papers (corpusid BIGINT, title VARCHAR, citationcount INTEGER)")
    con.execute("CREATE TABLE abstracts (corpusid BIGINT, abstract VARCHAR)")
    for cid, (title, abstract, n) in PAPERS.items():
        con.execute("INSERT INTO papers VALUES (?, ?, ?)", [cid, title, n])
        if abstract:
            con.execute("INSERT INTO abstracts VALUES (?, ?)", [cid, abstract])
    con.close()
    shards = [["papers-00.sqlite", 0, 99], ["papers-01.sqlite", 100, 2**62]]
    (store / "lookup" / "meta.json").write_text(json.dumps({"papers": shards}))
    return store


def test_phrases_are_stemmed_ordered_and_paged(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Inflections match; a phrase must be contiguous; answers come most-cited first; a token gives the next page."""
    store = make_store(tmp_path)
    assert ss.build(store, workers=1)
    s = ss.Search(store)
    assert s.search('"large language model"', "citationCount:desc", None) == (2, [2, 1], None)
    assert s.search('"protein folding"', "citationCount:desc", None)[1] == [2, 150]
    assert s.search('"protein folding"', None, None)[1] == [2, 150]
    assert s.search('"the"', "citationCount:desc", None) == (0, [], None)
    monkeypatch.setattr(ss, "PAGE", 1)
    total, page, token = s.search('"large language model"', "citationCount:desc", None)
    assert (total, page) == (2, [2])
    assert token is not None
    assert s.search('"large language model"', "citationCount:desc", token) == (2, [1], None)


def test_query_forms() -> None:
    """A quoted phrase stays a phrase, punctuation splits words, and stopword-only parts drop out."""
    assert ss.fts_query('"chain-of-thought"') == '"chain of thought"'
    assert ss.fts_query('"COVID-19 vaccine"') == '"covid 19 vaccine"'
    assert ss.fts_query('"the" "graph neural network"') == '"graph neural network"'
    assert ss.fts_query('"of the"') is None
