"""The check's note on two records of one work under different titles (deeper_research/check.py, `version_pairs`).

The audit finding E54: the Nature version of a seed, retitled, sat in the pool beside its arXiv preprint, and nothing
in the check could tie them, since their titles differ.
"""

import contextlib
import io
import json
import shutil
from typing import Any

import pytest

from deeper_research import check, pool
from deeper_research.check import version_pairs


def rec(authors: list[str | None], emb: list[float], arxiv: str | None = None) -> dict[str, Any]:
    """A pool.json record with the fields the note reads."""
    return {"authors": authors, "embedding": emb, "arxiv": arxiv}


TITLES = {
    "2305.17493": "The Curse of Recursion: Training on Generated Data Makes Models Forget",
    "CorpusId:271448069": "AI models collapse when trained on recursively generated data",
    "2303.01255": "Combining Generative AI and the Internet",
    "2306.06130": "Towards Understanding the Interplay of Generative AI and the Internet",
}


def test_retitled_venue_record_is_noted() -> None:
    """A CorpusId record sharing two authors with an arXiv paper and close in text is paired with it."""
    records = {
        "2305.17493": rec(["a1", "a2", "a3"], [1.0, 0.1, 0.0]),
        "CorpusId:271448069": rec(["a2", "a3", "a1"], [1.0, 0.12, 0.0]),
        "2303.01255": rec(["b1", "b2"], [0.0, 1.0, 0.0]),
        "2306.06130": rec(["b1", "b2"], [0.0, 1.0, 0.01]),
    }
    pairs = version_pairs(TITLES, records)
    assert [(v, a, n) for v, a, n, _ in pairs] == [("CorpusId:271448069", "2305.17493", 3)]
    assert pairs[0][3] > 0.99


def test_two_arxiv_papers_are_never_paired() -> None:
    """Two arXiv IDs are two submissions, however close: a revision on arXiv keeps its ID."""
    records = {p: rec(["b1", "b2"], [0.0, 1.0, 0.0]) for p in TITLES}
    records["CorpusId:271448069"] = rec(["z9"], [0.0, 1.0, 0.0])
    assert version_pairs(TITLES, records) == []


def test_one_shared_author_or_far_text_is_not_paired() -> None:
    """One shared author of several, or text below SAME_WORK, is not a pair."""
    records = {
        "2305.17493": rec(["a1", "a2"], [1.0, 0.0, 0.0]),
        "CorpusId:271448069": rec(["a1", "x2"], [1.0, 0.0, 0.0]),
        "2303.01255": rec(["c1", "c2"], [1.0, 0.0, 0.0]),
        "2306.06130": rec([], [0.0, 1.0, 0.0]),
    }
    assert version_pairs(TITLES, records) == []
    records["CorpusId:271448069"] = rec(["c1", "c2"], [0.0, 0.0, 1.0])
    assert version_pairs(TITLES, records) == []


def test_venue_record_with_an_arxiv_id_is_left_to_the_failure() -> None:
    """A CorpusId record that knows its arXiv ID already fails the check; the note leaves it out."""
    records = {
        "2305.17493": rec(["a1", "a2"], [1.0, 0.0, 0.0]),
        "CorpusId:271448069": rec(["a1", "a2"], [1.0, 0.0, 0.0], arxiv="2305.17493"),
    }
    assert version_pairs(TITLES, records) == []


def test_author_without_an_id_still_counts() -> None:
    """Papers whose authors mostly lack IDs are not single-author: one shared author does not pair them."""
    records = {
        "2305.17493": rec(["a1", None, None], [1.0, 0.0, 0.0]),
        "CorpusId:271448069": rec(["a1", None, None, None, None], [1.0, 0.0, 0.0]),
    }
    assert version_pairs(TITLES, records) == []
    records["2305.17493"] = records["CorpusId:271448069"] = rec(["a1"], [1.0, 0.0, 0.0])
    assert [p[:3] for p in version_pairs(TITLES, records)] == [("CorpusId:271448069", "2305.17493", 1)]


def test_common_author_id_matches_nothing() -> None:
    """An author ID on more than COMMON_AUTHOR pool papers, such as an affiliation, is no sign of one work."""
    many = {f"24{i:02d}.00001": "t" for i in range(check.COMMON_AUTHOR + 1)}
    titles = {**many, "CorpusId:1": "venue"}
    records: dict[str, Any] = {p: rec(["inst", f"x{p}"], [1.0, 0.0]) for p in many}
    records["CorpusId:1"] = rec(["inst", "y"], [1.0, 0.0])
    assert version_pairs(titles, records) == []


def test_older_pool_is_noted() -> None:
    """A pool fetched before authors were kept gets a note saying pool.py fetches them, not a silent nothing."""
    notes: list[str] = []
    old = {"2305.17493": {"embedding": [1.0]}, "CorpusId:271448069": {"embedding": [1.0], "authors": ["a"]}}
    titles = {k: TITLES[k] for k in old}
    path = check.ROOT / "graphs" / "zz-versions-note" / "pool.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        path.write_text(json.dumps({"papers": old}))
        check.check_duplicates("zz-versions-note", titles, [], notes)
    finally:
        shutil.rmtree(path.parent)
    assert any(n.startswith("1 pool record(s) without author IDs") for n in notes)


def test_backfill_gives_an_unknown_paper_no_authors(monkeypatch: pytest.MonkeyPatch) -> None:
    """A paper Semantic Scholar returns nothing for gets `authors: []`, so it is not asked for again on every run."""
    monkeypatch.setattr(pool, "get_json", lambda url, body: [None] * len(body["ids"]))
    records: dict[str, Any] = {"2305.17493": {"embedding": []}}
    saved: dict[str, Any] = {}
    with contextlib.redirect_stdout(io.StringIO()):
        pool.backfill(["2305.17493"], records, saved.update)
    assert saved["2305.17493"]["authors"] == []
    assert "arxiv" not in saved["2305.17493"]
