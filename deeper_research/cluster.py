"""Cluster a topic's pool by the method in docs/process.md, "Clustering method".

Usage: uv run python -m deeper_research.cluster <topic> [--k 10] [--c 10] [--tau 0.75] [--reps 20] [--nulls 1]
                                        [--levels 3,4,5,6,8,10,12,15,18,22] [--level coarser|finer|stablest|N]

Reads the pool sidecar graphs/<topic>/pool.json (from deeper_research/pool.py). The similarity measure is fixed:
`combined`, the text similarity (SPECTER2 embeddings) and the reference similarity (bibliographic coupling), each
converted to per-paper neighbour ranks and mixed per pair with weight w = n / (n + c) on references, n being the shorter
of the two reference lists. For each level of a grid of cluster counts, it clusters the pool with Leiden and measures
stability by time holdout and resampling. A holdout rerun recomputes the similarity on the older papers alone, rank
normalisation included, as the pool would have been months ago, counting back from the newest publication date (a
year alone does not count); a paper with neither a date nor a year is left out of every holdout. The chosen level is
the finest whose stability reaches --tau, 0.75 by default, within one standard error, even if a coarser level dips below
it; the curve prints each level's stability to three decimals with its standard error, and marks each that reaches
--tau with `*`. If every holdout
cutoff is skipped (less than 30% of the pool older than it), or no paper has a publication date, stability is the
resampling score alone, and the printout says so.

It also runs the same pipeline once on structure-free null data of the same size and shape (--nulls draws, 1 by
default, averaged). The null serves only as the `no structure` guard: real stability exceeding it by less than 0.15 at
every level. --nulls 0 is refused, since without a null draw the guard cannot run.

It also scores every paper for how poorly the rest of the pool covers it, the fringe score: its distance to its k
nearest neighbours, text and references mixed per paper by w = n / (n + c), n being its resolved references, so that a
paper without reference data is scored by its text; then ranked once within its age cohort, the COHORT (30) papers
nearest to it by publication date. The score is a percentile within that cohort.

The input's `granularity` steering (docs/formats.md) moves the chosen level one step coarser or finer, or to the
level of N clusters; --level does the same as a user override and takes precedence, and also takes `stablest`, the most
stable level (of two equally stable, the finer). A level below tau is flagged. Each value is a principle, applied
afresh to this run's curve, so a user's level decision is re-applied with the same --level on every rerun.

If a previous clusters.json exists, the new clustering is matched to it by shared papers (deeper_research/match.py,
`match`), so that `deeper_research/assign.py remap` can carry cluster names over; papers that left the pool since
(deeper_research/assign.py remove and merge) are left out of the match. It then compares this run's level with the
level in use: with both curves where they differ, and `HALT: H5` where the same --level principle that chose the
level in use now chooses another (docs/process.md, "Choosing the level").

Writes graphs/<topic>/clusters.json and prints the retrieval log's `Clustering` line. Deterministic: every random
choice is seeded, and `params` records the seeds, the defaults used and the installed package versions. Usage errors
exit with status 2.
"""

import json
import platform
import sys
import time
from collections.abc import Callable, Iterable
from datetime import date
from importlib.metadata import version
from itertools import combinations
from pathlib import Path
from statistics import NormalDist
from typing import Any, NoReturn, cast

import igraph as ig
import leidenalg as la
import numpy as np
from numpy.typing import ArrayLike, NDArray
from sklearn.metrics import adjusted_mutual_info_score as ami
from sklearn.metrics import adjusted_rand_score as ari
from sklearn.metrics import silhouette_score

from deeper_research.check import sections, table_rows
from deeper_research.graph import parse, topic_dir
from deeper_research.inputs import read_input

ROOT = Path(__file__).resolve().parent.parent

LEVELS = [3, 4, 5, 6, 8, 10, 12, 15, 18, 22]
MEASURE = "combined"  # fixed; `text` and `refs` are its inputs, and the fringe score's
HOLDOUT_MONTHS = [3, 6, 9]
MIN_HOLDOUT_SHARE = 0.3  # skip a cutoff that leaves fewer papers than this
TAU = 0.75  # a level is stable if its stability (mean of holdout and resampling ARI) reaches this
SUBCLUSTER_SCORE = 0.6  # a sub-cluster counts as stable if its clusterwise score reaches this
MIN_CLUSTER = 3  # clusters and sub-clusters smaller than this get no stability score
# Diagnostics for when stability fails; see docs/process.md, "When stability fails".
UNSTABLE = 0.6  # a cluster below this clusterwise score is unstable
SMALL = 10  # an unstable cluster smaller than this is thin: expand its region
EXCHANGE = 0.2  # two unstable clusters whose papers are co-assigned this often in reruns trade papers
NO_STRUCTURE = 0.15  # if real stability never exceeds the null by this much, there is little structure
BROAD = 0.9  # a coarsest level this stable, with nothing finer reaching tau: a broad scope, noted, not a diagnostic
THIN_REFS = 10  # papers with fewer resolved references than this carry little reference signal
# Defaults of the command-line settings, recorded in `params`. The spec fixes none of these values.
K = 10  # --k: neighbours per paper in the graph, and in the fringe score
C_REFS = 10.0  # --c: the reference weight w = n / (n + c) reaches 0.5 at c resolved references
REPS = 20  # --reps: resampling reruns per level
NULLS = 1  # --nulls: structure-free null draws, averaged
COHORT = 30  # the fringe score's age cohort: the papers nearest by publication date (more on ties)
# Every seed the method uses, recorded in `params`.
SEEDS = {
    "leiden": 0,
    "resolution_search": 0,
    "holdout_leiden": [0, 1, 2],
    "resample_draws": "default_rng(0)",
    "resample_leiden": "rerun index",
    "seed_agreement": [0, 1, 2, 3, 4],
    "exchange_draws": "default_rng(1)",
    "null_data": "default_rng(1000 + draw)",
    "null_resample_draws": "default_rng(0) per level",
}
PACKAGES = ["numpy", "scikit-learn", "igraph", "leidenalg"]


def usage(msg: str) -> NoReturn:
    """Print a usage error and exit with status 2."""
    print(f"usage error: {msg}", file=sys.stderr)
    sys.exit(2)


def opt[T](argv: list[str], name: str, default: T, cast: Callable[[str], T]) -> T:
    """The value after the flag `name` in argv, converted by cast; default if absent. A missing or bad value exits 2."""
    if name not in argv:
        return default
    try:
        return cast(argv[argv.index(name) + 1])
    except (IndexError, ValueError):
        usage(f"{name} needs a value" + (f" such as {default}" if default is not None else ""))


# --- similarity measures --------------------------------------------------------------------------


