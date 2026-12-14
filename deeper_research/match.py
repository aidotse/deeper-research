"""Matching clusters across passes: the matching rule, and a simulation of earlier passes on one topic.

Usage: uv run python -m deeper_research.match simulate <topic> [--months 3,6,9] [--reps 20] [--workers 12]
       uv run python -m deeper_research.match history <topic> [--segments 4] [--seeds 5] [--reps 20] [--workers 12]

Clusters are matched by their members, on the papers both passes contain. For each old cluster, its main destination
is the new cluster holding most of its papers; for each new cluster, its main source is the old cluster contributing
most of its old papers. Then:

  matched   an old and a new cluster that are each other's main destination and source, with a majority both ways;
            the new cluster keeps the old id and name;
  split     an old cluster, not matched, whose papers form the majority of two or more new clusters that together hold
            at least half of it; and a new cluster otherwise unaccounted for, made mostly of old papers, most of them
            from one old cluster, whatever became of the rest of that cluster: a part split off it, listed under the
            old cluster's `split off`;
  merged    two or more old clusters whose majorities went into the same new cluster;
  absorbed  an old cluster, not matched, whose majority went into a new cluster that is mainly another cluster;
  vanished  an old cluster with no majority anywhere: its papers scattered;
  new       a new cluster made mostly of papers the old pass did not have;
  reshuffled a new cluster of old papers drawn from several old clusters, none of them a majority.

Clusters smaller than 3 papers on either side are fragments: they are counted, not matched, and their papers are left
out of the shares.

`simulate` treats the pool as it stood --months ago as an earlier pass: the method of deeper_research/cluster.py (the
`combined` measure, the finest level reaching tau) on the papers dated before each cutoff. It matches each to today's
clustering from graphs/<topic>/clusters.json, and separates the two causes of change by also clustering the old papers
with today's settings (today's number of clusters):

  old pass vs old papers, today's settings      the change due to settings: a different level;
  old papers, today's settings vs today          the change due to the new papers.

`history` asks, per cluster, since when today's clusters exist. It divides the pool by publication date into
--segments segments with the same number of papers each, so that a busy period gets narrower segments, and takes the
pool as it stood at the end of each segment: a snapshot. Each snapshot is clustered with today's measure and number of
clusters, at --seeds seeds, and matched to today's clustering. A cluster is first seen at the earliest snapshot from
which it is matched in a majority of seeds at every later snapshot. Where it is not matched, the report says why, from
how many of its papers the snapshot already had: fewer than 10 is a lack of data, not a change in the field; more means
its papers were grouped differently. Snapshots are cumulative and drawn from today's pool, whose old papers are the ones
still relevant today, so the history is optimistic: a real earlier pass would have looked messier.

Writes graphs/<topic>/match-simulation.json (simulate) or graphs/<topic>/history.json (history). These two commands are
experiments, not part of a pass; `history` is deferred from the pass, and nothing in a pass reads history.json. The
`match` function is part of a pass: deeper_research/cluster.py calls it after a reclustering, to match the new
clustering to the named one (for deeper_research/assign.py remap). Deterministic: every random choice is seeded.
"""

import json
import sys
import time
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray
from sklearn.metrics import adjusted_rand_score as ari

from deeper_research.cluster import (
    LEVELS,
    MEASURE,
    MIN_CLUSTER,
    SMALL,
    choose_level,
    combined_sim,
    holdout_cutoffs,
    knn_graph,
    leiden,
    level_stats,
    month_back,
    newest,
    opt,
    paper_dates,
    refs_sim,
    text_sim,
    tune,
)
from deeper_research.graph import parse, topic_dir

ROOT = Path(__file__).resolve().parent.parent

MAJORITY = 0.5  # the share that makes a cluster the main destination or source "by a majority"


# --- the matching rule ----------------------------------------------------------------------------


