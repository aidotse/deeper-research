"""Choosing the clustering level: tau within one standard error, the `stablest` principle, and the level in use.

docs/process.md, "Choosing the level"; the audit findings E157 (a near miss of tau halted the pass) and E158 (a level
decision kept after the curve beneath it moved).
"""

import json
from pathlib import Path
from typing import Any

import pytest

from deeper_research import cluster


def lv(clusters: int, stability: float, se: float = 0.0) -> dict[str, Any]:
    """One level of a stability curve."""
    return {"clusters": clusters, "stability": stability, "stability_se": se}


def test_level_within_one_standard_error_reaches_tau() -> None:
    """E157's curve: 3 clusters at 0.7489, standard error 0.027, reach tau 0.75."""
    # E157's curve: 3 clusters at 0.7489 with a standard error of 0.027, against tau 0.75.
    curve = [lv(3, 0.7489, 0.027), lv(4, 0.69, 0.02), lv(5, 0.70, 0.03)]
    j, why = cluster.choose_level(curve, 0.75)
    assert j == 0
    assert "within one standard error" in why
    assert "0.749 ± 0.027" in why


def test_level_more_than_one_standard_error_below_does_not_reach() -> None:
    """A level further below tau than its standard error does not reach it."""
    curve = [lv(3, 0.70, 0.02), lv(4, 0.66, 0.03)]
    j, why = cluster.choose_level(curve, 0.75)
    assert j == 0
    assert why.startswith("no level reaches")


def test_finest_reaching_level_chosen_past_a_dip() -> None:
    """The finest level that reaches tau is chosen, past a coarser level that dips below it."""
    curve = [lv(3, 0.90, 0.01), lv(4, 0.60, 0.02), lv(5, 0.74, 0.02), lv(6, 0.50, 0.05)]
    assert cluster.choose_level(curve, 0.75)[0] == 2


def test_missing_standard_error_counts_as_zero() -> None:
    """A level without a standard error reaches tau only at or above it."""
    assert cluster.reaches({"clusters": 3, "stability": 0.75}, 0.75)
    assert not cluster.reaches({"clusters": 3, "stability": 0.7499, "stability_se": None}, 0.75)


def test_curve_marks_each_level_that_reaches_tau() -> None:
    """The printed curve has three decimals and the error, so 0.7489 never reads 0.75 (E82, E157)."""
    # Printed to three decimals with its error, 0.7489 no longer reads 0.75 beside a verdict that it fails (E82, E157).
    text = cluster.curve_text([lv(3, 0.7489, 0.027), lv(4, 0.66, 0.03)], 0.75)
    assert text == "3:0.749±0.027* 4:0.660±0.030"


def test_diagnosis_uses_the_same_rule() -> None:
    """`no stable level` is not diagnosed for a curve whose level reaches tau within its error."""
    curve = [lv(3, 0.7489, 0.027), lv(4, 0.69, 0.02)]
    null = [{"clusters": 3.0, "stability": 0.2}, {"clusters": 4.0, "stability": 0.2}]
    diagnostics, _, _ = cluster.diagnose(curve, null, curve[0], [], {}, 0.75, [{"refs": []}], {})
    assert "no stable level" not in {d["case"] for d in diagnostics}


def test_stablest_takes_the_most_stable_level_and_the_finer_on_a_tie() -> None:
    """E158's curve after the expansion: `stablest` takes 4 clusters at 0.70 over 3 at 0.66."""
    # E158: after the expansion, 3 clusters fell to 0.66 and 4 rose to 0.70; the user's principle chose 4.
    assert cluster.stablest([lv(3, 0.66), lv(4, 0.70), lv(5, 0.62)]) == 1
    assert cluster.stablest([lv(3, 0.70), lv(4, 0.70), lv(5, 0.62)]) == 1