def text_sim(recs: list[dict[str, Any]]) -> NDArray[np.float64]:
    """The text similarity: cosine similarity of the papers' embeddings."""
    X = np.array([r["embedding"] for r in recs], dtype=float)
    X /= np.linalg.norm(X, axis=1, keepdims=True)
    return cast(NDArray[np.float64], X @ X.T)


def refs_sim(recs: list[dict[str, Any]]) -> NDArray[np.float64]:
    """The reference similarity: bibliographic coupling, shared references over the geometric mean of the list sizes."""
    sets = [set(r["refs"]) for r in recs]
    n = len(sets)
    S = np.zeros((n, n))
    for i, j in combinations(range(n), 2):
        if sets[i] and sets[j]:
            S[i, j] = S[j, i] = len(sets[i] & sets[j]) / np.sqrt(len(sets[i]) * len(sets[j]))
    np.fill_diagonal(S, 1.0)
    return S


def rank_norm(S: NDArray[np.float64], zero_is_missing: bool = False) -> NDArray[np.float64]:
    """Per-paper percentile rank of every other paper, symmetrised, so that two measures share one scale."""
    n = len(S)
    R = np.zeros_like(S)
    for i in range(n):
        row = S[i].copy()
        row[i] = -np.inf
        R[i] = np.argsort(np.argsort(row)) / (n - 2)
        if zero_is_missing:
            R[i][S[i] <= 0] = 0.0
        R[i, i] = 0.0
    return (R + R.T) / 2


def combined_sim(
    T: NDArray[np.float64], C: NDArray[np.float64], recs: list[dict[str, Any]], c: float
) -> NDArray[np.float64]:
    """The `combined` measure: rank-normalised references and text, mixed per pair with weight n / (n + c)."""
    n_refs = np.array([len(r["refs"]) for r in recs], dtype=float)
    n = np.minimum.outer(n_refs, n_refs)
    w = n / (n + c)
    return cast(NDArray[np.float64], w * rank_norm(C, zero_is_missing=True) + (1 - w) * rank_norm(T))


# --- clustering -----------------------------------------------------------------------------------


def knn_graph(S: NDArray[np.float64], k: int) -> ig.Graph:
    """The weighted graph linking each paper to its k most similar papers, of positive similarity."""
    edges: dict[tuple[int, int], float]
    edges = {}
    for i in range(len(S)):
        row = S[i].copy()
        row[i] = -np.inf
        for j in np.argsort(row)[::-1][:k]:
            if row[j] > 0:
                key = (min(i, j), max(i, j))
                edges[key] = max(edges.get(key, 0.0), float(row[j]))
    g = ig.Graph(n=len(S), edges=list(edges))
    g.es["weight"] = list(edges.values())
    return g


def leiden(g: ig.Graph, gamma: float, seed: int) -> NDArray[np.int64]:
    """Leiden communities of g at resolution gamma, with the given seed: a cluster label per paper."""
    p = la.find_partition(
        g, la.RBConfigurationVertexPartition, weights="weight", resolution_parameter=gamma, seed=seed, n_iterations=-1
    )
    return np.array(p.membership)


def n_clusters(labels: NDArray[np.int64]) -> int:
    """The number of clusters with two or more papers."""
    return int(sum(np.bincount(labels) >= 2))


def tune(g: ig.Graph, target: int) -> tuple[float, int]:
    """Bisect the resolution towards `target` clusters of two or more papers; return the closest found."""
    best: tuple[float, int] | None
    lo, hi, best = 0.02, 50.0, None
    for _ in range(40):
        mid = np.sqrt(lo * hi)
        got = n_clusters(leiden(g, mid, 0))
        if best is None or abs(got - target) < abs(best[1] - target):
            best = (mid, got)
        if got == target:
            break
        lo, hi = (mid, hi) if got < target else (lo, mid)
    return cast(tuple[float, int], best)


# --- null model -----------------------------------------------------------------------------------
# Structure-free data of the same size and overall shape. Coarse splits can be stable even with no clusters at all,
# because a featureless cloud can be cut into a few large pieces the same way each time; subtracting the null
# stability removes that.


def null_text(recs: list[dict[str, Any]], rng: np.random.Generator) -> NDArray[np.float64]:
    """Gaussian vectors with the embeddings' mean and covariance: same spread, no cluster structure."""
    X = np.array([r["embedding"] for r in recs], dtype=float)
    mu, Xc = X.mean(axis=0), X - X.mean(axis=0)
    Z = rng.standard_normal((len(X), len(X))) / np.sqrt(len(X) - 1)
    Y = mu + Z @ Xc
    Y /= np.linalg.norm(Y, axis=1, keepdims=True)
    return cast(NDArray[np.float64], Y @ Y.T)


def null_refs(recs: list[dict[str, Any]], rng: np.random.Generator) -> NDArray[np.float64]:
    """Reference lists reshuffled among papers, keeping each paper's list length and each reference's popularity."""
    stubs = [x for r in recs for x in r["refs"]]
    rng.shuffle(stubs)
    fake: list[dict[str, Any]]
    fake, i = [], 0
    for r in recs:
        fake.append({"refs": stubs[i : i + len(r["refs"])]})
        i += len(r["refs"])
    return refs_sim(fake)


def recluster(S: NDArray[np.float64], idx: NDArray[np.intp], k: int, gamma: float, seed: int) -> NDArray[np.int64]:
    """Leiden labels of the papers idx alone, on S sliced to them."""
    return leiden(knn_graph(S[np.ix_(idx, idx)], k), gamma, seed)


def subset_sim(
    T: NDArray[np.float64], C: NDArray[np.float64], recs: list[dict[str, Any]], c: float
) -> Callable[[NDArray[np.intp]], NDArray[np.float64]]:
    """The `combined` measure recomputed on a subset of papers, given by their indices: rank normalisation included."""
    return lambda idx: combined_sim(T[np.ix_(idx, idx)], C[np.ix_(idx, idx)], [recs[i] for i in idx], c)


# --- scores ---------------------------------------------------------------------------------------


def best_jaccard(ref: NDArray[np.int64], labels: NDArray[np.int64]) -> dict[int, float]:
    """Per cluster of ref, its best Jaccard overlap with any cluster of labels, over the same papers."""
    out: dict[int, float]
    out = {}
    for c in np.unique(ref):
        A = set(np.flatnonzero(ref == c))
        out[int(c)] = max(
            len(A & B) / len(A | B) for B in (set(np.flatnonzero(labels == d)) for d in np.unique(labels))
        )
    return out


def part_score(part: Iterable[int], reruns: list[tuple[NDArray[np.int64], NDArray[np.int64]]]) -> float | None:
    """The clusterwise score of any set of papers, averaged over the resampling reruns.

    The clusterwise score of any set of papers: its best Jaccard overlap with a cluster of each resampling rerun, on
    the papers the rerun kept, averaged. For a whole cluster it equals that cluster's clusterwise score.
    """
    js: list[float]
    part, js = {int(i) for i in part}, []
    for idx, lab in reruns:
        A = {j for j, i in enumerate(idx) if i in part}
        if A:
            js.append(max(len(A & B) / len(A | B) for B in (set(np.flatnonzero(lab == d)) for d in np.unique(lab))))
    return float(np.mean(js)) if js else None