def match(  # noqa: C901
    old: dict[str, str], new: dict[str, str]
) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]], dict[str, int]]:
    """Match two clusterings, given as {paper id: cluster id}; returns one record per old and per new cluster."""

    def drop_fragments(lab: dict[str, str]) -> tuple[dict[str, str], int]:
        size: dict[str, int]
        size = {}
        for c in lab.values():
            size[c] = size.get(c, 0) + 1
        return {p: c for p, c in lab.items() if size[c] >= MIN_CLUSTER}, sum(
            1 for n in size.values() if n < MIN_CLUSTER
        )

    old, frag_old = drop_fragments(old)
    new, frag_new = drop_fragments(new)
    shared = set(old) & set(new)
    Oc = {c: {p for p in old if old[p] == c} for c in set(old.values())}
    N = {c: {p for p in new if new[p] == c} for c in set(new.values())}
    Os = {a: A & shared for a, A in Oc.items()}
    Ns = {b: B & shared for b, B in N.items()}
    inter = {(a, b): len(Os[a] & Ns[b]) for a in Oc for b in N}
    dest = {a: max(N, key=lambda b: inter[a, b]) for a in Oc}
    src = {b: max(Oc, key=lambda a: inter[a, b]) for b in N}
    s = {a: inter[a, dest[a]] / len(Os[a]) if Os[a] else 0.0 for a in Oc}  # share of a going to its destination
    t = {b: inter[src[b], b] / len(Ns[b]) if Ns[b] else 0.0 for b in N}  # share of b's old papers from its source

    out_old: dict[str, dict[str, Any]]
    out_new: dict[str, dict[str, Any]]
    out_old, out_new = {}, {}
    for a in Oc:
        b = dest[a]
        if src[b] == a and s[a] >= MAJORITY and t[b] >= MAJORITY:
            out_old[a] = {"case": "matched", "to": [b], "share": s[a]}
            out_new[b] = {"case": "matched", "from": [a], "share": t[b]}
    for a in Oc:
        if a in out_old:
            continue
        parts = [b for b in N if b not in out_new and src[b] == a and t[b] >= MAJORITY]
        taken = sum(inter[a, b] for b in parts) / len(Os[a]) if Os[a] else 0.0
        if len(parts) >= 2 and taken >= MAJORITY:
            out_old[a] = {"case": "split", "to": parts, "share": taken}
            for b in parts:
                out_new[b] = {"case": "split", "from": [a], "share": t[b]}
    into: dict[str, list[str]]
    into = {}
    for a in Oc:
        if a not in out_old and s[a] >= MAJORITY:
            into.setdefault(dest[a], []).append(a)
    for b, srcs in into.items():
        case = "merged" if len(srcs) >= 2 and b not in out_new else "absorbed"
        for a in srcs:
            out_old[a] = {"case": case, "to": [b], "share": s[a]}
        if case == "merged":
            out_new[b] = {"case": "merged", "from": srcs, "share": sum(inter[a, b] for a in srcs) / len(Ns[b])}
    for a in Oc:
        out_old.setdefault(a, {"case": "vanished", "to": [], "share": s[a]})
    for b in N:  # noqa: PLC0206
        if b in out_new:
            continue
        fresh = 1 - len(Ns[b]) / len(N[b])
        if fresh < MAJORITY and t[b] >= MAJORITY:
            # Mostly one old cluster's papers, though that cluster matched, merged or was absorbed elsewhere: a part
            # split off it, not a reshuffle (E159).
            a = src[b]
            out_new[b] = {"case": "split", "from": [a], "share": t[b], "fresh": fresh}
            out_old[a].setdefault("split off", []).append(b)
            continue
        out_new[b] = {"case": "new" if fresh >= MAJORITY else "reshuffled", "from": [], "share": t[b], "fresh": fresh}
    return out_old, out_new, {"old": frag_old, "new": frag_new}


def split_off(new: dict[str, Any], old: dict[str, dict[str, Any]]) -> str | None:
    """`split off` for a new cluster split off an old one that was not itself split, else None."""
    return "split off" if new["case"] == "split" and old[new["from"][0]]["case"] != "split" else None


# --- simulation -----------------------------------------------------------------------------------

# Set in each worker by setup(): the pool's records (list[dict[str, Any]]) and their dates (an array of ISO strings).
RECS: Any
DATES: Any
RECS, DATES = None, None


def setup(recs: list[dict[str, Any]], dates: NDArray[np.str_]) -> None:
    """Set the pool's records and dates, in this process or in a worker."""
    global RECS, DATES
    RECS, DATES = recs, dates


def sim(idx: NDArray[np.intp], measure: str, c: float) -> NDArray[np.float64]:
    """The measure on the papers idx alone: `text`, `refs`, or else `combined`."""
    recs = [RECS[i] for i in idx]
    if measure == "text":
        return text_sim(recs)
    if measure == "refs":
        return refs_sim(recs)
    return combined_sim(text_sim(recs), refs_sim(recs), recs, c)


