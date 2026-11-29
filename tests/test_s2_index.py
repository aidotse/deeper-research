"""The neighbour index, `deeper_research/s2_index.py`: papers of the release only, found again, re-scored exactly."""

import json
from pathlib import Path

import numpy as np
import pytest

faiss = pytest.importorskip("faiss")
duckdb = pytest.importorskip("duckdb")

from deeper_research import s2_index as si  # noqa: E402
from deeper_research import s2_versions as sv  # noqa: E402

RELEASE = "2026-11-17"


def make_release(root: Path, n: int) -> tuple[Path, Path, np.ndarray]:
    """A release of papers 1..n with random vectors, half Semantic Scholar's and half ours, plus an orphan vector."""
    rng = np.random.default_rng(0)
    vecs = rng.standard_normal((n + 1, si.DIM)).astype(np.float16)
    ids = np.arange(1, n + 2, dtype=np.int64)  # the last, n + 1, is not a paper of the release
    vectors = root / "vectors"
    for source, part in (("s2", slice(0, n // 2)), ("ours", slice(n // 2, n + 1))):
        folder = vectors / source / RELEASE
        folder.mkdir(parents=True)
        np.save(folder / "0000.ids.npy", ids[part])
        np.save(folder / "0000.npy", vecs[part])
        if source == "ours":
            np.save(folder / "0000.hash.npy", np.zeros(len(ids[part]), np.uint64))
    meta = {"model": "m", "model_revision": "r", "adapter": "a", "adapter_revision": "ar", "input": "t"}
    (vectors / "ours" / RELEASE / "meta.json").write_text(json.dumps(meta | {"max_tokens": 5, "versions": {}}))
    sv.build(vectors, RELEASE, work=root)
    release = root / RELEASE
    (release / "store").mkdir(parents=True)
    con = duckdb.connect(str(release / "store" / "s2.duckdb"))
    con.execute("CREATE TABLE papers AS SELECT range AS corpusid FROM range(1, ?)", [n + 1])
    con.close()
    return vectors, release, vecs


def test_index_finds_each_paper_and_leaves_out_others(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A paper's own vector finds it first, at cosine 1; a vector of a paper not in the release is not indexed."""
    monkeypatch.setattr(si, "FACTORY", "IVF4,PQ8")
    monkeypatch.setattr(si, "NPROBE", 4)
    monkeypatch.setattr(si, "TRAIN", 300)
    vectors, release, vecs = make_release(tmp_path, 300)
    meta = si.build(vectors, release, work=tmp_path)
    assert meta["vectors"] == 300
    assert meta["factory"] == "IVF4,PQ8"
    index = si.Index(vectors, RELEASE)
    hits = index.search(vecs[[0, 200, 300]].astype(np.float32), k=3, candidates=300)
    assert hits[0][0][0] == 1
    assert hits[1][0][0] == 201
    assert hits[0][0][1] == pytest.approx(1.0, abs=1e-3)
    assert all(c != 301 for row in hits for c, _ in row)
    assert [s for _, s in hits[1]] == sorted((s for _, s in hits[1]), reverse=True)