def mean_se(xs: ArrayLike) -> tuple[float, float]:
    """The mean of xs and its standard error; the error is 0.0 for a single value."""
    xs = np.asarray(xs, dtype=float)
    return float(xs.mean()), float(xs.std(ddof=1) / np.sqrt(len(xs))) if len(xs) > 1 else 0.0


def link_lift(labels: NDArray[np.int64], edges: list[tuple[int, ...]]) -> float | None:
    """The share of citation links within a cluster, over the share expected by chance; None without links."""
    if not edges:
        return None
    inside = np.mean([labels[a] == labels[b] for a, b in edges])
    return float(inside / (np.bincount(labels) / len(labels)).__pow__(2).sum())


def cohesion(
    labels: NDArray[np.int64], T: NDArray[np.float64], C: NDArray[np.float64], edges: list[tuple[int, ...]]
) -> dict[str, float | None]:
    """The clustering's silhouette on text and on reference distances, and its citation link lift."""
    out: dict[str, float | None]
    out = {}
    for name, S in (("text", T), ("refs", C)):
        D = np.clip(1 - S, 0, None)
        np.fill_diagonal(D, 0)
        out[f"silhouette_{name}"] = (
            float(silhouette_score(D, labels, metric="precomputed")) if len(set(labels)) > 1 else 0.0
        )
    out["citation_link_lift"] = link_lift(labels, edges)
    return out


def level_stats(
    S: NDArray[np.float64],
    k: int,
    target: int,
    cutoffs: list[str],
    dates: NDArray[np.str_],
    reps: int,
    rng: np.random.Generator,
    sub: Callable[[NDArray[np.intp]], NDArray[np.float64]] | None = None,
) -> dict[str, Any]:
    """Stability at one level.

    `sub(idx)`, if given, recomputes the similarity on the papers idx alone, for the time
    holdout: the older papers on their own, as an earlier pass would have measured them. Without it, S is sliced.
    """
    g = knn_graph(S, k)
    gamma, got = tune(g, target)
    full = leiden(g, gamma, 0)
    n = len(S)
    hold: list[float]
    hold = []
    for cut in cutoffs:
        idx = np.flatnonzero(dates < cut)
        g_old = knn_graph(sub(idx) if sub else S[np.ix_(idx, idx)], k)
        for seed in range(3):
            hold.append(ari(full[idx], leiden(g_old, gamma, seed)))
    res: list[float]
    cw: dict[int, Any]  # a list of rerun scores per cluster, then their mean
    reruns: list[tuple[NDArray[np.int64], NDArray[np.int64]]]
    res, cw, reruns = [], {c: [] for c in np.unique(full) if (full == c).sum() >= MIN_CLUSTER}, []
    for r in range(reps):
        idx = np.sort(rng.choice(n, int(0.8 * n), replace=False))
        lab = recluster(S, idx, k, gamma, r)
        reruns.append((idx, lab))
        res.append(ari(full[idx], lab))
        for c, j in best_jaccard(full[idx], lab).items():
            if c in cw:
                cw[c].append(j)
    seeds = [leiden(g, gamma, s) for s in range(5)]
    s, sse = mean_se(res)
    h: float | None
    hse: float | None
    if hold:
        h, hse = mean_se(hold)
        st, st_se = (h + s) / 2, 0.5 * float(np.hypot(hse, sse))
    else:
        # Every holdout cutoff was skipped: stability falls back to resampling alone, rather than becoming NaN.
        h, hse, st, st_se = None, None, s, sse
    cw = {int(c): float(np.mean(v)) for c, v in cw.items() if v}
    return {
        "target": target,
        "clusters": got,
        "gamma": float(gamma),
        "labels": full.tolist(),
        "holdout_ari": h,
        "holdout_se": hse,
        "resample_ari": s,
        "resample_se": sse,
        "stability": st,
        "stability_se": st_se,
        "seed_ari": float(np.mean([ari(a, b) for a, b in combinations(seeds, 2)])),
        "clusterwise": cw,
        "median_clusterwise": float(np.median(list(cw.values()))) if cw else 0.0,
        "reruns": reruns,  # the resampling reruns, for scoring sub-clusters; not written out
    }


# --- choices --------------------------------------------------------------------------------------


def reaches(lv: dict[str, Any], tau: float) -> bool:
    """Whether a level's stability reaches tau: within one standard error of it, or above (docs/process.md)."""
    return bool(lv["stability"] + (lv.get("stability_se") or 0.0) >= tau)


def stab(lv: dict[str, Any]) -> str:
    """A level's stability as printed: three decimals and its standard error, so that no rounding meets tau."""
    return f"{lv['stability']:.3f} ± {lv.get('stability_se') or 0.0:.3f}"


def curve_text(curve: list[dict[str, Any]], tau: float) -> str:
    """A stability curve on one line, `clusters:stability±se`, with `*` on each level that reaches tau."""
    return " ".join(
        f"{lv['clusters']}:{lv['stability']:.3f}±{lv.get('stability_se') or 0.0:.3f}{'*' if reaches(lv, tau) else ''}"
        for lv in curve
    )


def choose_level(levels: list[dict[str, Any]], tau: float) -> tuple[int, str]:
    """The finest level whose stability reaches tau, even if a coarser level dips below it (docs/process.md).

    A level reaches tau when its stability is within one standard error of it, or above.
    """
    ok = [j for j, lv in enumerate(levels) if reaches(lv, tau)]
    if not ok:
        return 0, f"no level reaches stability {tau}, within one standard error; coarsest level used"
    j = max(ok, key=lambda j: levels[j]["clusters"])
    after = f"; next level {levels[j + 1]['clusters']} clusters at {stab(levels[j + 1])}" if j + 1 < len(levels) else ""
    return j, f"finest level with stability reaching {tau}, within one standard error: {stab(levels[j])}{after}"


def stablest(curve: list[dict[str, Any]]) -> int:
    """The index of the most stable level; of two equally stable levels, the finer."""
    return max(range(len(curve)), key=lambda j: (curve[j]["stability"], curve[j]["clusters"]))


def mid_percentile(x: NDArray[np.float64]) -> NDArray[np.float64]:
    """Each value's percentile within x, strictly between 0 and 1; tied values share the middle of their ranks."""
    _, inv, counts = np.unique(x, return_inverse=True, return_counts=True)
    below = np.concatenate([[0], np.cumsum(counts)[:-1]])
    return (below[inv] + counts[inv] / 2) / len(x)


