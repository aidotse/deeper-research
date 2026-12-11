# Experiments: scripts that are not part of a pass

These scripts test ideas about the method. No pass runs them, no gate reads their reports, and no agent needs them for
its job. This file is for human reviewers; agents skip it. What a pass does is in `docs/process.md`, and the scripts it
runs are in `docs/tooling.md`.

Each writes a report to `graphs/<topic>/`, which is committed, so that the evidence behind a proposal stays reviewable.

## Recursive clustering

`uv run python -m deeper_research.recursive <topic>` clusters recursively instead of at one global level: each cluster
of the global clustering is split on its own until no split passes, under several stopping rules (`--rules`, see its
docstring), including a shakedown that redoes each split decision on disturbed data. It compares each result with the
global method by rerunning both from scratch on time holdouts and resamples. It reads `clusters.json` and writes
`graphs/<topic>/recursive.json`; it takes about five minutes on 200 papers.

## Matching across simulated passes

`uv run python -m deeper_research.match simulate <topic>` treats the pool as it stood 3, 6 and 9 months ago as earlier
passes, reruns the full clustering method on each, and matches it to today's clustering by shared members. It writes
`graphs/<topic>/match-simulation.json`. The module's `match()` function is also what `deeper_research/cluster.py` uses,
in a pass, to match a new clustering to the previous one.

## Since when each cluster exists

`uv run python -m deeper_research.match history <topic>` asks whether each cluster has existed for a while or only just
formed. A pass used to run this after every clustering. It was taken out of the pass because nothing depended on it and
its results were mostly hedged (audit of 2026-10-09, `Z5`). It writes `graphs/<topic>/history.json`.

The method:

1. `Snapshots` — divide the pool by publication date into four segments with the same number of papers each. A burst of
    publications then gets narrower segments. Each snapshot is the pool as it stood at the end of a segment, so it
    includes everything earlier.
2. `Cluster and match` — cluster each snapshot with today's measure and number of clusters, at five seeds, and match it
    to today's clusters by shared papers. A cluster is found in a snapshot if a majority of seeds find it.
3. `First seen` — the earliest snapshot from which a cluster is found in every later one. The result is one date per
    cluster, not one for the whole map, which the newest cluster would always drag to "today".

Where a cluster is not found, the report says why, from how many of its papers the snapshot already had. Fewer than 10
is a lack of data, not a change in the field: "too few papers". More means its papers existed but were grouped
differently, which is a real change. No papers are discarded to equalise snapshot sizes. A snapshot whose own stability
is below `τ` is itself unreliable, so what it finds is hedged: "probably since …".

Read the result with one caveat. Snapshots are drawn from today's pool, whose older papers are the ones still relevant
enough to be found and cited today. The history is therefore optimistic: a real earlier pass would have looked messier.

## Fringe routes

`uv run python -m deeper_research.fringe analyse <topic>` is the experiment behind the fringe routes: it reclusters with
the screened candidates added, and reports per route how they behave. Its report is
`graphs/<topic>/fringe-analysis.json`.

## Reading a paper for verification

An experiment, not a script (`R4` of the audit of 2026-10-09): does targeted reading find what a whole reading finds?
The 27 `abstract`-sourced rows of `reasoning-legacy` were verified against their full texts by two arms, and 8 of them
also by a reference reading of the whole paper. The inputs, every arm's output, the token counts and the scoring are in
`graphs/reasoning-legacy/r4/` (`README.md`, `tokens.md`, `compare.md`).

- Arm A, a strong agent reading by the section reader and Grep, found 90% of the reference's findings (115.5 of 129) at
    about 26k tokens per row.
- Arm B, a cheap-model locator (Haiku) reading each whole paper into a map of line numbers and quotes, then a strong
    agent reading only the mapped places, found 84% (108 of 129) at about 35k locator tokens plus 27k strong tokens per
    row. Three of the eight maps had wrong line numbers throughout, one held passages from another paper in its batch,
    and one invented a limitation; the strong readers caught these, but often by reading around the map.
- A beat B on 7 of the 8 papers. Most of what A missed was in appendices or footnotes, so the verification method now
    reads the appendix sections a result turns on (`docs/verification.md`, `What "verify" means`).
- Each arm found real things the reference missed: the reference is a reading, not ground truth.

