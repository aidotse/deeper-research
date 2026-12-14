"""`deeper_research/bib.py`: where an arXiv entry's metadata comes from, and the fallback when the arXiv API fails."""

import urllib.error
from typing import Any

import pytest

from deeper_research import bib, net

PAGE = """<html><head>
<meta name="citation_title" content="Empirical evidence of Large Language Model&#39;s influence" />
<meta name="citation_author" content="Yakura, Hiromu" />
<meta name="citation_author" content="de la Serna, Ignacio" />
<meta name="citation_author" content="Eisenmann, Thomas F." />
<meta name="citation_date" content="2024/09/03" />
<meta name="citation_online_date" content="2026/07/16" />
<meta name="citation_arxiv_id" content="{aid}" />
</head><body>
<td class="tablecell subjects"><span class="primary-subject">Computers and Society (cs.CY)</span>;
Machine Learning (cs.LG)</td>
<td class="tablecell label">Report&nbsp;number:</td>
<td class="tablecell jref">YITP-99-1</td>
<td class="tablecell label">Journal&nbsp;reference:</td>
<td class="tablecell jref">Published in ICLR DATA-FM   Workshop, 2025</td>
</body></html>"""


def refused(ids: list[str]) -> dict[str, dict[str, Any]]:
    """The arXiv API refusing this host, as it did on 2026-12-02."""
    raise urllib.error.HTTPError("https://export.arxiv.org/api/query", 403, "Forbidden", {}, None)  # type: ignore[arg-type]


@pytest.fixture
def pages(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """The abstract pages asked for, answered with PAGE; a 404 for IDs ending in 9, a give-up for 8; no pauses."""
    asked: list[str] = []

    def fake_request(url: str, **kw: Any) -> tuple[int, str, bytes]:  # noqa: ANN401
        asked.append(url)
        if url.endswith("9"):
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)  # type: ignore[arg-type]
        if url.endswith("8"):
            raise net.GaveUpError("arxiv.org still failed (TimeoutError) after 3 attempts over 4 min")
        return 200, url, PAGE.replace("{aid}", url.rsplit("/", 1)[1]).encode()

    monkeypatch.setattr(bib, "request", fake_request)
    monkeypatch.setattr("deeper_research.bib.time.sleep", lambda s: None)
    monkeypatch.setattr(bib, "arxiv_site_turn", lambda: None)
    return asked


def test_parse_abs() -> None:
    """The page's metadata: authors as "First Last", v1's date, category, and journal-ref, not the report number."""
    meta = bib.parse_abs(PAGE.replace("{aid}", "2409.01754"), "2409.01754")
    assert meta == {
        "title": "Empirical evidence of Large Language Model's influence",
        "authors": ["Hiromu Yakura", "Ignacio de la Serna", "Thomas F. Eisenmann"],
        "published": "2024-09-03",
        "category": "cs.CY",
        "journal_ref": "Published in ICLR DATA-FM Workshop, 2025",
    }


def test_parse_abs_without_metadata() -> None:
    """A page with no citation tags, such as an error page, gives nothing rather than a half entry."""
    assert bib.parse_abs("<html><title>Article not found</title></html>", "2409.01754") is None


def test_parse_abs_of_another_paper() -> None:
    """A page whose arXiv ID is not the one asked for, as after a redirect, gives nothing."""
    assert bib.parse_abs(PAGE.replace("{aid}", "2409.01755"), "2409.01754") is None


def test_api_answers(monkeypatch: pytest.MonkeyPatch, pages: list[str]) -> None:
    """When the arXiv API answers for every paper, no page is fetched."""
    monkeypatch.setattr(bib, "fetch", lambda ids: {i: {"title": "t"} for i in ids})
    out, failed, read, problems = bib.fetch_arxiv(["2608.10715"])
    assert (out, failed, read, problems) == ({"2608.10715": {"title": "t"}}, None, 0, [])
    assert pages == []


@pytest.mark.parametrize(
    ("error", "reason"),
    [
        (refused, "HTTP 403"),
        (
            lambda ids: (_ for _ in ()).throw(net.GaveUpError("export.arxiv.org still failed (HTTP 503)")),
            "still failed",
        ),
    ],
)
def test_api_fails(monkeypatch: pytest.MonkeyPatch, pages: list[str], error: Any, reason: str) -> None:  # noqa: ANN401
    """A refusal or a give-up falls back to the abstract pages, and says why; a missing page leaves its paper out."""
    monkeypatch.setattr(bib, "fetch", error)
    out, failed, read, problems = bib.fetch_arxiv(["2608.10715", "2608.10719"])
    assert failed is not None and reason in failed
    assert pages == ["https://arxiv.org/abs/2608.10715", "https://arxiv.org/abs/2608.10719"]
    assert list(out) == ["2608.10715"]
    assert read == 1
    assert problems == ["2608.10719: HTTP 404"]