def test_level_stablest_is_a_principle_applied_to_this_curve() -> None:
    """--level stablest picks from this run's curve, and is logged as a user override."""
    curve = [lv(3, 0.66, 0.03), lv(4, 0.70, 0.03), lv(5, 0.62, 0.03)]
    li, rule, why = cluster.steer(["t", "--level", "stablest"], "t", [3, 4, 5], 0, "tau", "r", curve, 0.75)
    assert li == 1
    assert rule == "tau, moved by user override (stablest)"
    assert "below tau" in why


def test_unknown_level_principle_is_a_usage_error() -> None:
    """A --level that is no principle and no level exits with status 2."""
    with pytest.raises(SystemExit) as e:
        cluster.steer(["t", "--level", "steadiest"], "t", [3, 4], 0, "tau", "r", [lv(3, 0.8), lv(4, 0.7)], 0.75)
    assert e.value.code == 2


def in_use(level: int, rule: str) -> dict[str, Any]:
    """A `previous` record of clusters.json: the level in use, its rule and its curve."""
    return {"level": level, "rule": rule, "curve": [lv(3, 0.7489, 0.027), lv(4, 0.69, 0.02)]}


NOW = [lv(3, 0.66, 0.03), lv(4, 0.70, 0.03)]


def test_same_principle_choosing_another_level_halts_with_both_curves() -> None:
    """The same --level principle choosing another level than the one in use halts (H5)."""
    out = "\n".join(
        cluster.level_lines(
            in_use(3, "tau, moved by user override (stablest)"),
            4,
            "tau, moved by user override (stablest)",
            NOW,
            0.75,
            "stablest",
        )
    )
    assert "HALT: H5" in out
    assert "curve in use:  3:0.749±0.027* 4:0.690±0.020" in out
    assert "curve now:     3:0.660±0.030 4:0.700±0.030" in out


def test_new_level_decision_halts_nothing() -> None:
    """A new --level, the user's fresh decision, halts nothing."""
    # The user has just chosen 4 with the slider, after a level chosen by the stablest principle.
    out = "\n".join(
        cluster.level_lines(
            in_use(3, "tau, moved by user override (stablest)"), 4, "tau, moved by user override (4)", NOW, 0.75, "4"
        )
    )
    assert "HALT" not in out


def test_tau_rule_level_change_is_reported_not_halted() -> None:
    """A level the tau rule moves is reported, and remap carries the names."""
    out = "\n".join(cluster.level_lines(in_use(3, "tau"), 4, "tau", NOW, 0.75, None))
    assert "HALT" not in out
    assert "the level changed with the curve, from 3 to 4 clusters" in out


def test_principle_moved_only_for_the_same_principle() -> None:
    """Only the --level principle that chose the level in use, re-applied to another level, is a moved decision."""
    used = in_use(3, "tau, moved by user override (stablest)")
    assert cluster.principle_moved(used, 4, "stablest")
    assert not cluster.principle_moved(used, 3, "stablest")
    assert not cluster.principle_moved(used, 4, "4")
    assert not cluster.principle_moved(in_use(3, "tau"), 4, None)


def test_rerun_without_the_users_level_is_refused(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """A rerun without --level, when the level in use was the user's decision, exits 2 before computing anything."""
    (tmp_path / "clusters.json").write_text(json.dumps({"rule": "tau, moved by user override (stablest)"}))
    monkeypatch.setattr(cluster, "topic_dir", lambda t: tmp_path)
    monkeypatch.setattr(cluster, "named_computed", lambda t: {"c1"})
    assert cluster.decision_in_use("t") == "tau, moved by user override (stablest)"
    with pytest.raises(SystemExit) as e:
        cluster.main(["t"])
    assert e.value.code == 2


def test_unchanged_level_prints_no_curves() -> None:
    """An unchanged level prints one line, without the curves."""
    out = cluster.level_lines(in_use(3, "tau"), 3, "tau", NOW, 0.75, None)
    assert len(out) == 1
    assert "curve" not in out[0]


def test_old_record_without_a_level_prints_nothing() -> None:
    """A clusters.json written before the level was recorded prints no comparison."""
    assert cluster.level_lines({}, 3, "tau", NOW, 0.75, None) == []
