"""The vector version table, `deeper_research/s2_versions.py`: a pass reads its release's vectors; the rule holds."""

import json
import sqlite3
from pathlib import Path

import numpy as np
import pytest

from deeper_research import s2_versions as sv

DIM = 4


def shard(vectors: Path, source: str, release: str, n: int, ids: list[int], value: float, hashes: bool) -> None:
    """Shard n of a source and release: one vector per paper, every value `value`, with hashes for ours."""
    folder = vectors / source / release
    folder.mkdir(parents=True, exist_ok=True)
    np.save(folder / f"{n:04d}.ids.npy", np.array(ids, dtype=np.int64))
    np.save(folder / f"{n:04d}.npy", np.full((len(ids), DIM), value, dtype=np.float16))
    if hashes:
        np.save(folder / f"{n:04d}.hash.npy", np.array([2**64 - 1 - c for c in ids], dtype=np.uint64))


def first_release(root: Path) -> Path:
    """Release 2026-11-17: Semantic Scholar's vectors for papers 1 and 3, ours for 2 and 4."""
    vectors = root / "vectors"
    shard(vectors, "s2", "2026-11-17", 0, [3, 1], 1.0, hashes=False)
    shard(vectors, "ours", "2026-11-17", 0, [4, 2], 2.0, hashes=True)
    meta = {
        "model": "m",
        "model_revision": "r",
        "adapter": "a",
        "adapter_revision": "ar",
        "input": "t",
        "max_tokens": 5,
    }
    (vectors / "ours" / "2026-11-17" / "meta.json").write_text(json.dumps(meta | {"versions": {}}))
    assert sv.build(vectors, "2026-11-17", work=root) == 4
    return vectors


def test_build_reads_back_each_vector_with_its_source(tmp_path: Path) -> None:
    """Each vector is read from its shard and row; ours carry their input hash, unsigned; unknown papers left out."""
    v = sv.Versions(first_release(tmp_path))
    got = v.vectors([1, 2, 3, 4, 99])
    assert sorted(got) == [1, 2, 3, 4]
    assert float(got[1][0]) == 1.0
    assert float(got[4][0]) == 2.0
    assert v.source([1, 2]) == {1: "s2", 2: "ours"}
    assert v.where([2])[2][2] == 2**64 - 1 - 2
    assert v.where([1])[1][2] is None
    with pytest.raises(FileExistsError):  # a later release is an update, not a second build
        sv.build(tmp_path / "vectors", "2026-11-17", work=tmp_path)


def test_update_supersedes_without_overwriting(tmp_path: Path) -> None:
    """An update: S2's new vector replaces ours, a deleted paper loses its vector; the old release reads as before."""
    vectors = first_release(tmp_path)
    shard(vectors, "s2", "2026-11-24", 0, [2], 3.0, hashes=False)
    db = sqlite3.connect(vectors / "versions.sqlite")
    rel = sv.add_release(db, "2026-11-24", {})
    sid = sv.add_shard(db, "s2/2026-11-24/0000.npy", "s2", sv.S2_MODEL)
    assert sv.add(db, rel, sid, np.array([2]), None) == 1
    assert sv.retire(db, rel, [4]) == 1
    db.commit()
    db.close()
    v = sv.Versions(vectors)
    new, old = v.vectors([1, 2, 4]), v.vectors([1, 2, 4], release="2026-11-17")
    assert sorted(new) == [1, 2]
    assert float(new[2][0]) == 3.0
    assert sorted(old) == [1, 2, 4]
    assert float(old[2][0]) == 2.0
    assert v.source([2]) == {2: "s2"}
    with pytest.raises(KeyError, match="2026-12-01"):
        v.vectors([1], release="2026-12-01")


def test_rule_and_release_order(tmp_path: Path) -> None:
    """Ours never replaces Semantic Scholar's vector, and releases must come in order."""
    vectors = first_release(tmp_path)
    db = sqlite3.connect(vectors / "versions.sqlite")
    with pytest.raises(ValueError, match="not later"):
        sv.add_release(db, "2026-11-10", {})
    rel = sv.add_release(db, "2026-11-24", {})
    sid = sv.add_shard(db, "ours/2026-11-24/0000.npy", "ours", {"model": "m"})
    with pytest.raises(sv.RuleError, match="1 papers"):
        sv.add(db, rel, sid, np.array([1, 2]), np.array([7, 8], dtype=np.uint64))
    assert db.execute("SELECT count(*) FROM vector WHERE from_release = ?", [rel]).fetchone()[0] == 0
    assert sv.add(db, rel, sid, np.array([2]), np.array([8], dtype=np.uint64)) == 1  # ours, a changed input
