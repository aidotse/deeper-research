"""`deeper_research/fulltext.py`'s fetch loop: stopping before the time a step has runs out, and what a rerun skips."""

import datetime
from pathlib import Path

import pytest

from deeper_research import fulltext

Seen = dict[str, list[str]]


@pytest.fixture
def fetch(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Seen:
    """A fetch with no network or waiting: arXiv papers ending in 9 have no full text, the rest have HTML."""
    seen: Seen = {"html": [], "pdf": []}

    def html(aid: str) -> tuple[str, str, str, str] | None:
        seen["html"].append(aid)
        return None if aid.endswith("9") else (f"https://arxiv.org/html/{aid}", "html", "## 1 Intro\ntext", "")

    def pdf(aid: str) -> None:
        seen["pdf"].append(aid)

    monkeypatch.setattr(fulltext, "from_html", html)
    monkeypatch.setattr(fulltext, "from_pdf", pdf)
    monkeypatch.setattr("deeper_research.fulltext.time.sleep", lambda s: None)
    monkeypatch.setattr(fulltext, "ROOT", tmp_path)
    monkeypatch.setattr(fulltext, "file_of", lambda topic, aid: tmp_path / f"{aid}.txt")
    monkeypatch.setattr(fulltext, "time_left", lambda: 10_000.0)
    return seen


def test_a_fetch_near_the_deadline_stops_and_asks_for_a_rerun(
    monkeypatch: pytest.MonkeyPatch, fetch: Seen, capsys: pytest.CaptureFixture[str]
) -> None:
    """With too little time left for another paper, the fetch stops, lists the papers left, and exits RERUN."""
    left = iter([10_000.0, 10.0])
    monkeypatch.setattr(fulltext, "time_left", lambda: next(left))
    assert fulltext.main(["t", "2401.00001", "2401.00002", "2401.00003"]) == fulltext.RERUN
    assert fetch["html"] == ["2401.00001", "2401.00002"]
    out = capsys.readouterr().out
    assert "rerun:" in out and "['2401.00003']" in out


def test_the_first_paper_of_a_run_is_always_tried(monkeypatch: pytest.MonkeyPatch, fetch: Seen) -> None:
    """Each run fetches at least one paper, however little time is left, so that reruns make progress."""
    monkeypatch.setattr(fulltext, "time_left", lambda: 0.0)
    assert fulltext.main(["t", "2401.00001", "2401.00002"]) == fulltext.RERUN
    assert fetch["html"] == ["2401.00001"]


def test_a_rerun_skips_the_papers_already_fetched(fetch: Seen, tmp_path: Path) -> None:
    """Fetched files are kept, so running the command again fetches only the rest."""
    (tmp_path / "2401.00001.txt").write_text("source: x (html)\nfetched: 2000-01-01\n")
    assert fulltext.main(["t", "2401.00001", "2401.00002"]) == 0
    assert fetch["html"] == ["2401.00002"]


def test_a_refresh_rerun_skips_what_it_fetched_today(fetch: Seen, tmp_path: Path) -> None:
    """Under --refresh, a file fetched on an earlier day is fetched again, but one fetched today is not."""
    today = datetime.date.today().isoformat()
    (tmp_path / "2401.00001.txt").write_text("source: x (html)\nfetched: 2000-01-01\n")
    (tmp_path / "2401.00002.txt").write_text(f"source: x (html)\nfetched: {today}\n")
    assert fulltext.main(["t", "2401.00001", "2401.00002", "--refresh"]) == 0
    assert fetch["html"] == ["2401.00001"]


def test_a_paper_found_unfetchable_is_not_tried_again_today(fetch: Seen, tmp_path: Path) -> None:
    """A paper with no HTML or PDF is marked, so a rerun the same day lists it as missing without fetching it."""
    assert fulltext.main(["t", "2401.00009", "2401.00002"]) == 0
    assert fetch["html"] == ["2401.00009", "2401.00002"] and fetch["pdf"] == ["2401.00009"]
    (tmp_path / "2401.00002.txt").unlink()
    assert fulltext.main(["t", "2401.00009", "2401.00002", "--refresh"]) == 0
    assert fetch["html"] == ["2401.00009", "2401.00002", "2401.00002"]
