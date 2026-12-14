"""The Graph API check in `deeper_research/preflight.py`: the Semantic Scholar key is required."""

import email.message
import urllib.error
import urllib.request
from typing import Any

import pytest

from deeper_research import asta_config, net, preflight


@pytest.fixture(autouse=True)
def live(monkeypatch: pytest.MonkeyPatch) -> None:
    """The live API, whatever the shell running the tests names in S2_LOCAL."""
    monkeypatch.delenv(net.S2_LOCAL_ENV, raising=False)


@pytest.fixture
def asked(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """The URLs `preflight.status` is asked for, each answered 200 without the network; the Asta key counts as set."""
    out: list[str] = []

    def fake_status(url: str, data: bytes | None = None, tries: int = 2) -> int:
        out.append(url)
        return 200

    monkeypatch.setattr(preflight, "status", fake_status)
    monkeypatch.setattr(asta_config, "main", lambda argv: 0)
    return out


def test_no_key_fails_without_asking(
    monkeypatch: pytest.MonkeyPatch, asked: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    """With no key, the Graph API check fails, names the variable, and sends no Graph API request."""
    monkeypatch.delenv(net.S2_KEY_ENV, raising=False)
    assert preflight.main() == 1
    out = capsys.readouterr().out
    assert f"FAIL  Graph API: failed (no key: {net.S2_KEY_ENV} is not set" in out
    assert "STOP: H1" in out
    assert not any(net.is_s2(u) for u in asked)


@pytest.mark.parametrize(("code", "passed", "text"), [(200, True, "ok (key)"), (403, False, "was refused")])
def test_with_key(
    monkeypatch: pytest.MonkeyPatch,
    asked: list[str],
    capsys: pytest.CaptureFixture[str],
    code: int,
    passed: bool,
    text: str,
) -> None:
    """With a key, the check asks the Graph API: 200 passes, and a refused key fails."""
    monkeypatch.setenv(net.S2_KEY_ENV, "k")
    monkeypatch.setattr(preflight, "status", lambda url, data=None, tries=2: code if net.is_s2(url) else 200)
    assert preflight.main() == (0 if passed else 1)
    out = capsys.readouterr().out
    assert f"{'ok  ' if passed else 'FAIL'}  Graph API:" in out
    assert text in out


class Answer:
    """Enough of the local snapshot's answer: its release header."""

    def __init__(self) -> None:
        """An answer from release 2026-11-17."""
        self.headers = email.message.Message()
        self.headers["X-S2-Release"] = "2026-11-17"

    def __enter__(self) -> "Answer":
        """The answer itself."""
        return self

    def __exit__(self, *exc: object) -> None:
        """Nothing to close."""


def test_local_snapshot_named(
    monkeypatch: pytest.MonkeyPatch, asked: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    """With S2_LOCAL set, the check asks the snapshot, needs no key, and names the release for the log."""
    monkeypatch.setenv(net.S2_LOCAL_ENV, "http://127.0.0.1:8282")
    monkeypatch.delenv(net.S2_KEY_ENV, raising=False)
    seen: list[str] = []

    def fake_open(req: urllib.request.Request, timeout: float) -> Any:  # noqa: ANN401
        seen.append(req.full_url)
        return Answer()

    monkeypatch.setattr(urllib.request, "urlopen", fake_open)
    assert preflight.main() == 0
    assert seen == ["http://127.0.0.1:8282/graph/v1/paper/batch?fields=title"]
    assert "Graph API ok (local snapshot, release 2026-11-17)" in capsys.readouterr().out
    assert not any(net.is_s2(u) for u in asked)


def test_local_snapshot_down(
    monkeypatch: pytest.MonkeyPatch, asked: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    """A named snapshot that does not answer fails the check, and the pass halts."""
    monkeypatch.setenv(net.S2_LOCAL_ENV, "http://127.0.0.1:8282")

    def refuse(req: urllib.request.Request, timeout: float) -> Any:  # noqa: ANN401
        raise urllib.error.URLError(ConnectionRefusedError())

    monkeypatch.setattr(urllib.request, "urlopen", refuse)
    assert preflight.main() == 1
    out = capsys.readouterr().out
    assert "failed (local snapshot at http://127.0.0.1:8282: URLError; is it running?)" in out
    assert "STOP: H1" in out


@pytest.mark.parametrize(
    ("api", "html", "passed", "text"),
    [
        (200, 200, True, "ok    arXiv: ok\n"),
        (403, 200, True, "ok    arXiv: ok (API 403: bib.py will read abstract pages instead)"),
        (200, 503, False, "FAIL  arXiv: failed (HTML 503, API 200)"),
        ("unreachable (TimeoutError)", 200, True, "arXiv: ok (API unreachable (TimeoutError): bib.py"),
    ],
)
def test_arxiv(
    monkeypatch: pytest.MonkeyPatch,
    asked: list[str],
    capsys: pytest.CaptureFixture[str],
    api: int | str,
    html: int,
    passed: bool,
    text: str,
) -> None:
    """ArXiv passes on its HTML pages; an API failure is only a note, since bib.py falls back to abstract pages."""
    monkeypatch.setenv(net.S2_KEY_ENV, "k")

    def fake(url: str, data: bytes | None = None, tries: int = 2) -> int | str:
        return api if "export.arxiv.org" in url else html if "arxiv.org/html" in url else 200

    monkeypatch.setattr(preflight, "status", fake)
    assert preflight.main() == (0 if passed else 1)
    assert text in capsys.readouterr().out
