"""HTTP with retries, for the scripts that call outside services.

A transient failure is retried: a 429 (rate limited), a 5xx, a dropped connection or a timeout, with a wait that doubles
from 10 s up to WAIT_CAP, so that a service busy for some minutes is waited out. Anything else, such as a 404, is raised
at once, for the caller to handle. Past the first MIN_RETRIES, the retries stop once the next wait and request could
end more than DEADLINE after the script started, so that a script run in one call of the Bash tool, whose longest
timeout is 10 minutes, ends in time to say why. Then GaveUpError is raised: a URLError, so a caller that handles a
network failure handles it too. Uncaught, it ends the script with one line, not a traceback (excepthook), and the pass
reruns the step once or halts (docs/process.md, "When a pass ends", H3).

When S2_LOCAL_ENV names a local snapshot of Semantic Scholar (https://github.com/aidotse/s2-snapshot), every request to
the Semantic Scholar API goes there instead, at the same path, and nothing goes to Semantic Scholar: it neither waits
its turn nor carries the key, and no key is needed. A request to the Semantic Scholar API waits its turn first: requests
from every process on the machine are spaced S2_INTERVAL apart, since the key's rate limit counts every endpoint
together. It carries the key in S2_KEY_ENV, and only such a request does: the key is never sent to another host. The key
is required: with none set, a Semantic Scholar request raises MissingKeyError before anything is sent, rather than
running at the shared anonymous limit. No other key and no user identifier is sent from here (docs/external_services.md,
"Credentials and privacy").

Requests to arxiv.org's pages wait their turn the same way, ARXIV_SITE_PAUSE apart across every process
(arxiv_site_turn), as its robots.txt asks; its export API asks only ARXIV_API_PAUSE.
"""

import fcntl
import http.client
import json
import os
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Container, Mapping
from pathlib import Path
from types import TracebackType
from typing import Any, TypedDict, Unpack

TRANSIENT = {429, 500, 502, 503, 504}
# The retries' budget: waits of 10, 20, 40, 80 and 160 s, then WAIT_CAP, over at most ATTEMPTS attempts; and, past
# the first MIN_RETRIES, no retry whose wait and request could end more than DEADLINE seconds after STARTED, when the
# script first imported this module. The first retries are always made, so that a script that has run long, and so
# runs in no 10-minute call anyway, still waits out a moment's 429.
WAIT_CAP = 300
ATTEMPTS = 11
MIN_RETRIES = 2
DEADLINE = 540
STARTED = time.monotonic()
# arXiv's spacing: its robots.txt asks crawlers of arxiv.org (the HTML, PDF and abstract pages) for 15 s between
# requests, and its export API asks for 3 s.
ARXIV_SITE_PAUSE = 15
ARXIV_API_PAUSE = 3


ARXIV_CLOCK = Path(tempfile.gettempdir()) / f"deeper-research-arxiv-{os.getuid()}.clock"