def age_cohorts(recs: list[dict[str, Any]], size: int) -> list[NDArray[np.intp]]:
    """Per paper, the indices of its age cohort.

    Per paper, its age cohort: the `size` papers nearest to it by publication date (itself included), widened to
    take in every paper tied with the last. The date is the record's, or else mid-year of its year. An undated paper,
    and every paper of a pool no larger than `size`, has the whole pool as its cohort.
    """
    n = len(recs)
    day = [
        date.fromisoformat(r["date"]).toordinal()
        if r.get("date")
        else date(r["year"], 7, 1).toordinal()
        if r.get("year")
        else None
        for r in recs
    ]
    known = np.array([d is not None for d in day])
    days = np.array([d if d is not None else 0 for d in day], dtype=float)
    out: list[NDArray[np.intp]]
    out = []
    for i in range(n):
        if day[i] is None or known.sum() <= size:
            out.append(np.arange(n))
            continue
        gap = np.where(known, np.abs(days - days[i]), np.inf)
        out.append(np.flatnonzero(gap <= np.sort(gap)[size - 1]))
    return out


def fringe_scores(
    T: NDArray[np.float64],
    C: NDArray[np.float64],
    recs: list[dict[str, Any]],
    k: int,
    c: float,
    cohort: int = COHORT,
) -> tuple[NDArray[np.float64], NDArray[np.float64], dict[str, NDArray[np.float64]]]:
    """Per paper: distance to its k nearest neighbours, text and references mixed, ranked within its age cohort, 0 to 1.

    The two distances live on different scales, so each is first put on a common one: its normal score, from its
    percentile in the pool; for references, among the papers that have any. They are then mixed per paper, as in
    `combined`, with weight w = n / (n + c) on references, n being the paper's own number of resolved references. A
    paper with no resolved references is equally far from everything by references alone, for lack of data rather than
    for being overlooked; with w = 0 it is scored by its text. The mix is divided by its spread under the two scores'
    correlation in the pool, so that every paper's mixed score has the same spread whatever its weight. Without that,
    a mix of two partly independent scores is less extreme than either, and papers scored by one alone, those without
    references, would crowd both ends of the ranking.

    Older papers sit further from current work simply because the field moved on, so the mixed score is ranked once,
    within the paper's age cohort (`age_cohorts`): the share of its cohort that it exceeds. Returns that percentile, the
    mixed score (for breaking ties between percentiles), and the nearest-neighbour similarities.
    """
    n = len(recs)
    off = ~np.eye(n, dtype=bool)
    near = {
        name: np.array([np.sort(S[i][off[i]])[-k:].mean() for i in range(n)]) for name, S in (("text", T), ("refs", C))
    }
    normal = np.vectorize(NormalDist().inv_cdf)
    n_refs = np.array([len(r["refs"]) for r in recs], dtype=float)
    has = n_refs > 0
    z_text, z_refs = normal(mid_percentile(1 - near["text"])), np.zeros(n)
    if has.any():
        z_refs[has] = normal(mid_percentile(1 - near["refs"][has]))
    rho = float(np.corrcoef(z_text[has], z_refs[has])[0, 1]) if has.sum() > 2 else 0.0
    rho = 0.0 if np.isnan(rho) else rho
    w = n_refs / (n_refs + c)
    mixed = (w * z_refs + (1 - w) * z_text) / np.sqrt(np.maximum(w**2 + (1 - w) ** 2 + 2 * w * (1 - w) * rho, 1e-9))
    score = np.array([(mixed[co] < mixed[i]).mean() for i, co in enumerate(age_cohorts(recs, cohort))])
    return score, mixed, near


def exchange_rates(
    S: NDArray[np.float64], full: NDArray[np.int64], k: int, gamma: float, reps: int, rng: np.random.Generator
) -> dict[tuple[int, int], float]:
    """For each pair of clusters, how often papers of one are grouped with papers of the other in reruns on 80%."""
    n, cl = len(S), np.unique(full)
    hits: dict[tuple[int, int], list[float]]
    hits = {(a, b): [] for a in cl for b in cl if a < b}
    for r in range(reps):
        idx = np.sort(rng.choice(n, int(0.8 * n), replace=False))
        lab, f = recluster(S, idx, k, gamma, r), full[idx]
        for (a, b), hit in hits.items():
            A, B = lab[f == a], lab[f == b]
            if len(A) and len(B):
                hit.append(float((A[:, None] == B[None, :]).mean()))
    return {key: float(np.mean(v)) for key, v in hits.items() if v}


