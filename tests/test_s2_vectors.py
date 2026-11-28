"""The vector master's conversion, `deeper_research/s2_vectors.py`: vectors kept as float16, empty records left out."""

import gzip
import json
from pathlib import Path

import numpy as np
import pytest

from deeper_research import s2_vectors as sv


def line(cid: int, vec: list[float] | None, model: str = "specter_v2") -> str:
    """One record of the dump, its vector a JSON list in a string as Semantic Scholar writes it."""
    return json.dumps({"corpusid": cid, "model": model, "vector": json.dumps(vec) if vec else None}) + "\n"


def test_convert_keeps_vectors_and_skips_empty(tmp_path: Path) -> None:
    """Each file becomes ids and float16 vectors under its position; records without a vector are counted, not kept."""
    folder = tmp_path / "2026-11-17" / sv.DATASET
    folder.mkdir(parents=True)
    a, b = [0.5] * sv.DIM, [-1.25] * sv.DIM
    with gzip.open(folder / "x.gz", "wt") as f:
        f.write(line(7, a) + line(8, None) + line(9, b))
    (folder / "files.txt").write_text("x.gz\n")
    assert sv.convert(tmp_path / "2026-11-17", tmp_path / "out", workers=1)
    out = tmp_path / "out" / "s2" / "2026-11-17"
    assert np.load(out / "0000.ids.npy").tolist() == [7, 9]
    vectors = np.load(out / "0000.npy")
    assert vectors.dtype == np.float16
    assert np.array_equal(vectors, np.array([a, b], dtype=np.float16))
    assert json.loads((out / "meta.json").read_text())["this_run"] == {"vectors": 2, "empty": 1}


def test_wrong_model_or_length_is_refused() -> None:
    """A vector of another model, or of the wrong length, stops the conversion of its file."""
    with pytest.raises(ValueError, match="model"):
        sv.parse([line(1, [0.0] * sv.DIM, model="specter_v1")])
    with pytest.raises(ValueError, match="values"):
        sv.parse([line(1, [0.0] * 5)])