def arxiv_site_turn() -> None:
    """Wait until ARXIV_SITE_PAUSE has passed since the last request to arxiv.org from any run, then mark the time.

    The time is kept in a file, so a rerun, `bib` after `fulltext`, or the preflight wait their turn too.
    """
    with ARXIV_CLOCK.open("a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        try:
            last = float(f.read().strip() or 0)
        except ValueError:
            last = 0.0
        pause = last + ARXIV_SITE_PAUSE - time.time()
        if pause > 0:
            time.sleep(pause)
        f.seek(0)
        f.truncate()
        f.write(str(time.time()))


def time_left() -> float:
    """Seconds until DEADLINE, counted from when the script first imported this module; negative once past it."""
    return STARTED + DEADLINE - time.monotonic()


def backoff(attempt: int) -> int:
    """The pause in seconds after attempt `attempt` (from 0): 10, doubling each time, at most WAIT_CAP."""
    return min(10 << attempt, WAIT_CAP)


class GaveUpError(urllib.error.URLError):
    """A request that still failed on its last attempt; its message names the host, the attempts and the last error."""

    def __str__(self) -> str:
        """The message alone, without URLError's `<urlopen error …>` wrapping."""
        return str(self.reason)


PREVIOUS_HOOK = sys.excepthook


def excepthook(kind: type[BaseException], exc: BaseException, tb: TracebackType | None) -> None:
    """Print a GaveUpError as one line, saying what the pass does next; hand anything else to the hook it replaced."""
    if isinstance(exc, GaveUpError):
        print(
            f"error: {exc}. Run the same command once more, which is safe; if it fails again, the pass halts (H3).",
            file=sys.stderr,
        )
    else:
        PREVIOUS_HOOK(kind, exc, tb)


# Every script imports this module, so each ends on a network failure with the line above rather than a traceback.
sys.excepthook = excepthook

S2_HOST = "api.semanticscholar.org"
S2_KEY_ENV = "S2_API_KEY"
S2_LOCAL_ENV = "S2_LOCAL"
# The key's limit is 1 request per second; the margin keeps clock jitter from breaking it.
S2_INTERVAL = 1.1
# When the last Semantic Scholar request was sent, shared by every process of this user on the machine.
S2_CLOCK = Path(tempfile.gettempdir()) / f"deeper-research-s2-{os.getuid()}.clock"


def is_s2(url: str) -> bool:
    """Whether the URL is on the Semantic Scholar API's host."""
    return urllib.parse.urlsplit(url).hostname == S2_HOST


def s2_local() -> str | None:
    """The local snapshot's base URL in S2_LOCAL_ENV, without a trailing slash, or None when the live API is used."""
    base = os.environ.get(S2_LOCAL_ENV, "").strip().rstrip("/")
    if base and urllib.parse.urlsplit(base).scheme not in ("http", "https"):
        raise ValueError(f"{S2_LOCAL_ENV}={base!r}: expected an http or https URL, such as http://127.0.0.1:8282")
    return base or None


def s2_route(url: str) -> str:
    """Where a request goes: a Semantic Scholar API URL moved to the local snapshot when one is named, else `url`."""
    base = s2_local()
    if base is None or not is_s2(url):
        return url
    parts = urllib.parse.urlsplit(url)
    return base + parts.path + (f"?{parts.query}" if parts.query else "")


class MissingKeyError(RuntimeError):
    """No Semantic Scholar key is set in S2_KEY_ENV, which the scripts require."""

    def __init__(self) -> None:
        """The error, saying which variable to set and where."""
        super().__init__(
            f"no Semantic Scholar key: {S2_KEY_ENV} is not set. The scripts require it; export it in ~/.profile "
            '(docs/external_services.md, "Credentials and privacy")'
        )


def s2_key() -> str:
    """The Semantic Scholar key in S2_KEY_ENV; raises MissingKeyError if it is unset or blank."""
    key = os.environ.get(S2_KEY_ENV, "").strip()
    if not key:
        raise MissingKeyError
    return key


def s2_headers(url: str) -> dict[str, str]:
    """The key header for a Semantic Scholar API URL, empty for any other URL or with a local snapshot named.

    Raises MissingKeyError with no key, for a request that would go to Semantic Scholar.
    """
    return {"x-api-key": s2_key()} if is_s2(url) and s2_local() is None else {}


class KeepKeyHome(urllib.request.HTTPRedirectHandler):
    """Follows redirects as urllib does, but drops the key header when one leaves the Semantic Scholar API's host.

    urllib copies a request's headers onto the redirected request, wherever it points.
    """

    def redirect_request(  # noqa: PLR0913
        self,
        req: urllib.request.Request,
        fp: Any,  # noqa: ANN401
        code: int,
        msg: str,
        headers: Any,  # noqa: ANN401
        newurl: str,
    ) -> urllib.request.Request | None:
        """The redirect urllib builds, minus the key header unless `newurl` is on the Semantic Scholar API."""
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None and not is_s2(newurl):
            for name in [h for h in new.headers if h.lower() == "x-api-key"]:
                del new.headers[name]
        return new


OPENER = urllib.request.build_opener(KeepKeyHome)


def s2_turn() -> None:
    """Wait until S2_INTERVAL has passed since the last Semantic Scholar request from any process, then stamp the clock.

    The lock is held while waiting, so concurrent scripts take turns rather than sending together.
    """
    with S2_CLOCK.open("a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        try:
            last = float(f.read() or 0)
        except ValueError:
            last = 0.0
        pause = last + S2_INTERVAL - time.time()
        if pause > 0:
            time.sleep(pause)
        f.seek(0)
        f.truncate()
        f.write(repr(time.time()))


class RequestOptions(TypedDict, total=False):
    """The keyword arguments `get_json` passes on to `request`."""

    headers: Mapping[str, str] | None
    attempts: int
    wait: Callable[[int], float]
    transient: Container[int]
    timeout: float


def request(
    url: str,
    body: dict[str, Any] | None = None,
    headers: Mapping[str, str] | None = None,
    attempts: int = ATTEMPTS,
    wait: Callable[[int], float] = backoff,
    transient: Container[int] = TRANSIENT,
    timeout: float = 120,
) -> tuple[int, str, bytes]:
    """Return (status, final URL, body bytes).

    `body`, if given, is sent as JSON. `wait(a)` is the pause after attempt a. A transient failure on the last attempt,
    or past the first retries one whose pause and next request could end past the deadline, raises GaveUpError, from
    the last error.
    """
    data = json.dumps(body).encode() if body is not None else None
    hdrs = dict(headers or {}, **s2_headers(url))
    if data is not None:
        hdrs.setdefault("Content-Type", "application/json")
    target = s2_route(url)
    # Callers pass the fixed https URLs of the services they call, or the user's local snapshot stands in for one.
    req = urllib.request.Request(target, data=data, headers=hdrs)  # noqa: S310
    began = time.monotonic()
    for attempt in range(attempts):
        if is_s2(target):  # a request moved to the local snapshot has no turn to wait for
            s2_turn()
        try:
            # The request carries a caller's fixed https URL (see above).
            with OPENER.open(req, timeout=timeout) as r:
                return r.status, r.geturl(), r.read()
        except urllib.error.HTTPError as e:
            if e.code not in transient:
                raise
            reason = f"HTTP {e.code}"
            last: Exception = e
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException) as e:
            reason = type(e).__name__
            last = e
        pause = wait(attempt)
        late = attempt >= MIN_RETRIES and time.monotonic() + pause + timeout > STARTED + DEADLINE
        if attempt == attempts - 1 or late:
            host = urllib.parse.urlsplit(target).hostname
            minutes = round((time.monotonic() - began) / 60)
            raise GaveUpError(
                f"{host} still failed ({reason}) after {attempt + 1} attempts over {minutes} min"
            ) from last
        print(f"  {reason}; retry {attempt + 1} in {pause}s")
        time.sleep(pause)
    # Every attempt returns or raises, so only an empty loop gets here.
    raise ValueError(f"attempts must be at least 1, not {attempts}")


# Parsed JSON is as loose as the service's answer: a list from the batch endpoints, an object from the others.
def get_json(url: str, body: dict[str, Any] | None = None, **kw: Unpack[RequestOptions]) -> Any:  # noqa: ANN401
    """`request` the URL and return its body parsed as JSON."""
    return json.loads(request(url, body, **kw)[2])
