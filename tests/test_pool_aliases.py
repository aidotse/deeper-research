"""A merged record's citations count for the paper it was merged into (deeper_research/pool.py, `apply_aliases`).

The review of E54's merge on model-collapse: 196 pool papers cited the seed through either of its two records, but
only 115 through the arXiv record, so a merge that only dropped the other record lost 81 citations.
"""

import contextlib
import io
import json
from typing import Any

import pytest

from deeper_research import assign, pool
from tests.gates import G, T, build, clean


def test_references_to_a_merged_record_point_at_the_kept_one() -> None:
    """A reference to the merged record becomes one to the kept record, once, and never to the citing paper itself."""
    records: dict[str, Any] = {
        "a": {"s2": "S_a", "refs": ["S_old", "S_new", "S_x"]},
        "b": {"s2": "S_b", "refs": ["S_old"]},
        "keep": {"s2": "S_new", "refs": ["S_old", "S_y"]},
    }
    assert pool.apply_aliases(records, {"S_old": "S_new"}) == 3
    assert records["a"]["refs"] == ["S_new", "S_x"]
    assert records["b"]["refs"] == ["S_new"]
    assert records["keep"]["refs"] == ["S_y"]
    assert pool.apply_aliases(records, {"S_old": "S_new"}) == 0
    assert records["a"]["refs_fetched"] == ["S_old", "S_new", "S_x"]  # as fetched, kept for an undo


def test_an_alias_is_undone_when_its_record_is_back_in_the_pool() -> None:
    """Re-adding a merged record, or dropping its alias, gives every record its fetched references back."""
    records: dict[str, Any] = {"a": {"s2": "S_a", "refs": ["S_old", "S_x"]}, "old": {"s2": "S_old", "refs": []}}
    pool.apply_aliases(records, {"S_old": "S_new"})
    assert records["a"]["refs"] == ["S_new", "S_x"]
    assert pool.apply_aliases(records, {"S_old": "S_new"}, in_pool={"S_old"}) == 1
    assert records["a"]["refs"] == ["S_old", "S_x"]
    assert "refs_fetched" not in records["a"]
    pool.apply_aliases(records, {"S_old": "S_new"})
    assert pool.apply_aliases(records, {}) == 1
    assert records["a"]["refs"] == ["S_old", "S_x"]


def test_aliases_chain_and_cycles_end() -> None:
    """A record merged into one later merged follows both; a cycle stops rather than loops."""
    assert pool.resolve({"S1": "S2", "S2": "S3"}, "S1") == "S3"
    assert pool.resolve({"S1": "S2", "S2": "S1"}, "S1") in {"S1", "S2"}


def test_merge_combines_citations_and_a_refresh_keeps_them(monkeypatch: pytest.MonkeyPatch) -> None:
    """After merge, papers citing the other record cite the kept one; a --refresh refetch applies it again."""
    f = build()
    try:
        data = json.loads((G / "pool.json").read_text())
        papers = data["papers"]
        keep, other = f["expanded"][0], f["expanded"][1]
        citer = next(p for p in assign.pool_ids(T) if p not in (keep, other))
        papers[citer]["refs"] = sorted({*papers[citer]["refs"], papers[other]["s2"]} - {papers[keep]["s2"]})
        (G / "pool.json").write_text(json.dumps(data))
        old, new = papers[other]["s2"], papers[keep]["s2"]

        def offline(*a: object, **kw: object) -> None:
            raise AssertionError("merge fetches nothing")

        monkeypatch.setattr(pool, "get_json", offline)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            assert assign.merge(T, keep, other) == 0
        after = json.loads((G / "pool.json").read_text())
        assert after["aliases"] == {old: new}
        assert new in after["papers"][citer]["refs"] and old not in after["papers"][citer]["refs"]
        assert f"now cite {keep}" in out.getvalue()

        # A --refresh refetches every record from Semantic Scholar, here a fake that cites the merged record.
        def fake(url: str, body: dict[str, Any]) -> list[dict[str, Any]]:
            return [
                {"paperId": f"S{i}", "references": [{"paperId": old}], "authors": [], "embedding": {"vector": [1.0]}}
                for i, _ in enumerate(body["ids"])
            ]

        monkeypatch.setattr(pool, "get_json", fake)
        with contextlib.redirect_stdout(io.StringIO()):
            pool.main([T, "--refresh"])
        again = json.loads((G / "pool.json").read_text())
        assert again["aliases"] == {old: new}
        assert all(r["refs"] == [new] for p, r in again["papers"].items() if p in assign.pool_ids(T))
    finally:
        clean()


@pytest.mark.parametrize("gone", ["record", "file"])
def test_merge_without_records_is_refused_before_any_change(gone: str) -> None:
    """A merge without both records in pool.json, or without the file, changes nothing (the review's finding)."""
    f = build()
    try:
        keep, other = f["expanded"][0], f["expanded"][1]
        if gone == "file":
            (G / "pool.json").unlink()
        else:
            data = json.loads((G / "pool.json").read_text())
            del data["papers"][other]
            (G / "pool.json").write_text(json.dumps(data))
        before = assign.pool_ids(T)
        with pytest.raises(SystemExit, match="nothing merged"):
            assign.merge(T, keep, other)
        assert assign.pool_ids(T) == before
    finally:
        clean()