def subset(idx: NDArray[np.intp], measure: str, c: float) -> Callable[[NDArray[np.intp]], NDArray[np.float64]]:
    """For level_stats' time holdout: the measure recomputed on part of the papers idx, given by positions in idx."""
    return lambda j: sim(idx[j], measure, c)


def curve(job: tuple[NDArray[np.intp], str, int, float, int]) -> list[dict[str, Any]]:
    """The stability curve on the papers idx, as deeper_research/cluster.py computes it."""
    idx, measure, k, c, reps = job
    S, d = sim(idx, measure, c), DATES[idx]
    rng = np.random.default_rng(0)
    return [
        level_stats(S, k, L, holdout_cutoffs([RECS[i] for i in idx], d), d, reps, rng, subset(idx, measure, c))
        for L in LEVELS
        if L <= len(idx) // 4
    ]


def today_settings(job: tuple[NDArray[np.intp], str, int, float, int]) -> NDArray[np.int64]:
    """The papers idx clustered with today's measure and number of clusters."""
    idx, measure, k, c, target = job
    g = knn_graph(sim(idx, measure, c), k)
    return leiden(g, tune(g, target)[0], 0)


def simulate(argv: list[str]) -> None:
    """Cluster the pool as it stood --months ago, match each to today's clustering, and write match-simulation.json."""
    topic = argv[0]
    months = opt(argv, "--months", [3, 6, 9], lambda s: [int(x) for x in s.split(",")])
    reps, workers = opt(argv, "--reps", 20, int), opt(argv, "--workers", 12, int)
    rep = json.loads((topic_dir(topic) / "clusters.json").read_text())
    k, c, tau = rep["params"]["k"], rep["params"]["c"], rep["params"]["tau"]
    papers = parse(topic)[4]
    cache = json.loads((topic_dir(topic) / "pool.json").read_text())["papers"]
    ids = rep["ids"]
    recs = [cache[a] for a in ids]
    dates = paper_dates(recs)
    setup(recs, dates)
    today = rep["assignment"]
    cites = {a: r["citations"] or 0 for a, r in zip(ids, recs, strict=False)}
    latest = newest(recs)
    if latest is None:
        sys.exit("no pool paper has a publication date; there are no earlier passes to simulate")
    passes = [(m, np.flatnonzero(dates < month_back(latest, m))) for m in months]
    print(
        f"{topic}: {len(ids)} papers today; level {rep['level']}; "
        f"earlier passes {', '.join(f'{m} months ago ({len(i)} papers)' for m, i in passes)}"
    )

    t0 = time.time()
    with ProcessPoolExecutor(workers, initializer=setup, initargs=(recs, dates)) as ex:
        curves = list(ex.map(curve, [(idx, MEASURE, k, c, reps) for _, idx in passes]))
        settled = list(ex.map(today_settings, [(idx, MEASURE, k, c, rep["level"]) for _, idx in passes]))
    print(f"done in {time.time() - t0:.0f}s")

    def label(members: list[str]) -> str:
        top = max(members, key=lambda a: cites[a])
        return f"{len(members):>3} papers, e.g. {papers[top]['title'][:60]}"

    report: list[dict[str, Any]]
    counts: dict[str, int]
    report = []
    for pi, (m, idx) in enumerate(passes):
        cv = curves[pi]
        li, level_why = choose_level(cv, tau)
        lab = np.array(cv[li]["labels"])
        old = {ids[i]: f"o{int(x) + 1}" for i, x in zip(idx, lab, strict=False)}
        old_ids = [ids[i] for i in idx]
        now_old = [today[a] for a in old_ids]
        aris = {
            "old pass vs today": float(ari(lab, now_old)),
            "old pass vs old papers at today's settings": float(ari(lab, settled[pi])),
            "old papers at today's settings vs today": float(ari(settled[pi], now_old)),
        }
        mo, mn, frags = match(old, today)
        counts = {"fragments in the old pass": frags["old"]} if frags["old"] else {}
        for r in mo.values():
            counts[r["case"]] = counts.get(r["case"], 0) + 1
        for r in mn.values():
            case = split_off(r, mo) or r["case"]
            if case in ("new", "reshuffled", "split off"):
                counts[case] = counts.get(case, 0) + 1
        print(f"\n{m} months ago: {len(idx)} papers; level {cv[li]['clusters']} ({level_why})")
        print("  ARI " + "; ".join(f"{a}: {b:.2f}" for a, b in aris.items()))
        print("  " + ", ".join(f"{n} {case}" for case, n in sorted(counts.items(), key=lambda kv: -kv[1])))
        members_old = {a: [p for p in old if old[p] == a] for a in mo}  # fragments are not in mo
        for a in sorted(mo, key=lambda a: -len(members_old[a])):
            r = mo[a]
            print(f"    {a:>4} {label(members_old[a])}  -> {r['case']} {', '.join(r['to'])} ({r['share']:.0%})")
        for b, r in sorted(mn.items()):
            if r["case"] in ("new", "reshuffled") or split_off(r, mo):
                members = [p for p in today if today[p] == b]
                case = split_off(r, mo) or r["case"]
                print(f"    {b:>4} {label(members)}  <- {case} ({r['fresh']:.0%} papers new)")
        report.append(
            {
                "months_ago": m,
                "papers": len(idx),
                "measure": MEASURE,
                "level": cv[li]["clusters"],
                "level_reason": level_why,
                "ari": aris,
                "counts": counts,
                "fragments": frags,
                "old": mo,
                "new": mn,
                "assignment": old,
            }
        )
    out = topic_dir(topic) / "match-simulation.json"
    out.write_text(
        json.dumps(
            {
                "generated": time.strftime("%Y-%m-%d"),
                "today_level": rep["level"],
                "today_measure": MEASURE,
                "passes": report,
            },
            indent=1,
        )
    )
    print(f"\nwrote {out.relative_to(ROOT)}")


