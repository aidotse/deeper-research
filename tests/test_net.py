"""The Semantic Scholar key and pacing in `deeper_research/net.py`: the key reaches that API's host and no other."""

import email.message
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import pytest

from deeper_research import net

S2 = "https://api.semanticscholar.org/graph/v1/paper/batch?fields=title"
ARXIV = "https://export.arxiv.org/api/query?id_list=2106.15928"


class FakeResponse:
    """Enough of an HTTP response for `net.request`."""

    status = 200

    def __init__(self, url: str) -> None:
        """A response from `url`."""
        self.url = url

    def __enter__(self) -> "FakeResponse":
        """The response itself, as urllib's is."""
        return self

    def __exit__(self, *exc: object) -> None:
        """Nothing to close."""

    def geturl(self) -> str:
        """The URL answered."""
        return self.url

    def read(self) -> bytes:
        """An empty JSON list."""
        return b"[]"


@pytest.fixture(autouse=True)
def live(monkeypatch: pytest.MonkeyPatch) -> None:
    """The live API, whatever the shell running the tests names in S2_LOCAL."""
    monkeypatch.delenv(net.S2_LOCAL_ENV, raising=False)


@pytest.fixture
def sent(monkeypatch: pytest.MonkeyPatch) -> list[urllib.request.Request]:
    """The requests `net.request` sends, answered without the network; the pacing is recorded as a 0 per turn."""
    out: list[urllib.request.Request] = []

    def fake_open(req: urllib.request.Request, timeout: float) -> FakeResponse:
        out.append(req)
        return FakeResponse(req.full_url)

    monkeypatch.setattr(net.OPENER, "open", fake_open)
    monkeypatch.setattr(net, "s2_turn", lambda: out.append(0))  # type: ignore[arg-type]
    return out


def key_of(req: urllib.request.Request) -> str | None:
    """The request's key header, if any."""
    return req.get_header("X-api-key")


def test_key_only_for_semantic_scholar(monkeypatch: pytest.MonkeyPatch) -> None:
    """The key header is for the Semantic Scholar API's host alone."""
    monkeypatch.setenv(net.S2_KEY_ENV, "k")
    assert net.s2_headers(S2) == {"x-api-key": "k"}
    assert net.s2_headers(ARXIV) == {}
    assert net.s2_headers("https://api.semanticscholar.org.example.com/graph/v1") == {}


@pytest.mark.parametrize("value", [None, "", " "])
def test_key_required(monkeypatch: pytest.MonkeyPatch, value: str | None) -> None:
    """An unset or blank key raises for a Semantic Scholar URL, naming the variable; other hosts need none."""
    if value is None:
        monkeypatch.delenv(net.S2_KEY_ENV, raising=False)
    else:
        monkeypatch.setenv(net.S2_KEY_ENV, value)
    with pytest.raises(net.MissingKeyError, match=net.S2_KEY_ENV):
        net.s2_headers(S2)
    assert net.s2_headers(ARXIV) == {}


def test_request_sends_key_and_waits_its_turn(monkeypatch: pytest.MonkeyPatch, sent: list[Any]) -> None:
    """A Graph API request waits its turn and carries the key; a request to another host does neither."""
    monkeypatch.setenv(net.S2_KEY_ENV, "k")
    net.get_json(S2, {"ids": ["ARXIV:2106.15928"]})
    assert sent[0] == 0, "a Semantic Scholar request waits its turn first"
    assert key_of(sent[1]) == "k"
    sent.clear()
    net.request(ARXIV)
    assert len(sent) == 1, "another host's request does not wait"
    assert key_of(sent[0]) is None


def test_request_without_key(monkeypatch: pytest.MonkeyPatch, sent: list[Any]) -> None:
    """Without a key, a Graph API request raises before it waits its turn or is sent; another host's is unaffected."""
    monkeypatch.delenv(net.S2_KEY_ENV, raising=False)
    with pytest.raises(net.MissingKeyError):
        net.request(S2)
    assert sent == [], "nothing is paced or sent"
    net.request(ARXIV)
    assert len(sent) == 1


