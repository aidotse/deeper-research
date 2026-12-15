"""Run the preflight checks a pass needs before it starts, other than the ones only an agent can run.

The preflight checks that need no agent: the Semantic Scholar Graph API, the arXiv API and HTML, `uv`, and the
Asta key (docs/external_services.md, "Preflight").

Usage: uv run python -m deeper_research.preflight

Prints one line per check and the matching part of the retrieval log's `Preflight` line, and exits 1 if any check
fails, which halts the pass (H1). An unreachable service is tried twice, 90 s each, before it counts as failed. A
Graph API 429 counts as reachable: it means busy, and the scripts retry. arXiv passes on its HTML pages, which the full
texts need; an arXiv API failure is a note, since only the bibliography uses it, and it falls back to those
pages. The Semantic Scholar key (S2_API_KEY) is required: with none set, the Graph API check fails without sending
anything, and a key that Semantic Scholar refuses (401 or 403) fails it too. The Asta tools and WebSearch are checked by
the `survey-pass` agent, since only an agent can call them.

Each request is one small GET or POST for a public paper. The Graph API request carries the Semantic Scholar key, and
waits its turn as the scripts' requests do (deeper_research/net.py); no other key and no user identifier is sent.
"""

import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from typing import cast

from deeper_research import asta_config, net

PAPER = "2106.15928"
HEADERS = {"User-Agent": "deeper-research preflight"}
S2_URL = "https://api.semanticscholar.org/graph/v1/paper/batch?fields=title"


def status(url: str, data: bytes | None = None, tries: int = 2) -> int | str:
    """The HTTP status, or why the service could not be reached.

    A slow service gets a second try: the arXiv API
    has been seen to take over 60 s to answer and still answer 200.
    """
    # Callers pass the fixed https URLs of the services checked.
    req = urllib.request.Request(  # noqa: S310
        url,
        data=data,
        headers=dict(HEADERS, **({"Content-Type": "application/json"} if data else {}), **net.s2_headers(url)),
    )
    for attempt in range(tries):
        if net.is_s2(url):
            net.s2_turn()
        try:
            with net.OPENER.open(req, timeout=90) as r:
                return cast("int", r.status)
        except urllib.error.HTTPError as e:
            return e.code
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if attempt == tries - 1:
                return f"unreachable ({type(e).__name__}, {tries} tries)"
    # The last try returns, so only an empty loop gets here.
    raise ValueError(f"tries must be at least 1, not {tries}")


def graph_check() -> tuple[str, bool, str]:
    """The Graph API's check: the live API with the key, or the local snapshot and its release when one is named."""
    body = f'{{"ids":["ARXIV:{PAPER}"]}}'.encode()
    if (base := net.s2_local()) is not None:
        # The user's own snapshot, named in S2_LOCAL, answers in the live API's place.
        req = urllib.request.Request(net.s2_route(S2_URL), data=body, headers={"Content-Type": "application/json"})  # noqa: S310
        try:
            with urllib.request.urlopen(req, timeout=60) as r:  # noqa: S310
                return ("Graph API", True, f"ok (local snapshot, release {r.headers.get('X-S2-Release', 'unknown')})")
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            return ("Graph API", False, f"failed (local snapshot at {base}: {type(e).__name__}; is it running?)")
    try:
        net.s2_key()
    except net.MissingKeyError:
        return ("Graph API", False, f"failed (no key: {net.S2_KEY_ENV} is not set; export it in ~/.profile)")
    s2 = status(S2_URL, body)
    if s2 == 200:
        return ("Graph API", True, "ok (key)")
    if s2 == 429:
        return ("Graph API", True, "ok (key; 429, busy)")
    if s2 in (401, 403):
        return ("Graph API", False, f"failed ({s2}: the {net.S2_KEY_ENV} key was refused)")
    return ("Graph API", False, f"failed (key; {s2})")


def main() -> int:
    """Run the checks, print one line each and the log's summary, and return 1 if any failed, else 0."""
    checks = [graph_check()]
    api = status(f"https://export.arxiv.org/api/query?id_list={PAPER}")
    net.arxiv_site_turn()  # arxiv.org's robots.txt: 15 s between requests, shared with the fetch scripts
    html = status(f"https://arxiv.org/html/{PAPER}")
    # 404: no HTML for this paper, but the site answers. The full texts need the site; only the bibliography uses the
    # API, and it falls back to the site's abstract pages where the API fails (deeper_research/bib.py): a note.
    ok = html in (200, 404)
    note = "" if api == 200 else f" (API {api}: bib.py will read abstract pages instead)"
    checks.append(("arXiv", ok, f"ok{note}" if ok else f"failed (HTML {html}, API {api})"))
    uv = shutil.which("uv")
    # A fixed argument list: the `uv` found on PATH, asked for its version.
    version = (
        subprocess.run([uv, "--version"], capture_output=True, text=True, check=False).stdout.strip()  # noqa: S603
        if uv
        else ""
    )
    checks.append(("uv", bool(version), "ok" if version else "failed (not installed)"))
    key = asta_config.main(["--quiet"]) == 0
    checks.append(("Asta key", key, "set" if key else "not set"))

    for name, passed, text in checks:
        print(f"{'ok  ' if passed else 'FAIL'}  {name}: {text}")
    print("\nfor the log's Preflight line, after the agent's Asta and WebSearch checks:")
    print(" | ".join(f"{name} {text}" for name, _, text in checks))
    failed = [name for name, passed, _ in checks if not passed]
    if failed:
        print(f"\nSTOP: H1 — preflight failed: {', '.join(failed)}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