Caveats: one reference reader (the main session), 8 papers, scoring by the same reader and not blind to the arm. The
token figures are the harness's per-agent counts, which are comparable across arms but are not bills (`UNVERIFIED` what
they include). Two arms' runs were interrupted by a spend limit and rerun for the missing papers, so 5 of 27 rows of arm
A and 14 of 27 of arm B have no token count. Midway, the rerun prompt for arm B added that a map's line numbers may be
off. Decided (2026-10-10): verification reads with the section reader alone, with the appendix step added; no locator.

## Costs and rates of a pass, measured

The simulation audit of 2026-10-12 ran `model-collapse` segment by segment, then as one blind run from step 0 through
`G5` (`.audits/2026-10-12-sim/model-collapse/simulation.md`, "Measurements" and "Whole-pass confirmation"). Its figures
are measurements, not limits or estimates for the spec, which carries none. Read them with three caveats. They are from
one narrow topic. They depend on the model, `claude-opus-5-5` throughout. And the dollar figures are list-price
equivalents as the runs report them, not what the account pays.

What a token count means. The `Tokens` line records the Agent tool's `subagent_tokens`, which is the agent's final
context size, not a cumulative count. An agent starts at about 18k tokens before its first tool call: the system prompt,
its definition, `CLAUDE.md` and the tool schemas. Reading its brief's sections adds about 11k. So even the smallest
dispatch, the Preflight, came to 34k–41k tokens.

The whole-pass run, by segment. One runner session, about 13 legs, six of them cut by the account's 5-hour usage limit
and resumed with nothing lost. It ended with a pool of 301 papers in 4 clusters and 27 coreset rows, all verified
against the full text.

| segment | cost | the largest dispatches, in tokens |
| -- | -- | -- |
| `plan` | $1.37 | Preflight 34k |
| `pool` | $23.36 | Orient 233k; 14 expansion Screening agents, 1.15M in all; Reconcile 168k |
| `clusters` | $12.27 | targeted Screening 30k–87k each; Reconcile 63k and 101k; Naming 75k–105k |
| `coreset` | $7.41 | Selection of two clusters 167k and 176k; Fringe selection 126k |
| `verification` | $33.94 | Verification of 4 rows 134k–159k; Condition check 99k–100k |
| `output` | $3.31 | Output check 120k |
| `coverage` | $37.82 | Coverage test 213k and 228k; Output check 172k–178k; Re-verification 129k; Judgement audit 121k |
| the pass | $119.48 |  |

The segment iterations measured the same dispatches across runs. Orient took 147k–233k tokens. A Screening agent of 100
rows with whole abstracts took 70k–94k. A Reconcile over 1,163–1,458 rows took 159k–195k, and over a fringe sheet of
about 115 rows 57k–90k. A Selection agent of two `high` clusters took 153k–179k and 18–28 minutes. A `pool` iteration
cost $19.57–28.41, so the 5-hour usage limit fits one at most.

Verification tokens per row (`R6`; the spec once estimated 26k). An agent verifying twelve rows spent 21k–26k per row,
and one verifying four or fewer 36k–57k. The spec caps an agent at four rows, since the agents with twelve dropped the
conditions papers' claims hold under (`E124`). The Condition check adds 8k–12k per row.

Rates:

- `Verification against reference readings` — on a 7-row subset read in full by separate agents, verification's
    corrected cells matched 82–93% of the reference's corrections across iterations, and all items 53–63%. On the 8 rows
    that recur in the whole-pass run, 53 of 126 items, against 52.5 at the last iterated confirmation.
- `Coverage` — round 1 counted 3 of 11 candidates and did not converge. Its bound was 61%: the share of the pool's
    worst-covered quarter that would change the output could, at 95% confidence, be that high (`docs/process.md`, step
    7). Round 2 counted 1 of 15, bound 39%, and converged. The coverage radius was 0.500 in round 1 and 0.501 in round 2
    at its maximum, and 0.174 at the 90th percentile in round 2.
- `Judgement audits` (`T2`, `T3`) — the pass's blind re-verification agreed on 21 of 40 cells, partly on 18, and
    differed on 1. Its faithfulness sample found 14 of 15 output sentences supported and 1 partly.
- `The auditor's spot checks` — 0 wrong of 20 screening verdicts, 24 roles and 15 naming items; 10 of 10 random output
    sentences faithful before step 7; 2 of 25 sentences Revise changed mildly overstated, none wrong.
