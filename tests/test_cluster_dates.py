"""The time holdout's dates and cutoffs in `deeper_research/cluster.py`: only a real date moves the cutoffs."""

from datetime import date
from typing import Any

import numpy as np

from deeper_research import cluster

LATEST = date(2026, 11, 15)


def recs(n_months: int, undated: int = 0) -> list[dict[str, Any]]:
    """One paper a month back from LATEST, over `n_months` months, then `undated` papers with no date or year."""
    out: list[dict[str, Any]] = [{"date": cluster.month_back(LATEST, m), "year": None} for m in range(n_months)]
    return out + [{"date": None, "year": None} for _ in range(undated)]


def cutoffs(rs: list[dict[str, Any]]) -> list[str]:
    """The holdout cutoffs of the records, as `deeper_research/cluster.py` computes them."""
    return cluster.holdout_cutoffs(rs, cluster.paper_dates(rs))


EXPECTED = [cluster.month_back(LATEST, m) for m in cluster.HOLDOUT_MONTHS]


def test_year_only_counts_from_mid_year() -> None:
    """A paper with a year but no date is dated the 1st of July of its year; one with neither is UNDATED."""
    got = cluster.paper_dates([{"date": "2025-03-04", "year": 2025}, {"date": None, "year": "2024"}, {}])
    assert got.tolist() == ["2025-03-04", "2024-07-01", cluster.UNDATED]


def test_undated_papers_do_not_move_the_cutoffs() -> None:
    """The cutoffs count back from the newest real date, however many papers are undated."""
    rs = recs(24, undated=3)
    assert cluster.newest(rs) == LATEST
    assert cutoffs(rs) == EXPECTED


def test_year_alone_does_not_move_the_cutoffs() -> None:
    """A paper with only a year, even a later one than every real date, is not counted back from."""
    rs = [*recs(24), {"date": None, "year": 2027}]
    assert cluster.newest(rs) == LATEST
    assert cutoffs(rs) == EXPECTED


def test_undated_papers_left_out_of_every_holdout() -> None:
    """No holdout keeps an undated paper: nothing shows it existed then."""
    rs = recs(24, undated=3)
    dates = cluster.paper_dates(rs)
    assert cutoffs(rs)
    for cut in cutoffs(rs):
        assert not (dates[-3:] < cut).any()


def test_no_real_date_means_no_cutoff() -> None:
    """With no real date there is nothing to count back from, and stability falls back to resampling."""
    rs = [*recs(0, undated=5), {"date": None, "year": 2020}]
    assert cluster.newest(rs) is None
    assert cutoffs(rs) == []


def test_cutoff_keeping_too_few_papers_skipped() -> None:
    """A cutoff that keeps less than MIN_HOLDOUT_SHARE of the pool is skipped; undated papers count in the pool."""
    rs = [{"date": "2026-11-01"}] * 9 + [{"date": "2020-01-01"}] * 3 + [{"date": None, "year": None}] * 8
    dates = cluster.paper_dates(rs)
    assert (dates < "2026-08-01").mean() < cluster.MIN_HOLDOUT_SHARE
    assert cutoffs(rs) == []
    assert np.all(dates[-8:] == cluster.UNDATED)
