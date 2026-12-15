# Roadmap: open items

Everything in this file is open: decisions still to take, fixes, known gaps, proposals, and parameters to recalibrate.
None of it is spec; do not follow an item in a pass until it is moved into the relevant `docs/` file. Each item carries
the context it needs, and only that. When an item is done, adopted into the spec, or dropped, delete it; git history
keeps the record, including the findings and decisions that were once kept here.

## Next: the `reasoning` confirmation run

The simulation audit (`docs/audits.md`) runs a narrow topic, iterated segment by segment, then `reasoning` as a
confirmation run, then a wide topic. The narrow topic, `model-collapse`, is done
(`.audits/2026-10-12-sim/model-collapse/simulation.md`, read first): every segment converged, and a whole pass with no
steering ended `finished (F1)` on 2026-12-11. Its costs and rates are in `docs/experiments.md`. The legacy survey is
`reasoning-legacy`.

Before the run:

- `A new input` — the user and the main session draft a new `inputs/reasoning.md` together, in its own PR. The current
    one frames the field "as of 2024/2025", and a blind run follows its input as written. `reasoning-legacy` stays out
    of its `Context` (the user's decision, 2026-12-14), so that the run stays blind and the comparison below means
    something.
- `Measuring reproduction` — `docs/audits.md` ("Topics") says a confirmation run on a topic with an earlier survey
    "measures which of that survey's claims the coreset reproduces", but no procedure says how: which claims count (the
    legacy output's sentences, or its rows' cells), who judges a match, and whether a claim the new pool cannot reach
    counts as missed. The user's to settle, before the run's `coverage` segment, so the reading is not fitted to the
    result.
- `Snapshot release pinned` — launch only once the s2-snapshot update in progress has finished, and record the
    preflight's release line. A pass whose calls span two releases cannot be reproduced.

During the run, measure: pool size against coreset size, per cluster and in total; tokens per dispatch; every gate
failure and halt, and what resolved it; every place the main session or an agent improvised, each a spec bug. Watch in
particular:

- `Targeted expansion on no stable level` (`model-collapse` simulation, `segments/clusters.md`, `E77`, `E83`) — the spec
    expands "the two smallest clusters at the level chosen", a first guess. On `model-collapse`, two expansions screened
    255 rows, added 3 papers, and stability did not rise; 18–19% of papers had fewer than 10 references, the other cause
    the spec names. If it recurs, revisit the rule: expand only clusters below a size, or fetch more references for the
    papers that have few.

After the run:

- `Pool recall` — count the outside papers cited by at least k pool papers (the `co-cited` route's ranking under "Pool
    recall" below, from `pool.json`, no fetching), and decide on the new routes from that.
- `Recursive clustering` — its real test is a fresh pool ("Recursive clustering with a shakedown" below).

## Small fixes

- `Viewer labels` — on the citation map, the large group labels overlap nodes where the map is dense.
- `verification.md formatting` — `docs/verification.md` is excluded from the `mdformat` hook
    (`.pre-commit-config.yaml`), because `mdformat-mkdocs` 5.2.0 refuses its "What verify means" list: steps 1–3, two
    paragraphs, then a list that restarts at 4. Reword it as one list (the two paragraphs indented under step 3, or
    turned into steps), and drop the exclusion.

## Known gaps, not yet built

### Test coverage

The template's coverage gate is 80 %; `pyproject.toml` sets `fail_under = 68`, the coverage measured on 2026-12-14
(subprocess runs included, through `patch = ["subprocess"]`), raised from 49 by the user's decision that day. `net`,
`gates`, `asta_config`, `expand`, `guard`, `pool`, `screen`, `sheets` and `check` are at 85 % or above; `recursive` has
no tests (0 %), and `graph` (24 %), `match` (35 %), `cluster` (42 %) and `bib` (50 %) are the thinnest. Raise
`fail_under` again as tests are added. Add tests with the network calls faked, as `test_behaviour.py` does for `expand`
and `fringe`.

### Function complexity

35 functions carry `# noqa: C901` (ruff's complexity limit of 10), left as they were when the repo moved onto the
template rather than refactored, to keep behaviour identical: `grep -rn "noqa: C901" deeper_research tests` lists them.
Most are the checks in `check.py` and `gates.py` and the scripts' `main` functions. Split one when it is next changed
for another reason, with the gate suites as the safety net.

### Theme searches

`deeper_research/expand.py collect` searches each theme on the bulk endpoint, `/paper/search/bulk`: the theme as an
exact phrase in title or abstract, keeping the 50 most-cited matches. Relevance search, `/paper/search`, would find
papers that word a theme differently; an exact phrase finds only papers that use it, and sorting by citations favours
older work.

- `The comparison` — on `model-collapse`'s 13 themes (`segments/pool.md`, iteration 3, "Spot checks") the two endpoints
    shared 0–14 of 50 results per theme. Relevance ranked better (67 of 94 in scope against bulk's 49 of 233), but the
    pass had found its in-scope papers by other routes. Decided by the user, 2026-11-12: keep bulk; repeat the
    comparison on a wide topic before choosing for good.
- `Phrases, not descriptions` — a theme written as a description matches little or nothing: 4 of 9 tried in the iterated
    `pool` runs matched none. Since the Orient brief asks for phrases papers use, every theme of the `model-collapse`
    confirmation run matched papers.
- `Abstracts beyond the chain` — a missing abstract is taken from the arXiv record, else Semantic Scholar's labelled
    `tldr`. Left out, to revisit if the `no abstract` count proves to lose in-scope papers: Crossref's abstracts by DOI,
    and the abstract cut from page 1 of an open-access PDF.

### Matching clusters across passes

Needed once a topic gets a second pass, so that cluster ids and names persist and splits, merges and vanished clusters
are logged. Built: `deeper_research/cluster.py` matches every new clustering to the previous one with `match()` and
prints a `changes:` line, and `deeper_research/assign.py remap` carries names over to matched clusters. Each old cluster
is `matched`, `split`, `merged`, `absorbed` or `vanished`, and each new one `new` or `reshuffled` (rules in the
`deeper_research/match.py` docstring; the 0.5 majority and 3-paper fragment limit are first guesses). A total remap is
affordable: verification belongs to rows, so rows survive, and only names, roles and the Landscape are redone.

What remains:

- `When most clusters fail to match` — report it, and tell the two causes apart by clustering the old papers alone with
    the new pass's settings: agreement with the old pass means the field moved; disagreement means settings or
    instability. The spec has an interim rule (`docs/process.md`, "Matching clusters across passes").
- `Option, untested: seeded clustering` — Leiden accepts an initial partition (`initial_membership`), so a later pass
    could start from the old clusters. It makes matching likelier but biases towards the old structure; if used, run a
    fresh and a seeded clustering, prefer the seeded one only if about as stable, and log the comparison.

Simulated on `reasoning-legacy` (`uv run python -m deeper_research.match simulate reasoning-legacy`), the pool as it
stood 6, 3 and 9 months earlier matched today's clusters with ARI 0.86, 0.68 and 0.39; part of the change came from
settings, part from new papers, and clusters merged, split or were absorbed rather than vanishing. Optimistic, since
retrieval differences between passes are not simulated.

## Outside services

- `Semantic Scholar` — the local snapshot is the route that works: the `model-collapse` confirmation run went step 0
    through `G5` on it with no halt from Semantic Scholar, while the live Graph API had throttled a valid key at
    near-zero traffic (`E60`, `E66`); Semantic Scholar did not answer the user's question about it, and no answer is
    expected. One narrow pass shows the snapshot works end to end, not that its answers equal the live API's: the
    measured differences are in `docs/external_services.md`, "The local snapshot". Open: when they change, update that
    list, with the user's approval of the wording. Fallbacks, untested, if the snapshot ever fails: OpenAlex (coverage
    and rate limits unknown), and arXiv reference parsing (backward references only). Asta is built on Semantic Scholar,
    so it is no independent fallback.
- `Thin Semantic Scholar records` — a record with no date, year or venue cannot be dated by the time holdout. A second
    record of an arXiv paper is now noted by `deeper_research/check.py` and merged by `deeper_research/assign.py merge`
    (2026-12-14). What remains: dating an undated record with no arXiv twin, for instance by a deterministic arXiv
    lookup by title and authors.

## Deferred

### Reusing a previous survey

Needed only by an input that lists a previous survey as `Context`; none does now.

- `How its papers enter the pool` — `CLAUDE.md` says they enter the new pool and are re-clustered from scratch, but no
    procedure says how: added by script, or screened against the new input like any candidate, with rejections recorded.
    Screening is recommended, since the new input may scope the topic differently.
- `Reused rows and the evidence gate` — `CLAUDE.md` lets a verified row be reused without re-verification, but `G4`
    (`g4.evidence`) requires an evidence file of verbatim full-text quotes, which `reasoning-legacy`'s 195 rows lack
    (168 were verified from snippets). Options: re-verify reused rows; accept an evidence file that records the reuse
    (the survey and date it was verified in), listed in a note (recommended); or waive the requirement per row.

### The `G3` judgement audit

A blind agent re-judges every `dissent` row and every `high` cluster's alignment at `G3`, before verification spends
more than half the pass. Piloted on 2026-12-14 (`.audits/2026-10-12-sim/model-collapse/segments/g3-pilot.md`), about 62k
tokens: alignment 4 of 4 agreed, 3 of 3 planted rows caught, no false alarm on 6 real rows; but the checkpoint's one
real error, a dissent row step 5 demoted against the full text, passed from its abstract, and step 5 already checks
every doubted dissent row with the full text. Deferred by the user, 2026-12-15, as an option for a later iteration of
the pipeline. Revisit if a pass's step 5 demotes a dissent row whose fault is plain from its abstract. Adopting it would
take a step-4 row in `docs/process.md`, a brief in `docs/dispatch.md` (its agent writing inside the repo, since the pass
guard refuses writes elsewhere), a log line in `docs/formats.md`, a `deeper_research/audit.py` subcommand and a `G3`
requirement.

## Proposals to discuss

### Token cost

A pass costs real money: $119 for `model-collapse` at list price, most of it in `verification` and `coverage`
(`docs/experiments.md`), and a wider topic costs more. The user's own token-saving layers, `rtk` and `headroom`, are
ruled out for a pass for good (the user's decision, 2026-12-15, in `docs/audits.md`, "Roles"): one compresses what the
model reads, which breaks verbatim quotes, and the other rewrites commands after the guards have seen them. The levers
that fit the design are the pipeline's own:

- `Fixed cost per dispatch` — an agent starts at about 18k tokens, and reading its brief's sections adds about 11k, so
    fewer, larger dispatches and shorter reading lists save on every one.
- `Screening` — about 0.85k tokens per candidate, the cap on pool size; a cheaper model or a similarity prefilter ("Pool
    recall", 4).
- `Verification` — 36k–57k tokens per row with at most four rows per agent, against 21k–26k at twelve; the cap is there
    for quality (`E124`), so a saving must not cost the conditions it protects.

### Judgement audits at `G1` and `G5`

The gates check that every judgement was recorded, not that it was right. Two audits already run in every pass, with
their rates in the `Judgement audit` line: a blind re-verification of 10% of the rows, and a check of the output's
sentences against the rows they cite (`docs/process.md`, "Auditing the judgements"). Proposed besides: at `G1`, an
independent agent re-judges about 20 screening decisions, in and out of scope, drawn from the Pool, `rejected.md` and
`fringe-screen.md`; at `G5`, two or three coverage-test candidates (would this change a claim?). The agreement rate
would go in the log; below a first-guess 80%, the gate flags the disagreements. The `G1` audit is also the guard the
"Cheaper screening" options below would need.

### Pool recall

The pool grows mainly by citation traversal from step 1's frontier candidates, plus relevance and snippet search and the
two fringe routes. The coverage test checks the coreset against the pool, not the pool against the field, so a thin pool
gives a coreset that looks sufficient while missing whole regions. Pool recall is unmeasured. Concerns, raised by the
user on 2026-10-09:

- `Shadow papers` — concurrent work on the same idea that does not cite its twin and is not cited by it. Backward
    traversal cannot reach it, and text search finds it only if the queries match its vocabulary. No route covers papers
    older than about two months (the `new` route's limit) and younger than a year (the `hidden` route's floor) that are
    not yet cited.
- `Prior work skipped` — on `reasoning-legacy`, 198 papers outside the pool are cited by at least five pool papers. It
    is a curated survey, not an expansion's pool, so this overstates a real pass's gap, and many will be infrastructure
    (model reports, benchmarks) that screening would reject.
- `Size` — pool size is capped by screening cost, about 0.85k tokens per candidate, not by fetching or clustering.

Proposed, to build and pilot together:

1. `Route: co-cited` — outside papers cited by at least k pool papers, whatever their citation count. The data is
    already in `pool.json`; a script ranks them, and they are screened blind like the fringe candidates.
2. `Route: coupled` — outside papers that cite at least k pool papers, ranked by the share of their references that are
    pool papers, within about the last twelve months. This is the route that finds shadow papers, since a concurrent
    twin cites the same foundations. It needs one new fetch, the citers of pool papers.
3. `A recall estimate` — capture–recapture between fairly independent routes (text search against `coupled`), logged as
    a diagnostic only, a lower bound on what is missing; `process.md` rightly forbids "share already found" as a
    stopping rule.
4. `Cheaper screening`, so that a larger pool is affordable, either guarded by the `G1` audit above:
    - `A similarity prefilter that only accepts` — candidates very close (SPECTER2) to pool papers enter without an agent
        reading them; everything else is screened as now. It must never auto-reject the far band: far from the pool is
        what a fringe paper is, and rejecting it would silently distort the fringe score, a percentile within the pool.
        The distance routes (`hidden`, `new`, `coupled`) are exempt.
    - `Screening by a cheaper model` — no geometric bias; its error rate is what the audit measures.

Caps per route (say 50 candidates each) keep the cost bounded until the recall estimate shows whether more is needed.
Open: k for each route (first guesses 3–5), the coupling window, the prefilter's threshold, and whether cheaper
screening is safe enough to adopt.

### Recursive clustering with a shakedown

Global levels impose one granularity on the whole pool, while some clusters need decomposing and others do not. Tested
on `reasoning-legacy`, not adopted. Best taken in a dedicated session: decide the open points, build the nameability
test, and rerun `deeper_research/recursive.py` on a fresh pool, the real test.

Round 1 is the global clustering. In each later round, every leaf is tried as 2–6 parts, and a part becomes a new leaf
only if it passes three tests, cheapest first:

1. `Real` (script) — with the rounds above held fixed, disturb the pool and recluster at the same resolutions: the part
    comes back (0.6 or more).
2. `Found again` (script, the shakedown) — on each disturbed version of the parent, the split decision is made again
    from scratch: the part comes back. About a minute on 200 papers, no tokens.
3. `Nameable` (model, not built) — one agent describes each part so as to set it apart from its siblings; a second,
    seeing only the descriptions, assigns a shuffled sample of the parts' papers to them. Well above chance (say 80%)
    passes. A stable split that fails is kept as one leaf, noted as a possible unnamed theme.

Parts that fail join a remainder (`partial-confirmed`), or the whole split is refused (`confirmed`).

- `The user's position` (2026-10-03) — stay coarse unless the evidence clearly shows a meaningful further split; prefer
    `partial` over all-or-nothing, accepting a messier tree; keep the coarse bias and document it. The shakedown reruns
    on 80% of the data, so in effect the 20-paper minimum becomes about 25; evaluations must scale size thresholds to
    the rerun's share of the pool, or the bias is applied twice.
- `Against` — more tests means some pass by chance; a misassignment at the top is locked in below; sizing must work on
    leaves; cross-pass matching becomes tree matching; remainders reproduce poorly (0.34).
- `Alternative` — recursion only for sizing: clusters stay global, and a cluster with a confirmed internal split gets
    extra rows for its parts, extending the sub-cluster rule in `docs/process.md` (step 4, "Sizing").
- `Open` — the part threshold (0.6, or `τ`: 0.75 would have kept latent reasoning and agents, the two chain-of-thought
    parts that reproduce from scratch); whether round 1 should itself pass a shakedown.
- `Evidence on reasoning-legacy` — `confirmed` reproduces the global level 6 exactly; `partial-confirmed` keeps every
    split (10 leaves), of whose parts latent reasoning (0.78), agents (0.65) and the RL core (0.75) reproduce from
    scratch and three do not (0.34–0.40). Rerun:
    `uv run python -m deeper_research.recursive reasoning-legacy --rules strict,partial,confirmed,partial-confirmed`,
    about five minutes on 16 cores; the script's docstring defines every rule.

### Smaller ideas

- A direct minimality test: remove a row and check whether the output changes. Only sufficiency is tested now.
- Field statistics from a random pool sample, labelled from abstracts, run on demand like a probe.
- Persistence across resolutions (Markov stability) as a threshold-free level rule.
- A per-cluster diagnostic: held together by text but not citations suggests a topic label; by citations but not text,
    one lab or school.
- More fringe routes: queries in neighbouring fields' vocabulary (physics, cognitive science, formal methods); snippet
    search for unfollowed "future work" statements in anchors; workshop papers and OpenReview.

## Parameters to recalibrate

First guesses, each to recalibrate as more real pools run: `τ` = 0.75; `k` = 10; `c` = 10; the fringe score's age cohort
of 30 papers; the diagnostic thresholds (0.15 excess over random, 0.9 for "broad", 0.6 for "unstable", 10 papers for
"thin", 20% for "trading"); the fringe quota; in `deeper_research/cluster.py`, 0.6 for a stable sub-cluster
(`SUBCLUSTER_SCORE`), 10 references for the thin-reference share (`THIN_REFS`) and 30% for the smallest time holdout
(`MIN_HOLDOUT_SHARE`); 20% `abstract`-sourced rows for halt `H10`; 10% late additions before a recluster
(`docs/process.md`, "Late papers"); orientation's stopping rule (two queries without a new frontier candidate); a
targeted expansion's 5 papers most cited within the pool, and the 2 thinnest regions on `no stable level`; the 50
results kept per theme search (`SEARCH_LIMIT` in `deeper_research/expand.py`); at least 6 words per quoted part
(`QUOTE_WORDS` in `deeper_research/gates.py`); and at least 10 candidates per coverage-test round.

Their basis: the curated `reasoning-legacy` corpus, where `combined` won clearly (grid-mean stability 0.722 ± 0.004,
against `refs` 0.671 and `text` 0.646) and 6 clusters reached 0.79; and one real pool, `model-collapse` (301 papers),
where no level reached `τ`, which led to the rule of reaching it within one standard error (`E157`), and the targeted
expansion on `no stable level` did not help (above).