# --- history --------------------------------------------------------------------------------------


def snapshot(job: tuple[NDArray[np.intp], str, int, float, int, int, int]) -> dict[str, Any]:
    """One snapshot clustered with today's settings: its stability at that count, and its labels at several seeds."""
    idx, measure, k, c, target, seeds, reps = job
    S, d = sim(idx, measure, c), DATES[idx]
    g = knn_graph(S, k)
    gamma, got = tune(g, target)
    st = level_stats(
        S,
        k,
        target,
        holdout_cutoffs([RECS[i] for i in idx], d),
        d,
        reps,
        np.random.default_rng(0),
        subset(idx, measure, c),
    )
    return {"clusters": got, "stability": st["stability"], "labels": [leiden(g, gamma, s) for s in range(seeds)]}


def cluster_history(
    ids: list[str],
    recs: list[dict[str, Any]],
    dates: NDArray[np.str_],
    today: dict[str, str],
    measure: str,
    level: int,
    k: int,
    c: float,
    tau: float,
    segments: int = 4,
    seeds: int = 5,
    reps: int = 20,
    workers: int = 12,
) -> dict[str, Any]:
    """Since when each of today's clusters exists, from snapshots of the pool at equal-count date cutoffs.

    today maps each paper id to its cluster id. Returns the snapshots, and per cluster its first-seen cutoff, a
    statement in words, and at each snapshot how many of its papers existed and whether it was matched.
    """
    setup(recs, dates)
    order = np.sort(dates)
    cuts = [str(order[int(len(ids) * q / segments)]) for q in range(1, segments)]
    snaps = [(cut, np.flatnonzero(dates < cut)) for cut in cuts]
    with ProcessPoolExecutor(workers, initializer=setup, initargs=(recs, dates)) as ex:
        runs = list(ex.map(snapshot, [(idx, measure, k, c, level, seeds, reps) for _, idx in snaps]))
    names = sorted(set(today.values()), key=lambda b: int(b[1:]) if b[1:].isdigit() else b)
    members = {b: [a for a in ids if today[a] == b] for b in names}
    out: dict[str, dict[str, Any]]
    rows: list[dict[str, Any]]
    first: int | None
    out = {}
    for b in names:
        rows = []
        for (cut, idx), run in zip(snaps, runs, strict=False):
            have = {ids[i] for i in idx}
            cases = [
                match({ids[i]: f"s{int(x)}" for i, x in zip(idx, lab, strict=False)}, today)[1].get(
                    b, {"case": "fragment"}
                )["case"]
                for lab in run["labels"]
            ]
            matched, present = cases.count("matched"), sum(a in have for a in members[b])
            common = max(set(cases), key=cases.count)
            why = (
                "found"
                if matched > seeds // 2
                else f"too few papers ({present})"
                if present < SMALL
                else f"its papers were grouped differently ({common})"
            )
            rows.append(
                {
                    "cutoff": cut,
                    "present": present,
                    "matched_seeds": matched,
                    "case": common,
                    "why": why,
                    "snapshot_stability": run["stability"],
                }
            )
        first = None  # the earliest snapshot from which the cluster is found at every later snapshot
        for j in range(len(rows) - 1, -1, -1):
            if rows[j]["why"] != "found":
                break
            first = j
        out[b] = {
            "first_seen": cuts[first] if first is not None else None,
            "snapshots": rows,
            "statement": statement(rows, first, tau),
        }
    return {
        "segments": segments,
        "seeds": seeds,
        "cutoffs": cuts,
        "snapshots": [
            {"cutoff": cut, "papers": len(idx), "clusters": run["clusters"], "stability": run["stability"]}
            for (cut, idx), run in zip(snaps, runs, strict=False)
        ],
        "clusters": out,
    }


