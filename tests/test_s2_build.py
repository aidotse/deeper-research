"""The store build's file checks, `deeper_research/s2_build.py`: complete files only, and one export run per dataset."""

import json
from pathlib import Path

import pytest

pytest.importorskip("duckdb")

from deeper_research import s2_build  # noqa: E402

RUN_A = "20261120_082031_00115_j7krh"
RUN_B = "20261120_084315_00269_f2j9e"


def dataset(root: Path, names: list[str], short: str | None = None) -> Path:
    """A downloaded dataset folder holding `names`, each 3 bytes; `short` is listed in the manifest as larger."""
    folder = root / "citations"
    folder.mkdir()
    for n in names:
        (folder / n).write_bytes(b"abc")
    (folder / "files.txt").write_text("\n".join(names) + "\n")
    (folder / "manifest.json").write_text(json.dumps({n: 4 if n == short else 3 for n in names}))
    return folder


def test_one_run_is_built_from(tmp_path: Path) -> None:
    """A dataset from one export run gives all its files."""
    folder = dataset(tmp_path, [f"{RUN_A}_x.gz", f"{RUN_A}_y.gz"])
    assert [f.name for f in s2_build.complete(folder, {})] == [f"{RUN_A}_x.gz", f"{RUN_A}_y.gz"]


def test_incomplete_file_is_refused(tmp_path: Path) -> None:
    """A file shorter than its manifest size stops the build."""
    folder = dataset(tmp_path, [f"{RUN_A}_x.gz"], short=f"{RUN_A}_x.gz")
    with pytest.raises(FileNotFoundError, match="1 of 1 files not yet complete"):
        s2_build.complete(folder, {})


def test_mixed_runs_need_a_choice(tmp_path: Path) -> None:
    """Files from two export runs are refused, naming both, until one is chosen; then only its files are given."""
    folder = dataset(tmp_path, [f"{RUN_A}_x.gz", f"{RUN_B}_y.gz", f"{RUN_A}_z.gz"])
    with pytest.raises(s2_build.MixedRunsError, match=f"{RUN_A}, {RUN_B}"):
        s2_build.complete(folder, {})
    with pytest.raises(s2_build.MixedRunsError):
        s2_build.complete(folder, {"citations": "no-such-run"})
    chosen = s2_build.complete(folder, {"citations": RUN_A})
    assert [f.name for f in chosen] == [f"{RUN_A}_x.gz", f"{RUN_A}_z.gz"]
