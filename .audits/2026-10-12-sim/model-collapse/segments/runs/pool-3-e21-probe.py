"""E21 side probe, pool iteration 3: relevance search against bulk search on the pass's themes.

Usage, from the repo root:
  uv run python .audits/2026-10-12-sim/model-collapse/segments/runs/pool-3-e21-probe.py <survey.md> <out.json>

Reads the themes from the survey's latest `Orientation` line, as `expand collect` does. For each theme it runs:
- bulk: the theme as an exact phrase, sorted by citations, the 50 first kept (as `expand.search` does);
- relevance: `/paper/search` with the theme as plain words, limit 50 (the endpoint Asta's relevance search wraps).
Calls go through `deeper_research.net.get_json`, which carries the key and takes turns with the runner's own calls.
Nothing is written to the pass's files; the comparison against the pool is done afterwards from <out.json>.
"""

import json
import sys
import time
import urllib.error
import urllib.parse
from pathlib import Path

from deeper_research.expand import API, SEARCH_LIMIT, orientation_parts, phrase
from deeper_research.net import get_json

FIELDS = "paperId,title,year,citationCount,externalIds"


def latest_orientation(survey: Path) -> str:
    """The latest `Orientation` line of the survey's retrieval log, joined across its wrapped lines."""
    text = survey.read_text()
    start = text.rfind("**Orientation")  # the label may carry a note, e.g. `Orientation (WebSearch):`
    if start < 0:
        sys.exit("no Orientation line yet")
    out = []
    for line in text[start:].splitlines():
        if out and (line.startswith("- **") or not line.strip()):
            break
        out.append(line.strip())
    return " ".join(out)


def main() -> None:
    """Run both searches per theme and save them."""
    survey, out = Path(sys.argv[1]), Path(sys.argv[2])
    _, _, themes = orientation_parts(latest_orientation(survey))
    if not themes:
        sys.exit("no themes on the Orientation line")
    res = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "themes": {}}
    for t in themes:
        q = urllib.parse.quote('"' + phrase(t) + '"')
        try:
            bulk = get_json(f"{API}/paper/search/bulk?query={q}&fields={FIELDS}&sort=citationCount:desc")
        except urllib.error.HTTPError as e:
            bulk = {"error": e.code}
        try:
            rel = get_json(
                f"{API}/paper/search?query={urllib.parse.quote(phrase(t))}&limit={SEARCH_LIMIT}&fields={FIELDS}"
            )
        except urllib.error.HTTPError as e:
            rel = {"error": e.code}
        if "error" in bulk or "error" in rel:
            res["themes"][t] = {"bulk": bulk, "relevance": rel, "time": time.strftime("%H:%M:%S")}
            print(f'"{t}": FAILED after retries: bulk {bulk.get("error", "ok")}, relevance {rel.get("error", "ok")}')
            out.write_text(json.dumps(res, indent=1))
            continue
        res["themes"][t] = {
            "bulk": {"total": bulk.get("total"), "data": (bulk.get("data") or [])[:SEARCH_LIMIT]},
            "relevance": {"total": rel.get("total"), "data": rel.get("data") or []},
        }
        b = {p["paperId"] for p in res["themes"][t]["bulk"]["data"]}
        r = {p["paperId"] for p in res["themes"][t]["relevance"]["data"]}
        print(f'"{t}": bulk {len(b)} of {bulk.get("total")}, relevance {len(r)} of {rel.get("total")}, shared {len(b & r)}')
        out.write_text(json.dumps(res, indent=1))
    out.write_text(json.dumps(res, indent=1))
    print(f"saved {out}")


if __name__ == "__main__":
    main()