@pytest.mark.parametrize(("to", "kept"), [(ARXIV, False), (S2 + "&x=1", True)])
def test_redirect_keeps_key_home(to: str, kept: bool) -> None:
    """A redirect keeps the key on the Semantic Scholar API's host and drops it anywhere else."""
    # A fixed https URL, and never opened.
    req = urllib.request.Request(S2, headers={"x-api-key": "k"})  # noqa: S310
    new = net.KeepKeyHome().redirect_request(req, None, 302, "Found", {}, to)
    assert new is not None
    assert (key_of(new) == "k") is kept


def test_turns_are_spaced(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """A turn waits out what is left of S2_INTERVAL since the last one, and no longer."""
    now = [1000.0]
    slept: list[float] = []

    def sleep(s: float) -> None:
        slept.append(s)
        now[0] += s

    monkeypatch.setattr(net, "S2_CLOCK", tmp_path / "clock")
    monkeypatch.setattr("deeper_research.net.time.time", lambda: now[0])
    monkeypatch.setattr("deeper_research.net.time.sleep", sleep)
    net.s2_turn()
    assert slept == [], "the first turn does not wait"
    now[0] += 0.3
    net.s2_turn()
    assert slept == [pytest.approx(net.S2_INTERVAL - 0.3)]
    now[0] += 5
    net.s2_turn()
    assert len(slept) == 1, "a turn long after the last does not wait"


def test_backoff_budget() -> None:
    """The waits double from 10 s up to WAIT_CAP; the deadline leaves time inside the Bash tool's 10-minute timeout."""
    assert [net.backoff(a) for a in range(7)] == [10, 20, 40, 80, 160, net.WAIT_CAP, net.WAIT_CAP]
    assert net.DEADLINE < 600


def failing(monkeypatch: pytest.MonkeyPatch, error: Exception) -> tuple[list[str], list[float]]:
    """Every request fails with `error`, on a fake clock started with the script; returns URLs tried, pauses slept."""
    tried: list[str] = []
    slept: list[float] = []
    now = [0.0]

    def fake_open(req: urllib.request.Request, timeout: float) -> FakeResponse:
        tried.append(req.full_url)
        now[0] += 1  # each attempt takes a second
        raise error

    def sleep(s: float) -> None:
        slept.append(s)
        now[0] += s

    monkeypatch.setattr(net.OPENER, "open", fake_open)
    monkeypatch.setattr(net, "STARTED", 0.0)
    monkeypatch.setattr("deeper_research.net.time.monotonic", lambda: now[0])
    monkeypatch.setattr("deeper_research.net.time.sleep", sleep)
    return tried, slept


def http_error(code: int) -> urllib.error.HTTPError:
    """An HTTP error with status `code`."""
    return urllib.error.HTTPError(ARXIV, code, "refused", email.message.Message(), None)


@pytest.mark.parametrize(
    ("error", "reason"),
    [(http_error(429), "HTTP 429"), (urllib.error.URLError("down"), "URLError"), (TimeoutError(), "TimeoutError")],
)
def test_gives_up_with_one_error(monkeypatch: pytest.MonkeyPatch, error: Exception, reason: str) -> None:
    """A transient failure on every attempt raises GaveUpError, a URLError naming the host, cause and attempts."""
    tried, slept = failing(monkeypatch, error)
    with pytest.raises(net.GaveUpError) as info:
        net.request(ARXIV, attempts=3)
    assert len(tried) == 3
    assert slept == [10, 20], "no pause after the last attempt"
    assert isinstance(info.value, urllib.error.URLError), "callers that handle a network failure still catch it"
    assert info.value.__cause__ is error
    assert str(info.value) == f"export.arxiv.org still failed ({reason}) after 3 attempts over 1 min"


def test_gives_up_by_the_deadline(monkeypatch: pytest.MonkeyPatch) -> None:
    """The retries stop once a pause and the next request could end past DEADLINE, whatever attempts are left."""
    tried, slept = failing(monkeypatch, http_error(503))
    with pytest.raises(net.GaveUpError, match=r"after 6 attempts over 5 min"):
        net.request(ARXIV)
    assert slept == [10, 20, 40, 80, 160], "the next wait, WAIT_CAP, would end past DEADLINE"
    assert len(tried) == 6 < net.ATTEMPTS


def test_first_retries_always_made(monkeypatch: pytest.MonkeyPatch) -> None:
    """A script already past DEADLINE still makes its first MIN_RETRIES retries before it gives up."""
    tried, slept = failing(monkeypatch, http_error(429))
    monkeypatch.setattr(net, "STARTED", -10_000.0)
    with pytest.raises(net.GaveUpError, match=r"after 3 attempts"):
        net.request(ARXIV)
    assert slept == [10, 20]
    assert len(tried) == net.MIN_RETRIES + 1


def test_other_errors_raised_at_once(monkeypatch: pytest.MonkeyPatch) -> None:
    """A failure that is not transient, such as a 404, is raised as it came, on the first attempt."""
    tried, slept = failing(monkeypatch, http_error(404))
    with pytest.raises(urllib.error.HTTPError) as info:
        net.request(ARXIV)
    assert info.value.code == 404
    assert not isinstance(info.value, net.GaveUpError)
    assert (len(tried), slept) == (1, [])


@pytest.mark.parametrize(
    ("raised", "one_line"), [("net.GaveUpError('h still failed (HTTP 429)')", True), ("ValueError('v')", False)]
)
def test_gave_up_ends_in_one_line(raised: str, one_line: bool) -> None:
    """A script that does not catch GaveUpError ends with one line on stderr, exit 1; other errors keep a traceback."""
    # The interpreter running the tests, on a fixed snippet.
    r = subprocess.run(  # noqa: S603
        [sys.executable, "-c", f"from deeper_research import net\nraise {raised}"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode == 1
    if one_line:
        assert r.stderr.splitlines() == [
            "error: h still failed (HTTP 429). Run the same command once more, which is safe; if it fails again, "
            "the pass halts (H3)."
        ]
    else:
        assert "Traceback" in r.stderr


def test_local_snapshot_takes_semantic_scholar_requests(monkeypatch: pytest.MonkeyPatch, sent: list[Any]) -> None:
    """With a local snapshot named, a Graph API request goes there at the same path, unpaced and without a key."""
    monkeypatch.setenv(net.S2_LOCAL_ENV, "http://127.0.0.1:8282/")
    monkeypatch.delenv(net.S2_KEY_ENV, raising=False)
    net.get_json(S2, {"ids": ["ARXIV:2106.15928"]})
    assert len(sent) == 1, "no turn is waited for"
    assert sent[0].full_url == "http://127.0.0.1:8282/graph/v1/paper/batch?fields=title"
    assert key_of(sent[0]) is None
    sent.clear()
    net.request(ARXIV)
    assert sent[0].full_url == ARXIV, "other hosts are not moved"


def test_local_snapshot_must_be_a_web_address(monkeypatch: pytest.MonkeyPatch) -> None:
    """S2_LOCAL must be an http or https URL; blank means the live API."""
    monkeypatch.setenv(net.S2_LOCAL_ENV, "127.0.0.1:8282")
    with pytest.raises(ValueError, match="http or https"):
        net.s2_route(S2)
    monkeypatch.setenv(net.S2_LOCAL_ENV, " ")
    assert net.s2_route(S2) == S2


def test_arxiv_site_turn_spaces_requests_across_runs(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """A request to arxiv.org waits until 15 s have passed since the last one, as recorded by any earlier run."""
    clock = tmp_path / "arxiv.clock"
    clock.write_text("1000.0")
    slept: list[float] = []
    monkeypatch.setattr(net, "ARXIV_CLOCK", clock)
    monkeypatch.setattr("deeper_research.net.time.time", lambda: 1005.0)
    monkeypatch.setattr("deeper_research.net.time.sleep", slept.append)
    net.arxiv_site_turn()
    assert slept == [10.0]
    assert float(clock.read_text()) == 1005.0