def diagnose(
    curve: list[dict[str, Any]],
    null_curve: list[dict[str, float]],
    chosen: dict[str, Any],
    clusters: list[dict[str, Any]],
    exchange: dict[tuple[int, int], float],
    tau: float,
    recs: list[dict[str, Any]],
    rename: dict[int, str],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, float]]:
    """The cases in docs/process.md, "When stability fails", each with its action; and the plain notes.

    Diagnostics, each with an action: `no structure`, `no stable level`, `thin cluster`, `clusters trade papers`.
    Notes, plain text that drives no action: a broad scope (only the coarsest level reaches tau, very stably), and an
    unstable cluster that is neither thin nor trading papers.
    """
    out: list[dict[str, Any]]
    notes: list[dict[str, Any]]
    out, notes = [], []
    excess = [lv["stability"] - nl["stability"] for lv, nl in zip(curve, null_curve, strict=False)]
    thin_share = float(np.mean([len(r["refs"]) < THIN_REFS for r in recs]))
    if max(excess) < NO_STRUCTURE:
        out.append(
            {
                "case": "no structure",
                "detail": f"real stability exceeds random by at most {max(excess):.2f}",
                "action": "use very few clusters, possibly one, and halt for review (H4)",
            }
        )
    passing = [lv for lv in curve if reaches(lv, tau)]
    if not passing:
        out.append(
            {
                "case": "no stable level",
                "detail": f"no level reaches {tau}, within one standard error; {thin_share:.0%} of papers have fewer "
                f"than {THIN_REFS} references",
                "action": "expand the thinnest regions (step 2) and rerun; if still unstable, take the coarsest level "
                "and halt for review (H5), so that the user chooses with the slider",
            }
        )
    elif passing == [curve[0]] and curve[0]["stability"] >= BROAD:
        # Not a failure: the pool divides into a few clearly separate areas. Noted, and the pass continues.
        notes.append(
            {
                "clusters": [],
                "text": f"Broad scope: only the coarsest level ({curve[0]['clusters']} clusters, "
                f"stability {stab(curve[0])}) reaches {tau}. The clusters are "
                "real; say so in the Clustering rationale and continue.",
            }
        )
    by_id = {c["id"]: c for c in clusters}
    unstable = {c["id"] for c in clusters if c["stability"] is not None and c["stability"] < UNSTABLE}
    # A thin cluster that dissolves is absorbed by its neighbours, so its exchange with them is a symptom of being
    # thin, not an open boundary. Thin clusters are diagnosed first and kept out of the trading pairs. A cluster too
    # small for a clusterwise score (fewer than MIN_CLUSTER papers) is thin on its size alone.
    tiny = {c["id"] for c in clusters if c["stability"] is None}
    thin = {cid for cid in unstable if by_id[cid]["size"] < SMALL} | tiny
    rates = {(rename[a], rename[b]): x for (a, b), x in exchange.items()}
    for cid in sorted(thin):
        c = by_id[cid]
        into = sorted(((x, b if a == cid else a) for (a, b), x in rates.items() if cid in (a, b)), reverse=True)[:2]
        score = (
            f"stability {c['stability']:.2f}"
            if c["stability"] is not None
            else f"no stability score (fewer than {MIN_CLUSTER} papers)"
        )
        out.append(
            {
                "case": "thin cluster",
                "clusters": [cid],
                "detail": f"{cid}: {c['size']} papers, {score}"
                + ("; absorbed mostly by " + ", ".join(f"{o} ({x:.0%})" for x, o in into) if into else ""),
                "action": "expand this region in a targeted way (step 2) and rerun",
            }
        )
    trading: set[str]
    trading = set()
    for (a, b), x in sorted(rates.items(), key=lambda kv: -kv[1]):
        if x >= EXCHANGE and {a, b} <= unstable - thin:
            trading |= {a, b}
            out.append(
                {
                    "case": "clusters trade papers",
                    "clusters": [a, b],
                    "detail": f"{a} ({by_id[a]['stability']:.2f}) and {b} ({by_id[b]['stability']:.2f}) are grouped "
                    f"together in {x:.0%} of rerun pairs",
                    "action": "keep both; treat the boundary as open, require a bridge paper between them, and note "
                    "the tension for the Landscape",
                }
            )
    for cid in sorted(unstable - thin - trading):
        c = by_id[cid]
        notes.append(
            {
                "clusters": [cid],
                "text": f"{cid} is unstable ({c['size']} papers, stability "
                f"{c['stability']:.2f}, below {UNSTABLE}), but neither thin nor "
                "trading papers; it does not halt the pass.",
            }
        )
    return (
        out,
        notes,
        {
            "max_null_excess": float(max(excess)),
            "chosen_null_excess": float(excess[curve.index(chosen)]),
            "thin_reference_share": thin_share,
        },
    )


def named_computed(topic: str) -> set[str]:
    """The computed ids the survey's Clusters table names (its `computed` column)."""
    secs = sections((ROOT / "surveys" / f"{topic}.md").read_text())
    return {
        c[h.index("computed")]
        for h, c, _, _ in table_rows(secs.get("Clusters", ""))
        if h and h[0] == "id" and "computed" in h and c[h.index("computed")]
    }


def steer(
    argv: list[str],
    topic: str,
    levels: list[int],
    li: int,
    rule: str,
    reason: str,
    curve: list[dict[str, Any]],
    tau: float,
) -> tuple[int, str, str]:
    """Apply --level, or else the input's granularity steering, to the level the rule chose.

    `coarser` and `finer` move one level from the rule's choice; `stablest` takes the most stable level; a number takes
    that level. Each is a principle, applied afresh to every curve (docs/process.md, "Choosing the level").
    """
    how = opt(argv, "--level", None, str)
    source = "user override" if how else "granularity steering"
    if how is None:
        how = ((read_input(topic)[1] or {}).get("granularity") or "").replace("`", "").strip() or None
    if how is None:
        return li, rule, reason
    if how == "coarser":
        new = max(li - 1, 0)
    elif how == "stablest":
        new = stablest(curve)
    elif how == "finer":
        new = min(li + 1, len(levels) - 1)
    elif how.isdigit() and int(how) in levels:
        new = levels.index(int(how))
    elif how.isdigit() and int(how) in [lv["clusters"] for lv in curve]:
        # The viewer's slider shows the number of clusters each level reached, which can differ from its target.
        new = [lv["clusters"] for lv in curve].index(int(how))
    else:
        msg = (
            f"--level or granularity must be coarser, finer, stablest, or one of this pool's levels: targets {levels}, "
            f"reached {[lv['clusters'] for lv in curve]}; not {how!r}"
        )
        if source == "user override":
            usage(msg)  # a bad --level is a usage error; a bad granularity in the input is not
        sys.exit(msg)
    flag = "" if reaches(curve[new], tau) else f"; below tau ({stab(curve[new])})"
    if flag:
        print(
            f"WARNING: the steered level, {curve[new]['clusters']} clusters, has stability {stab(curve[new])}, below "
            "tau by more than one standard error"
        )
    return (
        new,
        f"{rule}, moved by {source} ({how})",
        (f"{reason}; moved by {source} ({how}) to {curve[new]['clusters']} clusters{flag}"),
    )


def clustering_line(
    chosen: dict[str, Any],
    rule: str,
    curve: list[dict[str, Any]],
    li: int,
    sensitivity: dict[str, int],
    tau: float,
    k: int,
    c: float,
    cutoffs: list[str],
    diagnostics: list[dict[str, Any]],
    override: str = "none",
) -> str:
    """The retrieval log's Clustering line, in the form docs/formats.md gives."""
    nxt = (
        f"; next finer level {curve[li + 1]['clusters']} clusters at {stab(curve[li + 1])}"
        if li + 1 < len(curve)
        else "; no finer level"
    )
    lo, hi = sensitivity[f"{tau - 0.05:.2f}"], sensitivity[f"{tau + 0.05:.2f}"]
    diag = "; ".join(f"{d['case']}: {d['detail']} -> <action taken>" for d in diagnostics) or "none"
    cuts = ", ".join(cutoffs) if cutoffs else "none (all skipped; stability from resampling only)"
    return (
        f"- **Clustering:** measure {MEASURE}; level {chosen['clusters']} clusters by rule {rule}, "
        f"stability {stab(chosen)}{nxt}; τ ± 0.05 would give {lo} | {hi} clusters; "
        f"grid {[lv['clusters'] for lv in curve]}; τ={tau}, k={k}, c={c:g}; holdout cutoffs {cuts}; "
        f"diagnostics: {diag}; manual overrides: {override}"
    )


def decision_in_use(topic: str) -> str | None:
    """The rule of the clustering in use, if a user's --level chose its level; else None.

    The clustering in use is the one the Clusters table names: the baseline of a rerun not yet remapped, else the last.
    """
    out = topic_dir(topic) / "clusters.json"
    if not (out.exists() and named_computed(topic)):
        return None
    prev = json.loads(out.read_text())
    named = prev["previous"] if prev.get("previous") and not prev["previous"].get("remapped") else prev
    rule = named.get("rule") or ""
    return rule if "user override" in rule else None


