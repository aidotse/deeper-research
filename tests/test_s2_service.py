"""The local API, `deeper_research/s2_service.py`: the live API's form, caps and errors, on a small release."""

import json
from pathlib import Path
from typing import Any

import numpy as np
import pytest

duckdb = pytest.importorskip("duckdb")

from deeper_research import s2_lookup as lk  # noqa: E402
from deeper_research import s2_service as svc  # noqa: E402
from deeper_research import s2_versions as sv  # noqa: E402

RELEASE = "2026-11-17"
DISCLAIMER = "Notice: Paper or abstract available at https://arxiv.org/abs/2601.00001."
# corpusid: (citationCount, publication date, has an open-access disclaimer, has a vector)
PAPERS = {
    1: (50, "2026-11-01", True, True),
    2: (5, "2026-10-20", False, True),
    3: (900, "2020-01-01", True, True),
    4: (0, "2026-11-10", True, False),
}
REFS = [(1, 2), (1, 3), (1, None), (2, 3), (4, 1)]


def sha(cid: int) -> str:
    """A paper's 40-hex paperId."""
    return f"{cid:040x}"


def record(cid: int) -> dict[str, Any]:
    """A paper's record in the lookup files."""
    count, day, disclaimer, _ = PAPERS[cid]
    rec: dict[str, Any] = {
        "paperId": sha(cid),
        "title": f"Paper {cid}",
        "authors": [{"authorId": str(cid), "name": f"Author {cid}"}],
        "year": int(day[:4]),
        "publicationDate": day,
        "citationCount": count,
        "referenceCount": sum(1 for a, _ in REFS if a == cid),
        "externalIds": {"ArXiv": f"2601.0000{cid}", "DOI": None},
        "abstract": f"Abstract {cid}",
        "oa": {"url": "", "status": None, "disclaimer": DISCLAIMER if disclaimer else None},
        "tldr": {"model": "tldr@v2.0.0", "text": None},
    }
    return rec


def make_release(root: Path) -> tuple[Path, Path]:
    """A release of PAPERS: its store, lookup files, vectors and version table."""
    release = root / RELEASE
    (release / "store" / "lookup").mkdir(parents=True)
    con = duckdb.connect(str(release / "store" / "s2.duckdb"))
    con.execute("CREATE TABLE papers (corpusid BIGINT, publicationdate VARCHAR)")
    con.executemany("INSERT INTO papers VALUES (?, ?)", [[c, p[1]] for c, p in PAPERS.items()])
    con.execute("CREATE TABLE refs (citing BIGINT, cited BIGINT)")
    con.executemany("INSERT INTO refs VALUES (?, ?)", [list(e) for e in REFS])
    con.execute("CREATE TABLE cites AS SELECT cited, citing FROM refs WHERE cited IS NOT NULL")
    con.close()
    folder = release / "store" / "lookup"
    (folder / "meta.json").write_text(json.dumps({"papers": [["papers-00.sqlite", 0, 2**62]]}))
    db = lk.new_db(folder / "papers-00.sqlite", "CREATE TABLE paper (corpusid INTEGER PRIMARY KEY, rec BLOB NOT NULL);")
    db.executemany("INSERT INTO paper VALUES (?, ?)", [[c, lk.pack(json.dumps(record(c)))] for c in PAPERS])
    db.commit()
    for h in lk.HEX:
        db = lk.new_db(
            folder / f"ids-{h}.sqlite",
            "CREATE TABLE ids (sha BLOB PRIMARY KEY, corpusid INTEGER, main INTEGER) WITHOUT ROWID;",
        )
        db.executemany(
            "INSERT INTO ids VALUES (?, ?, 1)", [[bytes.fromhex(sha(c)), c] for c in PAPERS if sha(c)[0] == h]
        )
        db.commit()
    db = lk.new_db(
        folder / "arxiv.sqlite", "CREATE TABLE arxiv (arxiv TEXT PRIMARY KEY, corpusid INTEGER) WITHOUT ROWID;"
    )
    db.executemany("INSERT INTO arxiv VALUES (?, ?)", [[f"2601.0000{c}", c] for c in PAPERS])
    db.commit()
    vectors = root / "vectors"
    (vectors / "s2" / RELEASE).mkdir(parents=True)
    (vectors / "ours" / RELEASE).mkdir(parents=True)
    with_vec = [c for c, p in PAPERS.items() if p[3]]
    np.save(vectors / "s2" / RELEASE / "0000.ids.npy", np.array(with_vec, dtype=np.int64))
    vecs = np.eye(768, dtype=np.float16)[: len(with_vec)]
    vecs[1] = vecs[0] * 0.9 + vecs[1] * 0.1  # paper 2 lies near paper 1
    np.save(vectors / "s2" / RELEASE / "0000.npy", vecs)
    meta = {"model": "m", "model_revision": "r", "adapter": "a", "adapter_revision": "ar", "input": "t"}
    (vectors / "ours" / RELEASE / "meta.json").write_text(json.dumps(meta | {"max_tokens": 5, "versions": {}}))
    sv.build(vectors, RELEASE, work=root)
    return release, vectors


