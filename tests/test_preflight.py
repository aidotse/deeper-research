"""The Graph API check in `deeper_research/preflight.py`: the Semantic Scholar key is required."""

import pytest

from deeper_research import asta_config, net, preflight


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
def test_with_key(  # noqa: PLR0913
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
