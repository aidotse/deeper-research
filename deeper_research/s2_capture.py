"""Capture the live Semantic Scholar API's answers to a fixed, varied set of calls: the local service's reference.

Usage:
    uv run --extra snapshot python -m deeper_research.s2_capture plan STORE OUT [--seed N]
    uv run python -m deeper_research.s2_capture run OUT

`plan` writes `OUT/plan.json`: the calls, built from the papers of the surveys' pools (`graphs/*/pool.json`) and a
sample drawn from a store built by deeper_research/s2_build.py, chosen to vary in what an answer could differ on: with
and without an arXiv ID, abstract or TLDR; uncited, cited and very highly cited; with no references; old and new; and
IDs that resolve to nothing, a versioned or old-style arXiv ID, and a paperId that is not the paper's primary one.
Every endpoint and field set the scripts use is called on the sample (design/s2-snapshot.md, the table of endpoints).

`run` sends each call in the plan through deeper_research/net.py, which paces them and carries the key, and writes the
answer to `OUT/calls/<n>-<name>.json` with the request, status and time; a call already answered is skipped, so a run
can be stopped and started again. The key is never written. Run it detached, since the API's 429s make it slow:
    setsid nohup uv run python -m deeper_research.s2_capture run OUT > OUT/run.log 2>&1 < /dev/null &
"""

import argparse
import json
import random
import sys
import time
import urllib.error
import urllib.parse
from pathlib import Path
from typing import Any

from deeper_research import net

API = "https://api.semanticscholar.org"
GRAPH = f"{API}/graph/v1"
# Every batch field set the scripts send, by the script and constant that sends it.
FIELD_SETS = {
    "pool.FIELDS": "externalIds,openAccessPdf,publicationDate,year,citationCount,referenceCount,references.paperId,"
    "embedding.specter_v2",
    "pool.S2_IDS": "externalIds,openAccessPdf",
    "expand.LISTS": "citationCount,referenceCount,references.paperId,citations.paperId",
    "expand.META": "title,abstract,externalIds,openAccessPdf,tldr",
    "expand.arxiv_texts": "abstract,tldr",
    "fringe.FIELDS": "title,abstract,tldr,externalIds,publicationDate,year,citationCount,referenceCount,"
    "references.paperId,embedding.specter_v2",
    "assign.S2_TITLES": "title,externalIds,openAccessPdf",
    "assign.S2_ADD": "title,externalIds,openAccessPdf,embedding.specter_v2",
    "bib.S2_META": "title,authors,year,venue,publicationDate,externalIds",
    "graph.S2_BATCH": "title,year,citationCount,references.externalIds",
    "fulltext": "openAccessPdf",
    "preflight": "title",
}
PHRASES = [
    "model collapse",
    "synthetic data",
    "chain of thought",
    "curse of recursion",
    "self-consuming generative models",
    "knowledge distillation",
    "graph neural network",
    "protein folding",
    "large language model",
    "CRISPR",
    "the",
    "zzqx unlikely phrase qqzz",
    "COVID-19 vaccine hesitancy",
    "reinforcement learning from human feedback",
    "Leiden algorithm",
]
UNKNOWN_SHA = "0" * 40
GAVE_UP_PAUSE = 300
GAVE_UP_ATTEMPTS = 20


def pool_papers(root: Path) -> list[dict[str, Any]]:
    """The papers of every survey's pool, as pool.json records them."""
    out: list[dict[str, Any]] = []
    for f in sorted(root.glob("graphs/*/pool.json")):
        out += json.loads(f.read_text())["papers"].values()
    return out


def store_sample(store: Path, rng: random.Random) -> dict[str, list[str]]:
    """IDs drawn from a built store, in strata that differ in what an answer could hold."""
    import duckdb  # noqa: PLC0415

    con = duckdb.connect(str(store), read_only=True)
    seed = rng.random()
    con.execute("SELECT setseed(?)", [seed * 2 - 1])

    def ids(where: str, n: int, column: str = "'CorpusId:' || p.corpusid") -> list[str]:
        # `where` and `column` are fixed text of this module.
        q = f"SELECT {column} FROM papers p WHERE {where} ORDER BY random() LIMIT {n}"  # noqa: S608
        return [r[0] for r in con.execute(q).fetchall()]

    has_abs = "EXISTS (SELECT 1 FROM abstracts a WHERE a.corpusid = p.corpusid AND a.abstract IS NOT NULL)"
    has_tldr = "EXISTS (SELECT 1 FROM tldrs t WHERE t.corpusid = p.corpusid)"
    strata = {
        "arxiv": ids("externalids->>'ArXiv' IS NOT NULL", 8, "'ARXIV:' || (p.externalids->>'ArXiv')"),
        "arxiv_old_style": ids("externalids->>'ArXiv' LIKE '%/%'", 2, "'ARXIV:' || (p.externalids->>'ArXiv')"),
        "uncited": ids("citationcount = 0", 4),
        "cited_1000": ids("citationcount BETWEEN 1000 AND 9999", 4),
        "cited_10000": ids("citationcount >= 10000", 3),
        "no_references": ids("referencecount = 0", 3),
        "before_1950": ids("year < 1950", 3),
        "since_2026": ids("year >= 2026", 3),
        "no_year": ids("year IS NULL", 2),
        "with_abstract_and_tldr": ids(f"{has_abs} AND {has_tldr}", 4),
        "no_abstract": ids(f"NOT {has_abs}", 4),
        "doi_only": ids("externalids->>'DOI' IS NOT NULL AND externalids->>'ArXiv' IS NULL", 3),
        "by_paperid": ids("paperid <> ''", 4, "p.paperid"),
    }
    rows = con.execute('SELECT lower(hex(sha)) FROM paper_ids WHERE NOT "primary" ORDER BY random() LIMIT 3').fetchall()
    strata["paperid_not_primary"] = [r[0] for r in rows]
    con.close()
    return strata