def test_site_failing_stops_the_pages(monkeypatch: pytest.MonkeyPatch, pages: list[str]) -> None:
    """A page that still fails after its retries means the site is failing: the pages after it are not tried."""
    monkeypatch.setattr(bib, "fetch", refused)
    out, _, read, problems = bib.fetch_arxiv(["2608.10710", "2608.10718", "2608.10712", "2608.10714"])
    assert len(pages) == 2
    assert list(out) == ["2608.10710"] and read == 1
    assert problems == [
        "2608.10718: arxiv.org still failed (TimeoutError) after 3 attempts over 4 min; 2 more pages not tried"
    ]


def test_no_more_api_requests_after_a_failure(monkeypatch: pytest.MonkeyPatch, pages: list[str]) -> None:
    """Once the API has failed, the later batches are not sent to it; only the unanswered papers' pages are read."""
    calls: list[list[str]] = []

    def first_ok(ids: list[str]) -> dict[str, dict[str, Any]]:
        calls.append(ids)
        if len(calls) > 1:
            return refused(ids)
        return {i: {"title": "t"} for i in ids}

    monkeypatch.setattr(bib, "fetch", first_ok)
    ids = [f"2608.{i:05d}" for i in range(0, 600, 5)]  # ending in 0 or 5, so every page answers
    out, failed, read, _ = bib.fetch_arxiv(ids)
    assert failed == "HTTP 403"
    assert len(calls) == 2
    assert read == 70 and len(pages) == 70
    assert set(out) == set(ids)


def test_api_leaves_a_paper_out(monkeypatch: pytest.MonkeyPatch, pages: list[str]) -> None:
    """A paper missing from an answered feed is read from its page too, with no failure to report."""
    monkeypatch.setattr(bib, "fetch", lambda ids: {"2608.10712": {"title": "t"}})
    out, failed, read, _ = bib.fetch_arxiv(["2608.10712", "2608.10714"])
    assert failed is None
    assert read == 1 and set(out) == {"2608.10712", "2608.10714"}


def test_entry_from_a_page() -> None:
    """An entry built from a page has the same fields as one from the API."""
    meta = bib.parse_abs(PAGE.replace("{aid}", "2409.01754"), "2409.01754")
    assert meta is not None
    text = bib.entry("2409.01754", meta, "yakura2024empirical")
    assert text.splitlines() == [
        "@misc{yakura2024empirical,",
        "  title         = {Empirical evidence of Large Language Model's influence},",
        "  author        = {Hiromu Yakura and Ignacio de la Serna and Thomas F. Eisenmann},",
        "  year          = {2024},",
        "  month         = {09},",
        "  eprint        = {2409.01754},",
        "  archivePrefix = {arXiv},",
        "  primaryClass  = {cs.CY},",
        "  url           = {https://arxiv.org/abs/2409.01754},",
        "  note          = {Published in ICLR DATA-FM Workshop, 2025}",
        "}",
    ]


def test_pages_stop_before_the_deadline(monkeypatch: pytest.MonkeyPatch, pages: list[str]) -> None:
    """Once the time a step has is nearly spent, no more pages are tried, and the problem says to run bib again."""
    left = iter([10_000.0, 10.0])
    monkeypatch.setattr(bib, "time_left", lambda: next(left))
    out, problems = bib.fetch_abs(["2608.10710", "2608.10712", "2608.10714"])
    assert len(pages) == 2 and list(out) == ["2608.10710", "2608.10712"]
    assert problems == ["time budget reached; 1 more pages not tried: run bib again to continue"]


def test_pages_take_arxivs_turn(monkeypatch: pytest.MonkeyPatch, pages: list[str]) -> None:
    """Every abstract page waits arxiv.org's turn, the first included, since a run before may just have sent one."""
    turns: list[int] = []
    monkeypatch.setattr(bib, "arxiv_site_turn", lambda: turns.append(1))
    bib.fetch_abs(["2608.10710", "2608.10712"])
    assert len(turns) == 2
