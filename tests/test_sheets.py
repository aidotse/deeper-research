"""The naming sheet's frontier list (deeper_research/sheets.py): every frontier candidate, first, with its rate.

The audit finding E161: in one cluster no frontier candidate was among the sheet's top five by rate, so the Selection
agent ranked the candidates from pool.json by hand.
"""

import contextlib
import io
import json

from deeper_research import sheets
from tests.gates import G, T, build, clean


def test_every_frontier_candidate_listed_first() -> None:
    """A frontier candidate with the lowest rate of seven recent papers is still listed, and first."""
    f = build()
    try:
        cl = f["a"][f["fr1"]]
        mates = [p for p, c in f["a"].items() if c == cl and p != f["fr1"]][:6]
        data = json.loads((G / "pool.json").read_text())
        for n, p in enumerate([f["fr1"], *mates]):
            rec = data["papers"][p]
            rec["date"], rec["fetched"], rec["citations"] = "2026-06-01", "2026-09-29", n * 10
        (G / "pool.json").write_text(json.dumps(data))
        with contextlib.redirect_stdout(io.StringIO()):
            assert sheets.main([T]) == 0
        section = (G / "naming-sheet.md").read_text().split(f"## {cl}")[1].split("\n## ")[0]
        listed = section.split("every frontier candidate first:\n\n")[1].split("\n\n")[0].splitlines()
        assert listed[0].startswith(f"- `{f['fr1']}`")
        assert listed[0].endswith("— frontier candidate")
        assert len(listed) == 6  # the candidate, then the top five others by rate
        assert f"`{mates[0]}`" not in section.split("every frontier candidate first:")[1].split("\n\n")[1]
    finally:
        clean()