def batch_call(name: str, fields: str, ids: list[str]) -> dict[str, Any]:
    """A `paper/batch` call."""
    return {"name": name, "url": f"{GRAPH}/paper/batch?fields={fields}", "body": {"ids": ids}}


def plan(store: Path, out: Path, seed: int) -> None:
    """Write the plan of calls to `out/plan.json`."""
    # A seeded sample, so that the plan can be drawn again; nothing here is secret.
    rng = random.Random(seed)  # noqa: S311
    pool = pool_papers(Path.cwd())
    picked = rng.sample(pool, min(40, len(pool)))
    pool_ids = [f"ARXIV:{p['arxiv']}" if p.get("arxiv") and i % 2 else p["corpus"] for i, p in enumerate(picked)]
    strata = store_sample(store, rng)
    edge = {
        "unknown": [UNKNOWN_SHA, "CorpusId:1", "ARXIV:9999.99999"],
        "arxiv_versioned": [f"{i}v2" for i in pool_ids if i.startswith("ARXIV:")][:2],
    }
    every = pool_ids + [i for v in strata.values() for i in v] + [i for v in edge.values() for i in v]
    calls = [batch_call(f"batch-{k}", f, every) for k, f in FIELD_SETS.items()]
    # Lists: varied papers, the first page; the deepest page the API serves, and the one past it, for big ones.
    listed = pool_ids[:6] + strata["uncited"][:2] + strata["cited_1000"][:2] + strata["no_references"][:2]
    listed += strata["arxiv"][:2] + strata["by_paperid"][:2] + edge["unknown"][:1]
    for pid in listed:
        for ep in ("references", "citations"):
            q = urllib.parse.quote(pid, safe=":")
            calls.append({"name": f"{ep}-{pid}", "url": f"{GRAPH}/paper/{q}/{ep}?fields=paperId&limit=1000&offset=0"})
    for pid in strata["cited_10000"][:2]:
        q = urllib.parse.quote(pid, safe=":")
        for off in (1000, 8999, 9000):
            calls.append(
                {
                    "name": f"citations-{pid}-{off}",
                    "url": f"{GRAPH}/paper/{q}/citations?fields=paperId&limit=1000&offset={off}",
                }
            )
    for phrase in PHRASES:
        q = urllib.parse.quote(f'"{phrase}"')
        calls.append(
            {
                "name": f"search-{phrase}",
                "url": f"{GRAPH}/paper/search/bulk?query={q}&fields=paperId&sort=citationCount:desc",
            }
        )
    seeds = [p["s2"] for p in picked if p.get("s2")]
    for n, limit in ((1, 100), (5, 100), (20, 500), (len(seeds), 500)):
        calls.append(
            {
                "name": f"recommendations-{n}-seeds-{limit}",
                "url": f"{API}/recommendations/v1/papers?fields=paperId,externalIds&limit={limit}",
                "body": {"positivePaperIds": seeds[:n]},
            }
        )
    calls.append(
        {
            "name": "recommendations-with-unknown",
            "url": f"{API}/recommendations/v1/papers?fields=paperId,externalIds&limit=100",
            "body": {"positivePaperIds": [*seeds[:3], UNKNOWN_SHA]},
        }
    )
    out.mkdir(parents=True, exist_ok=True)
    meta = {"seed": seed, "store": str(store), "strata": strata, "edge": edge, "pool_ids": pool_ids}
    (out / "plan.json").write_text(json.dumps({"meta": meta, "calls": calls}, indent=1))
    print(f"{len(calls)} calls over {len(every)} IDs written to {out / 'plan.json'}")


def send(call: dict[str, Any]) -> tuple[int, Any]:
    """Send one call; its status and parsed answer, or the error body. Waits out net.py giving up, as a run is long."""
    for attempt in range(GAVE_UP_ATTEMPTS):
        try:
            status, _, body = net.request(call["url"], call.get("body"))
            return status, json.loads(body)
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="replace")
            try:
                return e.code, json.loads(text)
            except json.JSONDecodeError:
                return e.code, text
        except net.GaveUpError as e:
            if attempt == GAVE_UP_ATTEMPTS - 1:
                raise
            print(f"  {e}; trying again in {GAVE_UP_PAUSE}s", flush=True)
            time.sleep(GAVE_UP_PAUSE)
    raise AssertionError  # unreachable: the loop returns or raises


def slug(name: str) -> str:
    """A file-name-safe form of a call's name."""
    return "".join(c if c.isalnum() or c in "-_." else "_" for c in name)[:80]


def run(out: Path) -> None:
    """Send every call in `out/plan.json` not yet answered, writing each answer as it comes."""
    calls = json.loads((out / "plan.json").read_text())["calls"]
    folder = out / "calls"
    folder.mkdir(exist_ok=True)
    for n, call in enumerate(calls):
        path = folder / f"{n:03d}-{slug(call['name'])}.json"
        if path.exists():
            continue
        status, answer = send(call)
        record = {"request": call, "status": status, "at": time.strftime("%FT%T%z"), "answer": answer}
        path.write_text(json.dumps(record, indent=1))
        print(f"{time.strftime('%T')} {n + 1}/{len(calls)} {call['name']}: {status}", flush=True)
    print("done", flush=True)


def main(argv: list[str] | None = None) -> int:
    """Run the command in `argv`."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("store", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--seed", type=int, default=0)
    r = sub.add_parser("run")
    r.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.cmd == "plan":
        plan(args.store, args.out, args.seed)
    else:
        run(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