def principle_moved(in_use: dict[str, Any], level: int, how: str | None) -> bool:
    """Whether the --level principle that chose the level in use, re-applied, now chooses another level (H5)."""
    was = in_use.get("level")
    return (
        was is not None and level != was and how is not None and f"user override ({how})" in (in_use.get("rule") or "")
    )


def level_lines(
    prev: dict[str, Any], level: int, rule: str, curve: list[dict[str, Any]], tau: float, how: str | None
) -> list[str]:
    """The printed comparison of this run's level with the level in use, the one the Clusters table names.

    Every rerun chooses its level afresh from its own curve (docs/process.md, "Choosing the level"). A level the user
    chose is re-applied as a principle, with --level; when the same principle now picks another level than the one in
    use, the user decides again (H5), shown both curves. A new --level is a new decision, and halts nothing.
    """
    was, was_rule, was_curve = prev.get("level"), prev.get("rule") or "", prev.get("curve")
    if was is None:
        return []  # a clusters.json written before the level was recorded
    out = [f"\nlevel in use: {was} clusters, by rule {was_rule}; this run: {level} clusters, by rule {rule}"]
    if level == was:
        return out
    if was_curve:
        out.append(f"  curve in use:  {curve_text(was_curve, tau)}")
    out.append(f"  curve now:     {curve_text(curve, tau)}")
    if principle_moved(prev, level, how):
        out.append(
            f"HALT: H5 — the user's level decision, re-applied as --level {how}, now chooses {level} clusters, not "
            f"the {was} in use; show the user both curves"
        )
    elif how is None:
        out.append(f"the level changed with the curve, from {was} to {level} clusters; remap carries the names over")
    return out


def match_lines(prev: dict[str, Any]) -> list[str]:  # noqa: C901
    """The printed lines of a match to the previous clustering.

    The printout of a match to the previous clustering: each new cluster and where it came from, then every change
    in one line: splits, parts split off, merges, absorptions, new and reshuffled clusters, and vanished ones.
    """

    def num(key: str) -> tuple[int, str]:
        return (int(key[1:]), key) if key[1:].isdigit() else (1 << 30, key)

    def names(xs: Iterable[str]) -> str:
        return ", ".join(sorted(xs, key=num))

    old, new = prev["old"], prev["new"]
    lines = [
        f"  {b}: {x['case']}" + (f" from {names(x['from'])}" if x.get("from") else "") + f" ({x['share']:.0%})"
        for b, x in sorted(new.items(), key=lambda kv: num(kv[0]))
    ]
    changes: list[str]
    changes = []
    for a, x in sorted(old.items(), key=lambda kv: num(kv[0])):
        if x["case"] == "split":
            changes.append(f"{a} split into {names(x['to'])}")
        elif x["case"] == "absorbed":
            changes.append(f"{a} absorbed into {x['to'][0]}")
        elif x["case"] == "vanished":
            changes.append(f"{a} vanished")
    for b, x in sorted(new.items(), key=lambda kv: num(kv[0])):
        if x["case"] == "merged":
            changes.append(f"{names(x['from'])} merged into {b}")
        elif x["case"] == "new":
            changes.append(f"{b} new ({x['fresh']:.0%} of its papers new)")
        elif x["case"] == "reshuffled":
            changes.append(f"{b} reshuffled from several clusters")
        elif x["case"] == "split" and old[x["from"][0]]["case"] != "split":
            # A part split off an old cluster that matched, merged or was absorbed elsewhere (E159).
            a = x["from"][0]
            rest = f"{old[a]['case']} {names(old[a]['to'])}" if old[a]["to"] else old[a]["case"]
            changes.append(f"{b} split off {a} ({rest})")
    frags = prev.get("fragments") or {}
    if frags.get("old") or frags.get("new"):
        changes.append(
            f"fragments under {MIN_CLUSTER} papers, not matched: {frags.get('old', 0)} old, {frags.get('new', 0)} new"
        )
    lines.append("  changes: " + ("; ".join(changes) if changes else "none; every cluster matched"))
    return lines


def month_back(d: date, months: int) -> str:
    """The ISO date `months` months before d, on the same day of the month, capped at the 28th."""
    y, m = d.year, d.month - months
    while m <= 0:
        y, m = y - 1, m + 12
    return date(y, m, min(d.day, 28)).isoformat()


# The holdout date of a paper with neither a date nor a year: later than any cutoff, so every holdout leaves it out.
# Never a date to count the cutoffs back from (`newest`).
UNDATED = "9999-12-31"


def paper_dates(recs: list[dict[str, Any]]) -> NDArray[np.str_]:
    """Each paper's date for the time holdout, as an ISO string.

    A paper with a year but no date counts from the middle of its year. One with neither is UNDATED: nothing shows it
    existed months ago, so no holdout keeps it.
    """
    return np.array([r.get("date") or (f"{r['year']}-07-01" if r.get("year") else UNDATED) for r in recs])


def newest(recs: list[dict[str, Any]]) -> date | None:
    """The newest real publication date among the records, or None if none has one; a year alone never counts."""
    real = [r["date"] for r in recs if r.get("date")]
    return date.fromisoformat(max(real)) if real else None


def holdout_cutoffs(recs: list[dict[str, Any]], dates: NDArray[np.str_]) -> list[str]:
    """The cutoffs HOLDOUT_MONTHS back from the records' newest real date that keep MIN_HOLDOUT_SHARE of them.

    `dates` is `paper_dates(recs)`. With no real date among the records there is nothing to count back from, and no
    cutoff.
    """
    latest = newest(recs)
    if latest is None:
        return []
    return [cut for cut in (month_back(latest, m) for m in HOLDOUT_MONTHS) if (dates < cut).mean() >= MIN_HOLDOUT_SHARE]


# --- main -----------------------------------------------------------------------------------------