@pytest.fixture(scope="module")
def snap(tmp_path_factory: pytest.TempPathFactory) -> svc.Snapshot:
    """The service's view of the small release."""
    release, vectors = make_release(tmp_path_factory.mktemp("s2"))
    return svc.Snapshot(release, vectors)


def test_batch_form_matches_the_live_api(snap: svc.Snapshot) -> None:
    """Keys in the live order, fields added unasked, nulls kept, CorpusId an integer, unknown papers null."""
    out = snap.batch("abstract,externalIds,embedding.specter_v2", ["CorpusId:1", "ARXIV:2601.00004", "CorpusId:99"])
    assert out[2] is None
    one, four = out[0], out[1]
    assert one is not None and four is not None
    assert list(one) == ["paperId", "externalIds", "title", "openAccessPdf", "embedding", "authors", "abstract"]
    assert one["externalIds"] == {"ArXiv": "2601.00001", "CorpusId": 1}
    assert one["openAccessPdf"] == {"url": "", "status": None, "license": None, "disclaimer": DISCLAIMER}
    assert len(one["embedding"]["vector"]) == 768
    assert four["embedding"] is None
    assert snap.batch("tldr", [sha(1)])[0] == {
        "paperId": sha(1),
        "title": "Paper 1",
        "openAccessPdf": one["openAccessPdf"],
        "tldr": {"model": "tldr@v2.0.0", "text": None},
        "authors": [{"authorId": "1", "name": "Author 1"}],
    }


def test_references_elided_and_unresolved(snap: svc.Snapshot) -> None:
    """A paper with no disclaimer gets null references; an unresolved reference keeps its place with a null paperId."""
    one, two = snap.batch("references.paperId", ["CorpusId:1", "CorpusId:2"])
    assert one is not None and two is not None
    assert one["references"] == [{"paperId": sha(2)}, {"paperId": sha(3)}, {"paperId": None}]
    assert two["references"] is None
    assert snap.page("CorpusId:2", "references", {})["data"] is None


def test_citation_budget_goes_to_the_most_cited(snap: svc.Snapshot, monkeypatch: pytest.MonkeyPatch) -> None:
    """The batch's citation entries are shared, the most-cited paper served first."""
    monkeypatch.setattr(svc, "CITATION_BUDGET", 2)
    one, three = snap.batch("citations.paperId", ["CorpusId:1", "CorpusId:3"])
    assert one is not None and three is not None
    assert three["citations"] == [{"paperId": sha(1)}, {"paperId": sha(2)}]
    assert one["citations"] == []


def test_paging_caps_and_errors(snap: svc.Snapshot) -> None:
    """Pages carry `next` while more remain; offset plus limit stays under 10,000; an unknown paper is a 404."""
    first = snap.page("CorpusId:3", "citations", {"limit": "1"})
    assert first == {"offset": 0, "next": 1, "data": [{"citingPaper": {"paperId": sha(1)}}]}
    assert snap.page("CorpusId:3", "citations", {"limit": "1", "offset": "1"})["data"] == [
        {"citingPaper": {"paperId": sha(2)}}
    ]
    refs = snap.page("CorpusId:1", "references", {"fields": "paperId"})
    assert list(refs) == ["offset", "citingPaperInfo", "data"]
    with pytest.raises(svc.ApiError, match="offset \\+ limit must be < 10000"):
        snap.page("CorpusId:3", "citations", {"limit": "1000", "offset": "9000"})
    with pytest.raises(svc.ApiError, match="not found") as e:
        snap.page("CorpusId:99", "citations", {})
    assert e.value.status == 404
    with pytest.raises(svc.ApiError, match="Unrecognized"):
        snap.batch("nonsense", ["CorpusId:1"])


def test_recommendations_are_recent_neighbours_without_the_seeds(snap: svc.Snapshot) -> None:
    """Only papers of the release's last RECENT_DAYS, nearest the seeds first, the seeds themselves left out."""
    out = snap.recommend("paperId,externalIds", 10, [sha(1), "0" * 40])["recommendedPapers"]
    assert [p["paperId"] for p in out] == [sha(2)]  # 3 is old, 4 has no vector
    assert out[0]["externalIds"]["CorpusId"] == 2
    with pytest.raises(svc.ApiError) as e:
        svc.dispatch(snap, "GET", "/graph/v1/paper/search", {}, {})
    assert e.value.status == 404
    with pytest.raises(svc.ApiError, match="not built") as e:  # this small release has no phrase index
        svc.dispatch(snap, "GET", "/graph/v1/paper/search/bulk", {"query": '"x"'}, {})
    assert e.value.status == 404