def statement(rows: list[dict[str, Any]], first: int | None, tau: float) -> str:
    """Since when a cluster exists, in words. A snapshot below tau is itself unreliable, so its finding is hedged."""
    if first is None:
        return f"new since {rows[-1]['cutoff']}; before that, {rows[-1]['why']}"
    st = rows[first]["snapshot_stability"]
    hedge, note = ("probably ", f" (that snapshot's stability {st:.2f})") if st < tau else ("", "")
    if first == 0:
        return f"{hedge}since {rows[0]['cutoff']} or earlier{note}"
    return f"{hedge}since {rows[first]['cutoff']}{note}; before that, {rows[first - 1]['why']}"


def history(argv: list[str]) -> None:
    """Report since when each of today's clusters exists, print the log line, and write history.json."""
    topic = argv[0]
    segments, seeds = opt(argv, "--segments", 4, int), opt(argv, "--seeds", 5, int)
    reps, workers = opt(argv, "--reps", 20, int), opt(argv, "--workers", 12, int)
    rep = json.loads((topic_dir(topic) / "clusters.json").read_text())
    papers = parse(topic)[4]
    cache = json.loads((topic_dir(topic) / "pool.json").read_text())["papers"]
    ids = rep["ids"]
    recs = [cache[a] for a in ids]
    dates = paper_dates(recs)
    h = cluster_history(
        ids,
        recs,
        dates,
        rep["assignment"],
        rep["measure"],
        rep["level"],
        rep["params"]["k"],
        rep["params"]["c"],
        rep["params"]["tau"],
        segments,
        seeds,
        reps,
        workers,
    )
    cites = {a: r["citations"] or 0 for a, r in zip(ids, recs, strict=False)}
    print(f"{topic}: {len(ids)} papers; today {rep['level']} clusters by {rep['measure']}")
    print("snapshots, clustered with today's settings:")
    for sn in h["snapshots"]:
        print(
            f"  before {sn['cutoff']}: {sn['papers']:>3} papers, {sn['clusters']} clusters, "
            f"stability {sn['stability']:.2f}"
        )
    print(f"per cluster (papers present at each snapshot, found in how many of {seeds} seeds):")
    for b, e in h["clusters"].items():
        mem = [a for a in ids if rep["assignment"][a] == b]
        top = max(mem, key=lambda a: cites[a])
        print(f"  {b} ({len(mem)} papers, e.g. {papers[top]['title'][:55]}): {e['statement']}")
        for row in e["snapshots"]:
            print(f"      before {row['cutoff']}: {row['present']:>3} papers, found {row['matched_seeds']}/{seeds}")
    print("\nlog line:\n" + log_line(h))
    out = topic_dir(topic) / "history.json"
    out.write_text(
        json.dumps(
            {"generated": time.strftime("%Y-%m-%d"), "level": rep["level"], "measure": rep["measure"], **h}, indent=1
        )
    )
    print(f"\nwrote {out.relative_to(ROOT)}")


def log_line(h: dict[str, Any]) -> str:
    """The retrieval log's Temporal stability line; the agent replaces computed ids with the Clusters table's ids."""
    snaps = ", ".join(
        f"{sn['cutoff']} ({sn['papers']} papers, stability {sn['stability']:.2f})" for sn in h["snapshots"]
    )
    per = " | ".join(f"{b} {e['statement']}" for b, e in h["clusters"].items())
    return f"- **Temporal stability:** {h['segments']} equal-count segments; snapshots {snaps}; {per}"


if __name__ == "__main__":
    commands = {"simulate": simulate, "history": history}
    if len(sys.argv) < 3 or sys.argv[1] not in commands:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    commands[sys.argv[1]](sys.argv[2:])