def main(argv: list[str]) -> None:  # noqa: C901
    """Cluster the topic's pool, print the report and the log line, and write graphs/<topic>/clusters.json."""
    if not argv or argv[0].startswith("-"):
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    topic = argv[0]
    for gone in ("--rule",):
        if gone in argv:
            usage(f"{gone} was removed; the level is always the finest reaching --tau")
    k, c, reps = opt(argv, "--k", K, int), opt(argv, "--c", C_REFS, float), opt(argv, "--reps", REPS, int)
    tau, n_nulls = opt(argv, "--tau", TAU, float), opt(argv, "--nulls", NULLS, int)
    if n_nulls < 1:
        usage("--nulls must be at least 1; the null draw is the `no structure` guard")
    decided = decision_in_use(topic)
    if decided and "--level" not in argv:
        usage(
            f"the level in use was the user's decision ({decided}): rerun with --level and the principle the log "
            'records for it, so that it is re-applied to the new curve (docs/process.md, "Choosing the level"); a '
            "different --level is a new decision, the user's to make"
        )
    papers = parse(topic)[4]
    sidecar = json.loads((topic_dir(topic) / "pool.json").read_text())
    cache = sidecar["papers"]
    ids = sorted(a for a in papers if a in cache and cache[a]["embedding"])
    skipped = sorted(set(papers) - set(ids))
    recs = [cache[a] for a in ids]
    n = len(ids)
    levels = [L for L in opt(argv, "--levels", LEVELS, lambda s: [int(x) for x in s.split(",")]) if L <= n // 4]
    if not levels:
        print(
            f"STOP: H8 — {n} papers with an embedding ({len(skipped)} without); no level of the grid fits a pool this "
            'small, since levels above a quarter of the pool are dropped (docs/process.md, "When a pass ends")'
        )
        sys.exit(1)

    by_s2 = {r["s2"]: i for i, r in enumerate(recs)}
    edges = sorted(
        {tuple(sorted((i, by_s2[x]))) for i, r in enumerate(recs) for x in r["refs"] if x in by_s2 and by_s2[x] != i}
    )
    dates = paper_dates(recs)
    cutoffs = holdout_cutoffs(recs, dates)

    T, C = text_sim(recs), refs_sim(recs)
    S = combined_sim(T, C, recs, c)
    print(
        f"{topic}: {n} papers ({len(skipped)} without data), {len(edges)} citation links; levels {levels}; "
        f"measure {MEASURE}, tau={tau}, k={k}, c={c}; holdout cutoffs {cutoffs}"
    )
    if newest(recs) is None:
        print(
            "NOTE: no pool paper has a publication date, so there is no holdout cutoff: stability is the resampling "
            "score alone"
        )
    elif not cutoffs:
        print(
            f"NOTE: every holdout cutoff ({', '.join(f'{m} months' for m in HOLDOUT_MONTHS)} back) leaves less than "
            f"{MIN_HOLDOUT_SHARE:.0%} of the pool, so all are skipped: stability is the resampling score alone"
        )

    rng = np.random.default_rng(0)  # one stream across the levels, so the resamples match earlier runs of this method
    curve = [level_stats(S, k, L, cutoffs, dates, reps, rng, subset_sim(T, C, recs, c)) for L in levels]
    print(f"  {MEASURE:9}" + curve_text(curve, tau) + f"   (* reaches τ {tau}, within one standard error)")

    # The null curve: the same pipeline on structure-free data, for the `no structure` guard only.
    draws: list[tuple[NDArray[np.float64], Callable[[NDArray[np.intp]], NDArray[np.float64]]]]
    draws = []
    for d in range(n_nulls):
        rng = np.random.default_rng(1000 + d)
        Tn, Cn = null_text(recs, rng), null_refs(recs, rng)
        draws.append((combined_sim(Tn, Cn, recs, c), subset_sim(Tn, Cn, recs, c)))
    null_curve: list[dict[str, float]]
    null_curve = []
    for L in levels:
        runs = [level_stats(dr, k, L, cutoffs, dates, reps, np.random.default_rng(0), sub) for dr, sub in draws]
        null_curve.append(
            {
                "clusters": float(np.mean([r["clusters"] for r in runs])),
                "stability": float(np.mean([r["stability"] for r in runs])),
                "stability_se": float(np.sqrt(sum(r["stability_se"] ** 2 for r in runs)) / len(runs)),
            }
        )
    print("  null     " + " ".join(f"{lv['clusters']:>5.1f}:{lv['stability']:.2f}" for lv in null_curve))

    li_tau, tau_reason = choose_level(curve, tau)
    li, rule, level_reason = steer(argv, topic, levels, li_tau, "tau", tau_reason, curve, tau)
    sensitivity = {f"{x:.2f}": curve[choose_level(curve, x)[0]]["clusters"] for x in (tau - 0.05, tau, tau + 0.05)}
    chosen = curve[li]
    labels = np.array(chosen["labels"])

    # Renumber clusters by size, largest first, as c1, c2, ...
    order = [int(x) for x in np.argsort(-np.bincount(labels), kind="stable")]
    rename = {old: f"c{i + 1}" for i, old in enumerate(order)}
    # In-degree within the pool: how many pool papers cite each paper. `edges` above is undirected, for cohesion.
    indeg = np.bincount(
        [by_s2[x] for i, r in enumerate(recs) for x in set(r["refs"]) if x in by_s2 and by_s2[x] != i], minlength=n
    )
    finer = curve[li + 1] if li + 1 < len(levels) else None
    clusters: list[dict[str, Any]]
    sub: list[dict[str, Any]]
    clusters = []
    for old in order:
        members = np.flatnonzero(labels == old)
        top = sorted(members, key=lambda i: -indeg[i])[:8]
        sub = []
        if finer:
            # Leiden levels are not nested: a finer cluster can straddle several clusters of this level. Each part
            # (finer cluster ∩ this cluster) is scored on its own papers, against the finer level's reruns.
            fl = np.array(finer["labels"])
            for f in np.unique(fl[members]):
                part = members[fl[members] == f]
                if len(part) >= MIN_CLUSTER:
                    sub.append(
                        {
                            "size": len(part),
                            "stability": part_score(part, finer["reruns"]),
                            "members": [ids[i] for i in part],
                        }
                    )
            sub.sort(key=lambda s: -s["size"])
        divided = sum(1 for s in sub if (s["stability"] or 0) >= SUBCLUSTER_SCORE) >= 2
        clusters.append(
            {
                "id": rename[old],
                "size": len(members),
                "stability": chosen["clusterwise"].get(old),
                "members": [ids[i] for i in members],
                "top": [[ids[i], papers[ids[i]]["title"]] for i in top],
                "subclusters": sub,
                "divided": divided,
            }
        )

    def by_size(lab: ArrayLike) -> list[str]:
        lab = np.asarray(lab)
        order = [int(x) for x in np.argsort(-np.bincount(lab), kind="stable")]
        names = {old: f"c{i + 1}" for i, old in enumerate(order)}
        return [names[int(x)] for x in lab]

    slider = [
        {
            "clusters": lv["clusters"],
            "stability": lv["stability"],
            "null_stability": nl["stability"],
            "labels": by_size(lv["labels"]),
        }
        for lv, nl in zip(curve, null_curve, strict=False)
    ]
    g_knn = knn_graph(S, k)
    knn = [[ids[e.source], ids[e.target], round(w, 3)] for e, w in zip(g_knn.es, g_knn.es["weight"], strict=False)]

    score, mixed, near = fringe_scores(T, C, recs, k, c, COHORT)
    # Percentiles within a cohort of about COHORT papers tie often, so ties are broken by the mixed score itself.
    fringe = [
        {
            "id": ids[i],
            "score": round(float(score[i]), 3),
            "nn_text": round(float(near["text"][i]), 3),
            "nn_refs": round(float(near["refs"][i]), 3),
            "refs": len(recs[i]["refs"]),
            "year": recs[i].get("year"),
            "cluster": rename[int(labels[i])],
        }
        for i in sorted(range(n), key=lambda i: (-score[i], -mixed[i]))
    ]

    assignment = {ids[i]: rename[int(labels[i])] for i in range(n)}
    survey_labels = [papers[a].get("cluster") or "" for a in ids]
    exchange = exchange_rates(S, labels, k, chosen["gamma"], reps, np.random.default_rng(1))
    diagnostics, notes, health = diagnose(curve, null_curve, chosen, clusters, exchange, tau, recs, rename)

    report: dict[str, Any]
    report = {
        "generated": time.strftime("%Y-%m-%d"),
        "pool_fetched": sorted({r.get("fetched") or sidecar.get("fetched") for r in recs} - {None}),
        "params": {
            "k": k,
            "c": c,
            "reps": reps,
            "nulls": n_nulls,
            "levels": levels,
            "cutoffs": cutoffs,
            "tau": tau,
            "subcluster_score": SUBCLUSTER_SCORE,
            "fringe_cohort": COHORT,
            "defaults": {"k": K, "c": C_REFS, "reps": REPS, "nulls": NULLS, "tau": TAU, "levels": LEVELS},
            "seeds": SEEDS,
            "versions": {"python": platform.python_version(), **{p: version(p) for p in PACKAGES}},
        },
        "measure": MEASURE,
        "stability_from": "holdout and resampling" if cutoffs else "resampling only",
        "rule": rule,
        "level": chosen["clusters"],
        "level_reason": level_reason,
        "tau_sensitivity": sensitivity,
        "null_curves": {MEASURE: null_curve},
        "slider": slider,
        "knn": knn,
        "fringe": fringe,
        "diagnostics": diagnostics,
        "notes": notes,
        "health": health,
        "cohesion": cohesion(labels, T, C, edges),
        "ami_vs_survey_clusters": float(ami(survey_labels, labels)),
        "curves": {MEASURE: [{x: lv[x] for x in lv if x not in ("labels", "clusterwise", "reruns")} for lv in curve]},
        "ids": ids,
        "assignment": assignment,
        "clusters": clusters,
        "skipped": skipped,
    }
    out = topic_dir(topic) / "clusters.json"
    if out.exists() and named_computed(topic):
        # The Clusters table names the clustering its `computed` ids refer to. Match the new clustering to that one, so
        # that deeper_research/assign.py remap can carry the names over. If the clustering has been rerun since without
        # a remap (a --level rerun), the named one is the baseline stored by that run. With no names yet, as on a first
        # pass, there is nothing to carry, and no matching is recorded.
        # local: import cycle with match, which imports this module at its top
        from deeper_research.match import match  # noqa: PLC0415

        prev = json.loads(out.read_text())
        if prev.get("previous") and not prev["previous"].get("remapped"):
            named = prev["previous"]
            base, when = named["assignment"], named["generated"]
            in_use = {k: named.get(k) for k in ("level", "rule", "curve")}
        else:
            base, when = dict(prev.get("assignment", {})), prev.get("generated")
            base.update({p: x["cluster"] for p, x in prev.get("late", {}).items()})
            # Papers that left the pool since (deeper_research/assign.py remove and merge) are not matched.
            base = {p: x for p, x in base.items() if p not in prev.get("removed", {})}
            in_use = {
                "level": prev.get("level"),
                "rule": prev.get("rule"),
                "curve": prev.get("curves", {}).get(MEASURE),
            }
        m_old, m_new, frags = match(base, assignment)
        how = opt(argv, "--level", None, str)
        if principle_moved(in_use, chosen["clusters"], how):
            diagnostics.append(
                {
                    "case": "level decision moved",
                    "detail": f"the user's level decision, re-applied as --level {how}, now chooses "
                    f"{chosen['clusters']} clusters, not the {in_use['level']} in use",
                    "action": "halt for review (H5), showing the user both curves",
                }
            )
        report["previous"] = {
            "generated": when,
            "assignment": base,
            "old": m_old,
            "new": m_new,
            "fragments": frags,
            **in_use,
        }
    out.write_text(json.dumps(report, indent=1))

    print(f"\nlevel: {chosen['clusters']} clusters ({level_reason})")
    print("tau sensitivity: " + ", ".join(f"{a} -> {b} clusters" for a, b in sensitivity.items()))
    print(
        "cohesion: "
        + ", ".join(f"{a} {b:.3f}" for a, b in report["cohesion"].items() if b is not None)
        + f"; AMI vs survey clusters {report['ami_vs_survey_clusters']:.3f}"
    )
    for cl in clusters:
        st = f"{cl['stability']:.2f}" if cl["stability"] is not None else "n/a"
        print(
            f"  {cl['id']:>4} {cl['size']:>3} papers, stability {st}, {len(cl['subclusters'])} sub-clusters"
            + (" (divided)" if cl["divided"] else "")
            + f"; e.g. {cl['top'][0][1][:70]}"
        )
    print(
        f"\nstability diagnostics (excess over random: {health['chosen_null_excess']:.2f} at the chosen level, "
        f"{health['max_null_excess']:.2f} at most; {health['thin_reference_share']:.0%} of papers with few references):"
    )
    for dg in diagnostics or [
        {"case": "none", "detail": 'no case of docs/process.md, "When stability fails", applies', "action": "proceed"}
    ]:
        print(f"  {dg['case']}: {dg['detail']}\n      -> {dg['action']}")
    if notes:
        print("notes (no action; mention them in the Clustering rationale):")
        for x in notes:
            print(f"  {x['text']}")
    print("\nhighest fringe scores (distance to nearest neighbours, ranked within age cohort):")
    for f in fringe[:8]:
        print(
            f"  {f['score']:.2f}  {f['year']}  {f['cluster']:>4}  {f['refs']:>3} refs  {papers[f['id']]['title'][:72]}"
        )
    print("\nlog line (replace the computed ids c1, c2, ... with the Clusters table's ids, and each <action taken>):")
    override = f"level {opt(argv, '--level', None, str)} (--level)" if "--level" in argv else "none"
    print(clustering_line(chosen, rule, curve, li, sensitivity, tau, k, c, cutoffs, diagnostics, override))
    if "previous" in report:
        print(f"\nmatched to the previous clustering ({report['previous']['generated']}; deeper_research/match.py):")
        print("\n".join(match_lines(report["previous"])))
        print(f"  carry the names over with `uv run python -m deeper_research.assign remap {topic}`")
        print("\n".join(level_lines(report["previous"], chosen["clusters"], rule, curve, tau, how)))
    print(f"\nwrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main(sys.argv[1:])
