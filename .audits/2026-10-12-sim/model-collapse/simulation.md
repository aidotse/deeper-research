# Simulation audit of 2026-10-12: `model-collapse`

## How to read this document

This is the summary and index of the simulation audit on the narrow topic `model-collapse`. A fresh session reads it
first. The procedure is `docs/audits.md`, "Simulation audits". The audit starts from the spec audit of 2026-10-09: its
`Part (c)` in `.audits/2026-10-09-spec/docs-full-spec.md`, and "Watch in the first run" and "Pending" in
`.audits/2026-10-09-spec/disposition.md`.

The sections, in order:

- "Decisions": the user's, dated. They apply to every topic of this audit, and later topics link here.
- "How the runner is launched": the smoke test that settled the method `docs/audits.md` now specifies.
- "Status": per segment, its state, iterations, `E` IDs and checkpoint.
- "Found ahead of their segment": `E` findings parked until their segment opens.
- "Measurements": each with what it implies for the spec's estimates.
- "Inherited, by segment": what the spec audit asks this one to watch, sorted by the segment where it would show.
- "Pending and watch": items sidelined or postponed.

Each segment's iterations are in `segments/<segment>.md`, created when the segment opens. The runners' raw reports are
in `segments/runs/`.

Next, as of 2026-12-11: every segment has converged, and the whole-pass confirmation run ended with no `blocker` ("Whole-pass
confirmation", "Results"). Left: the fixes the user approved for its findings ("Pending and watch"), then the
audit's close. Decided on
2026-12-04 between segments, the user's call on the auditor's deferred harness question: requests to arxiv.org's pages
spaced 15 s apart across runs, as its robots.txt asks, with a time budget and resumable reruns (`0967fd0`), reviewed
independently; `output` converged with a
measured residual (`segments/output.md`); `verification` converged with a measured residual, its checkpoint
`sim-checkpoint-model-collapse-verification`. `coreset` converged
in its iteration 4: 26 rows, `G3` passed, every role and dissent quote right, and its two runner-reported guesses
retagged `minor` under the user's ruling that a guess whose report cites and follows the settling rule was findable
(`segments/coreset.md`). Its four iterations fixed a lifted ceiling on background agents (`E86`), one anchor per
cluster, partial dissents, `n/a` in every dimension, drafting from snippets, a guard on agent types, one stopped-agent
rule, and a frontier tie-break. `clusters` converged in its iteration 3, after two code defects found and fixed
(`E72`, `E76`); the halts `H5` and `H7` were decided as steering, at 4 clusters (`segments/clusters.md`). `pool` counts as converged on the harness's side, `E66` aside (`segments/pool.md`, iteration 7), and runs
again on the lab's snapshot once one exists. On the live API, launch
any leg only once the preflight's Graph API check reads `ok (key)` without `429`; with `S2_LOCAL` set, once it
reads ok for the local snapshot. The order of work stays: decisions; code and tests; an
independent review; the docs; then the next iteration from the segment's checkpoint. Scope
calls are the auditor's, as steering (the user's ruling, 2026-11-13, `segments/pool.md`, iteration 4, "Fixes"). Iteration 3's lesson for steering stands: an auditor's edit to a sheet is checked by
script over the whole sheet, not against the runner's list.

Open risk: none yet on the launch itself (see below). Blindness to the real repo, which sits on the same disk, holds by
instruction only, as `docs/audits.md` expects. `.audits/runner.sh collect` lists every file a runner wrote outside its
topic.

## Decisions

All by the user, 2026-10-12.

- `Topic` — `model-collapse`, a narrow topic for iterating (`docs/audits.md`, "Topics"): an expected pool of about
  50–150 papers and a coreset of about 15–25 rows; the pool size is `UNVERIFIED` until `pool` runs. Input:
  `inputs/model-collapse.md`, drafted by the auditor and adopted by the user unchanged (commit `e02faa0`). Its seed IDs,
  `2305.17493` and `2404.01413`, were checked against Semantic Scholar.
- `Limits` — the defaults (`docs/audits.md`, "Limits"): 3 hours of wall-clock time and 300 runner turns per run. They
  replace a token budget, first set and then dropped the same day: cache reads count a context again on every turn,
  models are priced differently, and usage may be on a subscription, so neither tokens nor dollars measure what a run
  costs the user. Costs are recorded as measurements only.
- `Input narrowed`, after `pool` iteration 1 — `exclude` gains self-training for capability gains, which "borderline is
  in" let into the pool (169 papers against the 50–150 expected, before the relevance searches had run). `plan` is not
  rerun: it writes the title and the log's `Gates`, `Preflight`, `Dimensions`, `Tokens`, `Halts` and `Waivers` lines,
  and none of them reads `exclude`. Since a checkpoint includes the input, the tag `sim-checkpoint-model-collapse-plan`
  moved from `1f90b53` to the commit that narrows the input.
- `Input narrowed again`, during the spec audit of step 2 (its `A5`) — `exclude` gains detection, watermarking and
  curation papers that cite model collapse only as motivation. `plan` is again not rerun, for the same reason, and the
  checkpoint tag moved again, to the commit that records this.
- `Expansion screening` (`E18`), after `pool` iteration 1 — option B, the traversal by script onto a screening sheet, as
  the fringe routes already do, with each screening dispatch capped at about 100 candidates (option A). Option C,
  rejecting from the title alone, is left out, to see first what screening costs without it. The code gets an
  independent review by a separate agent. A scoped spec audit of step 2 comes first, by the user's choice:
  `.audits/2026-10-12-spec/`.
- `Runner` — a headless `claude -p` session in a blind scratch copy, `/tmp/deeper-research-sim`, marked as a trusted
  workspace in `~/.claude.json` (backup `~/.claude.json.bak-2026-10-12`), so that the project's settings and hooks
  apply.

- `Deterministic enforcement`, 2026-11-08 — where code can check a rule, a hook or a script enforces it, rather than an
  instruction the runner or an agent may not follow. Briefs still state the rule. First applied to `pool` iteration 3:
  `segments/pool.md`, iteration 2, "Fixes".
- `Runner without the user's layers`, 2026-11-11 — from `pool` iteration 3 on, the runner runs without the user's
  `rtk` hook and `headroom` proxy, which can alter what the model reads, and with `S2_API_KEY` required. Token
  efficiency waits until the pipeline runs end to end (`docs/roadmap.md`, "Token efficiency, later").

## How the runner is launched

As `docs/audits.md`, "Roles", now specifies: `.audits/runner.sh` (`build`, `run`, `collect`) and the prompt template
`.audits/runner-prompt.md`. That method was settled by a smoke test on 2026-10-12. A headless `claude -p` session,
started from the auditor's session in a scratch copy, saw the `survey-pass` agent and dispatched it, and the agent
reached Asta. The dispatch reported `subagent_tokens: 19453`; the run took 24 s and cost $0.25. `git log` in the copy
showed only its own commit. So the hand-over between the main session and its agents is tested, not the fallback.

A second launch, made only to check the trust setting, was denied by the auditor's permission classifier
(`Self-Modification`). Hence the allow rule for `runner.sh run`, the user's to add.

## Status

| segment | status | iterations | `E` IDs (by tag) | docs touched, size before → after | checkpoint |
| -- | -- | -- | -- | -- | -- |
| `plan` | converged | 4 | it. 1: `E1`–`E8` (1 `blocker`, 2 `guess`, 1 `silent`, 4 `minor`; `E6` later retagged `guess`); it. 2: `E7` recurs, `E9`–`E11` (3 `guess`, 1 `minor`); it. 3: `E12`–`E14` (2 `guess`, 1 `minor`); it. 4: none | it. 1: `docs/audits.md` 33033 → 34095 B, `tools/preflight.py` 2891 → 3279 B, `tools/gates.py` 54399 → 54355 B; it. 2: `docs/formats.md` 35393 → 35581 B, `docs/dispatch.md` 18642 → 18764 B, `docs/process.md` 75704 → 74311 B, `docs/audits.md` 34095 → 34608 B, and three docs shortened (cost estimates deleted); it. 3: `docs/formats.md` 35581 → 35880 B, `docs/dispatch.md` 18764 → 18824 B | `sim-checkpoint-model-collapse-plan` |
| `pool` | converged, `E66` aside (the user, 2026-11-25) | 7 (it. 1 cut off by the usage limit) | it. 1: `E15`–`E20` (1 `blocker`, 4 `guess`, 1 `silent`); it. 2: `E21`–`E33` (1 `blocker`, 7 `guess`, 1 `silent`, 4 `minor`; `E22`, `E32` in the harness); it. 3: `E34`–`E45` (2 `blocker`, 6 `guess`, 1 `silent`, 3 `minor`; `E35` partly in the harness); it. 4: `E46`–`E52` (3 `guess`, 4 `minor`); it. 5: `E53`–`E59` (4 `guess`, 3 `minor`); it. 6: `E60`–`E65` (1 `blocker` from outside the harness, 2 `guess`, 3 `minor`); it. 7: `E66`–`E71` (1 `blocker` from outside the harness, 5 `minor`) | it. 1: the step 2 spec audit's (`.audits/2026-10-12-spec/disposition.md`); it. 2: `tools/expand.py`, bulk search (`0195322`); it. 3: `docs/tooling.md` 40951 → 41845 → 42190 B, `docs/process.md` 85577 → 85822 → 86810 B, `docs/formats.md` 41001 → 41047 B, `docs/external_services.md` 20491 → 20658 → 20798 B, `docs/dispatch.md` 21253 → 21360 B, `.claude/agents/survey-screen.md` 3420 → 3642 → 4021 B, `inputs/model-collapse.md` 3559 → 4121 B (`E34`–`E36`, then `E37`–`E45`) | `sim-checkpoint-model-collapse-pool` (`0ec407d`) |
| `clusters` | converged | 3 | it. 1: `E72`–`E75` (1 `blocker`, a code defect; 3 `minor`); it. 2: `E76`–`E80` (1 `blocker`, a code defect; 4 `minor`); it. 3: `E81`–`E85` (5 `minor`) | it. 1: `docs/process.md` 87472 → 87715 B; `deeper_research/cluster.py`, `match.py`, `recursive.py` (`78e1994`); it. 2: `docs/tooling.md` 42545 → 42612 B, `deeper_research/screen.py` (`4fedb23`) | `sim-checkpoint-model-collapse-clusters` (`6a727ed`) |
| `coreset` | converged | 4 | it. 1: `E86`–`E90` (1 `blocker` in the harness, 3 `guess`, 1 `minor`; `E89` retagged); it. 2: `E91`–`E97` (6 `guess`, 1 `minor`); it. 3: `E98`–`E102` (4 `guess`, 1 `minor`); it. 4: `E103`–`E105` (3 `minor`; `E103` and `E104` reported as `guess`, retagged by the user's ruling) | it. 1: `docs/process.md` 87715 → 88985 B, `docs/dispatch.md` 22183 → 22369 B, `docs/tooling.md` 42612 → 42650 B, `docs/formats.md` 41274 → 41416 B; `deeper_research/check.py` (`35b631b`); `.audits/runner.sh` (`530a57e`); it. 2: `docs/process.md` 88985 → 89442 B, `docs/dispatch.md` 22369 → 22820 B, `docs/formats.md` 41416 → 42440 B, `docs/verification.md` 10812 → 11144 B, `docs/coresets.md` 12395 → 12412 B, `docs/external_services.md` 21022 → 21082 B; `deeper_research/check.py` (`a269349`); it. 3: `docs/process.md` 89442 → 89860 B, `docs/dispatch.md` 22820 → 23521 B, `docs/tooling.md` 42650 → 42780 B; `deeper_research/guard.py`, `.claude/settings.json` (`93c0aee`); it. 4: `docs/audits.md` 35649 → 35868 B, `docs/formats.md` 42440 → 42489 B | `sim-checkpoint-model-collapse-coreset` |
| `verification` | converged, with a measured residual (`E137`, `E138`), by the user's decision of 2026-12-04 (`segments/verification.md`) | 8 + 2 confirmations | it. 1: `E106`–`E113` (5 `guess`, 1 `silent`, 2 `minor`; `E112` retagged); it. 2: `E114`–`E116` (1 `guess`, 1 `silent`, 1 `minor`; both recurring); it. 3: `E117`–`E119` (2 `guess`, 1 `minor`; none in the verification work); it. 4: `E120`–`E122` (1 `silent`, recurring a third time, 1 `guess`, 1 `minor`); it. 5: `E123` (1 `minor`); confirmation: `E124`–`E126` (1 `silent`, 1 `guess`, 1 `minor`), and `H3` (a `blocker` in the harness, fixed); it. 6: `E127`–`E129` (1 `guess`, 1 `silent`, recurring, 1 `minor`); it. 7: `E130`–`E132` (1 `silent`, recurring, 1 `guess`, 1 `minor`), and `H12` (the user's, the `exclude` path's first use); it. 8: `E133`–`E136` (1 `silent`, 2 `guess`, 1 `minor`), `H12` again and `H2` (Asta 429, rerun); confirmation 2: `E137`–`E140` (2 `silent`, 1 `guess`, 1 `minor`) | it. 1: `docs/tooling.md` 43073 → 43677 B, `docs/dispatch.md` 23521 → 23877 B, `docs/gates.md` 12469 → 12882 B, `docs/formats.md` 42541 → 42693 B, `docs/process.md` 89860 → 89956 B, `inputs/model-collapse.md` 4121 → 4221 B; `deeper_research/fulltext.py` (`7ada81a`), `deeper_research/gates.py` (`704b5c0`); it. 2: `docs/verification.md` 11144 → 11422 B, `inputs/model-collapse.md` 4221 → 4250 B; it. 3: `docs/external_services.md` 24341 → 25015 B, `docs/formats.md` 42693 → 43184 B, `docs/roadmap.md` 37202 → 37216 B; `deeper_research/asta_config.py`, `.audits/runner.sh` (`b438188`); it. 4: `docs/verification.md` 11422 → 12349 B, `docs/tooling.md` 43677 → 44573 B, `docs/dispatch.md` 23877 → 23965 B, `docs/formats.md` 43184 → 43480 B; `deeper_research/fulltext.py` (`2459cb9`) | — |
| `output` | converged, with a measured residual (`E146`), by the user's decision of 2026-12-04 (`segments/output.md`) | 2 | it. 1: `E141`–`E145` (1 `silent`, 3 `guess`, 1 `minor`); it. 2: `E146`–`E149` (1 `silent`, 2 `guess`, 1 `minor`) | it. 1: `docs/process.md` 94921 → 96958 B, `docs/dispatch.md` 28868 → 30908 B, `docs/formats.md` 45651 → 46719 B; it. 2: `docs/process.md` 96958 → 97539 B, `docs/dispatch.md` 30908 → 31195 B, `docs/formats.md` 46719 → 46916 B, `docs/gates.md` 12882 → 12985 B; `deeper_research/gates.py` (`a5d9d52`) | `sim-checkpoint-model-collapse-output` |
| `coverage` | converged, by the user's decision of 2026-12-07 (`segments/coverage.md`) | 2 | it. 1: `E150`–`E153` (1 `blocker`, 2 `guess`, 1 `minor`), `H9`; it. 2: `E154`–`E156` (2 `guess`, 1 `minor`) | it. 1: `docs/process.md` 97906 → 98987 B, `docs/dispatch.md` 31195 → 31757 B, `docs/formats.md` 46916 → 46977 B, `docs/tooling.md` 45646 → 45742 B; `deeper_research/coverage.py` (`b083727`); it. 2: `docs/process.md` 98987 → 99306 B, `docs/dispatch.md` 31757 → 31997 B | `sim-checkpoint-model-collapse-coverage` |

Starting state for `plan`: commit `e02faa0` (the input), with no `surveys/`, `outputs/`, `bib/` or `graphs/` files for
the topic.

## Whole-pass confirmation

Approved by the user on 2026-12-07: one blind runner over the whole pass, from step 0 through `G5`, on the local
snapshot, pausing at each segment's end for the review (`runs/whole-1.prompt.md`). It started on 2026-12-08 from the
code and docs at `7515019`, on the branch `audit/model-collapse-confirm`. Each segment's record is under
"Whole-pass confirmation" in its `segments/<segment>.md`, and its end is tagged `sim-confirm-model-collapse-<segment>`.

| segment | result | findings | tag |
| -- | -- | -- | -- |
| `plan` | clean: `G0` passed, no halt | `minor` only | `sim-confirm-model-collapse-plan` |
| `pool` | clean: `G1` passed, no halt; one usage-limit stop, resumed | `E54` carried; small `guess`es; 0 of 20 sampled verdicts wrong | `sim-confirm-model-collapse-pool` |
| `clusters` | `G2` passed after `H5` (decided, then revised to 4 clusters) and `H7` (go on) | `E157`, `E158` rules and `E159` code, for after the run; `E160` a weak central claim; 0 of 15 naming items wrong | `sim-confirm-model-collapse-clusters` |
| `coreset` | `G3` passed, no halt; 24 rows; seed rule and `g3.seeds` met | `E54` recurring; `E161` frontier choices; 0 of 24 rows wrong (1 `wrong` by the blind agent, `weak` on the auditor's reading) | `sim-confirm-model-collapse-coreset` |
| `verification` | `G4` passed after two usage-limit stops and `H12` (decided); 23 rows | `E162`–`E164`; scores 53/126 on the recurring rows (52.5 before), no worse than `E137`/`E138` | `sim-confirm-model-collapse-verification` |
| `output` | clean: the Output check's 20 problems fixed | `minor` only; 10 of 10 sampled sentences faithful | `sim-confirm-model-collapse-output` |
| `coverage` | `G5` passed, `finished (F1)` after 2 rounds; 27 rows; two `H12`s decided by the auditor | `E165`, `E166`; 0 of 26 coverage verdicts wrong; Revise's sentences 2 of 25 slightly off | `sim-confirm-model-collapse-coverage` |

### Results

The pass ran end to end, step 0 through `G5`, with no `blocker` and no restored checkpoint, and ended `finished (F1)`.

How the pass ran:

- `Size` — a pool of 301 papers (81 from orientation, 179 from expansion screening, 18 from the fringe, then targeted
  expansions, one removal and 6 late papers), 4 clusters, and 27 coreset rows, all verified against the full text.
- `Coverage` — two rounds: round 1 counted 3 of 11 candidates and did not converge; round 2 counted 1 of 15 (bound
  39%) and converged.
- `Cost` — $119.48 as the run reports it, list price on `claude-opus-5-5`, over about 13 legs of one runner session;
  six legs were cut by the account's usage limit, and each resumed under the stopped-agent rule with nothing lost.
- `Halts` — `H5` and `H7` (the user's: 3 clusters, then 4 after the curve moved; go on without a mitigations cluster);
  three `H12`s (the user's for the first, three papers, one removed; the auditor's for the other two, by the user's
  delegation of 2026-12-10, both kept).

Quality, against the residuals the user accepted when `verification` and `output` converged:

| check | this run | accepted residual |
| -- | -- | -- |
| verified rows, scored against frozen reference readings | 53 of 126 items on 8 recurring rows (52.5 before); about one moderate miss per dozen rows, a condition dropped | the same (`E137`, `E138`) |
| 10 random output sentences, before step 7 | 10 of 10 faithful | about 3 slightly off in 10 (`E146`) |
| sentences Revise changed | 2 of 25 mildly overstated, 0 wrong | — |
| coverage verdicts | 0 of 26 wrong, 1 borderline | — |
| the pass's own re-verification | 1 of 40 cells differs (3 in `coverage` iteration 2) | — |
| the pass's own faithfulness sample | 14 of 15 supported, 0 unsupported (12 of 15 before) | — |
| screening, roles and names | 0 wrong of 20 verdicts, 24 rows and 15 naming items | — |

Every feature new since the iterated runs worked end to end on its first use: the seed rule and `g3.seeds` (`E142`,
`E147`); selection errors with `(unsure: …)` and `H12` (`E127`, `E139`), which demoted the weakest dissent the coreset
spot check had flagged; the Condition and Output checks; recency results entering the pool before the coverage sheet
(`E150`); and the 15 s arXiv spacing (`0967fd0`).

Not clean in the strict sense, since findings were made: `E157`–`E166`, and `E54` recurring, all to fix after the run
and none a `blocker`. The user approved every fix as the auditor recommended, on 2026-12-11 ("Pending and watch").

### Fixes after the whole-pass run

The fixes the user approved on 2026-12-11, each as the auditor recommended, done the same day on
`audit/model-collapse-confirm`, in the approved order. Each is recorded in its segment file, under "Fixed after the
run".

| finding | commit | what changed |
| -- | -- | -- |
| `E157`, `E158`, `E159` | `9d8f3df` | `cluster.py`: `τ` reached within one standard error, the curve to three decimals with its error and a mark; every rerun chooses its level afresh, `--level stablest`, a rerun without the user's `--level` refused, `level decision moved` diagnosed and gated as `H5`; `match.py`: a part split off a matched cluster is `split` |
| `E54`, `E162`, and `E158`'s removals | `389fce5` | `assign.py merge` and `remove`, each keeping the Pool, Coreset, sheets, `rejected.md`, bib and clustering count in step; removals count toward a recluster; the history check reads every `Halts`, `Corrections` and `Demotions` line |
| `E163`, `E164`, `E165` | `6771e85` | spec only: a wrong clause in `selected because`, a doubt about the `Topic` sentence, an unsure `exclude` on a counted paper |
| `E161` | `14f0137` | `sheets.py`: every frontier candidate on the naming sheet, first, with its rate; a zero-citation tie may pass over a paper with no result |
| `E166` | — | found (`segments/coverage.md`): the project's `Stop` hook formats `outputs/*.md` at every turn's end; the fix is the user's call ("Pending and watch") |

The independent review (a fresh agent given the approved texts and the diff, not the auditor's reading) found, each
verified and fixed before the commits: a merged record whose kept paper is a `CorpusId` parsed as `CorpusId` alone, so
the gates lost it; removed papers still on the naming sheet, one heading its cluster's anchor list; the new `H5`
printed but neither written to `clusters.json` nor gated; the user's decision droppable by a rerun without `--level`,
with a warning only; a pool-only removal with no `Halts` reminder, and the history check reading only the first of
several log lines; sheet rows matched by title, and rows of a record merged into the removed paper, left `yes`. Left
as they are: `recursive.py`, an experiment, keeps the old `τ` test; an undated frontier candidate is not listed, as
the rule takes recent papers only. Tests at `14f0137`: 371 passed (346 before
the fixes), and `uv run poe lint` clean twice.

## Found ahead of their segment

None yet.

## Measurements

All on `claude-opus-5-5`. Dollar figures are list-price equivalents, as the runs report them, not what the user pays.

- `plan`, iteration 1: 18 turns, 174 s, $0.84; 885k tokens counted cumulatively, 814k of them cache reads; no
  dispatches. Halted at the preflight, so not yet a full segment.
- `plan`, iteration 2: 18 turns, 206 s, $1.05; one dispatch.
- `plan`, iteration 3: 19 turns, 441 s, $1.27; one dispatch, Preflight 35731 tokens, of whose 349 s about 300 s waited
  on one WebSearch query.
- `plan`, iteration 4: 22 turns, 244 s, $1.16; one dispatch, Preflight 39077 tokens, 149 s.
- `plan`, the Preflight dispatch across iterations 2–4: 34215, 35731 and 39077 tokens; 114, 349 and 149 s.
- `pool`, iteration 1, cut off by the usage limit after 56 min, 15 runner turns, $14.31: Orient 157053 tokens, 17 min;
  Expand cut off at a context of 448k after 187 turns, 38 min, about 1490 candidates screened.
- `pool`, iteration 3, four legs over three halts: about 79 min of running, $27.26, 1.94M dispatch tokens (the runner's
  sum). Orient 163619 tokens, 25 min. Screening agents of 100 rows with whole abstracts: 69835–94071 tokens when they
  finished (first round 81477–91444), about 1.5–3 min each; against iteration 2's 33562–90594 with 700-character cuts.
  Reconcile: 167499 tokens and 6 min for 1,166 rows; 67314 for the 117-row fringe sheet. Pool: 222 papers, 182 with an
  arXiv ID; expansion sheet 1,166 rows (134 in), fringe sheet 117 (21 in); 311 and 2 candidates with no abstract.
- `pool`, iteration 4, two legs split by the usage limit: about 46 min of running, $22.30, 36 + 14 runner turns. Orient
  156881 tokens, 16 min. Screening agents of 100 rows: 78137–88966 (75 rows: 63474–73558), about 1.5–2.5 min each; the
  13 stopped first-round agents unreported. Reconcile: 180325 tokens and 5 min for 1,273 rows; 63405 for the 117-row
  fringe sheet while reading the expansion sheet's verdicts too. Pool: 235 papers, 194 with an arXiv ID; expansion sheet
  1,273 rows (141 in), fringe sheet 117 (22 in); 130 and 2 candidates with no abstract. Two broad themes Orient chose,
  "data accumulation" (2,379 matches) and "AI-generated content" (4,432), added rows screening rejected.
- `pool`, iteration 5, two legs split by the usage limit: $19.57. Orient 147432 tokens, 25 min. Screening agents of 100
  rows 74002–89188, about 2–2.5 min each. Reconcile: 159303 tokens for 1,163 rows; 70681 for the fringe sheet. Pool:
  251 papers, 200 with an arXiv ID; expansion sheet 1,163 rows (166 in), fringe sheet 117 (25 in). A usage-limit stop
  reports only its last turn in the run's JSON, so a leg's turns and duration are lost (`UNVERIFIED`).
- `pool`, iteration 6, three legs split by the usage limit and by `H3`: $25.75, plus $15.63 for a launch lost with
  `/tmp`. Orient 192358 tokens, 28 min, 35 frontier candidates. Screening agents of 100 rows 74936–85720, about 2–2.5
  min each. Reconcile: 174733 when stopped, 195255 finishing, for 1,448 rows; 57027 for the 114-row fringe sheet. Pool:
  276 papers, 223 with an arXiv ID; expansion sheet 1,448 rows (182 in), fringe sheet 114 (21 in). Two broad themes,
  "linguistic diversity" (10,689 matches) and "machine-generated text detection", added about 100 rows (`E63`).
- `pool`, iteration 7, four legs split by the usage limit and by two `H3`s: $28.41. Orient 197283 tokens, 126 tool
  uses, 78 min, 33 frontier candidates. 15 screening agents stopped on the limit, unreported; their replacements
  39720–57271 for 25–50 rows. Reconcile: 188580 tokens and 6 min for 1,458 rows; 89553 for the 115-row fringe sheet.
  Pool: 280 papers, 227 with an arXiv ID; expansion sheet 1,458 rows (192 in), fringe sheet 115 (17 in). The theme
  "model autophagy" brought cell-biology rows, all rejected (`E63`).
- `coreset`, iteration 1, two legs split by `E86`: $9.69 cumulative; the second leg 16 turns, 436 s. Selection agents
  of two clusters each 179418 and 160063 tokens, 54 and 53 tool uses, about 21 min each; Fringe selection 93479, 26 tool
  uses, 4.9 min. Coreset: 22 rows for a pool of 284 in 4 clusters (`recursive-training-theory` 64 pool papers, 6 rows;
  `image-self-consuming` 51, 4; `llm-self-consuming` 100, 6; `ai-text-prevalence` 69, 6), 10 of them `fringe`.
- `coreset`, iteration 2, one leg of about 36 min: $7.88. Selection 153601 and 156859 tokens (44 and 49 tool uses,
  18 and 26 min); Fringe selection 107503 (36, 7 min). Coreset: 23 rows, 10 `fringe`.
- `coreset`, iteration 3, two legs split by the usage limit: $8.83 cumulative. Selection 176973 and 177352 tokens (54
  and 48 tool uses, 28 and 19 min); Fringe selection 84448 when stopped, 97527 on rerun. Coreset: 23 rows, 9 `fringe`.
  Across iterations 1–3, a Selection agent of two `high` clusters costs 153k–179k tokens and 18–28 min.
- `verification`, iteration 1, on the subset of 7 rows, one leg of about 9 min on the local snapshot: $5.78.
  Verification agents of two clusters each: 152164 tokens for 4 rows (54 tool uses, 4.6 min) and 121967 for 3 (44, 3.7
  min); the second resumed for one quote, 126531 (4, 33 s). Tokens per row about 38k and 41k, against the spec's 26k
  (`R6`), each an agent's final context with its fixed cost of about 18k. Full texts: 6 from arXiv HTML, 1 from PDF.
  The `R4` replication, scored against whole readings of the 7 texts: 86% of the corrected cells, 34% of the other
  findings, 53% in all (`segments/verification.md`, iteration 1); not comparable with `R4`'s 90%, since the runner
  writes cells, not a findings file. The reference readings: 7 agents, 66626–119940 tokens, 2–3 min each.
- `verification`, iteration 2, the same subset, one leg of about 8 min on the local snapshot: $5.97. Verification
  agents: 167320 tokens for 4 rows (57 tool uses, 4.8 min) and 130110 for 3 (56, 4.5 min); about 42k and 43k per row.
  Full texts as in iteration 1; the PDF's bibliography now cut. Scored against the same reference readings: 91% of the
  corrected cells, 42% of the other findings, 60% in all; the items were listed again, so the comparison with
  iteration 1 is approximate (`segments/verification.md`, iteration 2).
- `verification`, iteration 3, the same subset, one leg of about 8 min: $5.78. Verification agents: 158603 tokens
  for 4 rows (64 tool uses, 5.6 min) and 129372 for 3 (44, 3.2 min); about 40k and 43k per row. Scored as in
  iteration 2: 91% of the corrected cells, 36% of the other findings, 57% in all.
- `verification`, iteration 4, the same subset, one leg of about 9 min: $6.44. Verification agents: 158224 tokens
  for 4 rows (60 tool uses, 5.2 min) and 142109 for 3 (64, 4.8 min); about 40k and 47k per row. Scored as before: 91%
  of the corrected cells, 45% of the other findings, 62% in all.
- `verification`, iteration 5, the same subset, one leg of about 10 min: $6.84. Verification agents: 183808 tokens
  for 4 rows (64 tool uses, 7.7 min) and 155535 for 3 (60, 5.0 min); about 46k and 52k per row, up from about 40k and
  47k with the tables step. Scored as before: 93% of the corrected cells, 46% of the other findings, 63% in all.
- `verification`, confirmation, all 26 rows to `G4`, two legs around `H3`: $15.14, about 22 min. Verification agents:
  256553 tokens for 12 rows (132 tool uses, 10.7 min) and 317820 for 12 (130, 10.9 min), about 21k and 26k per row, at
  the spec's 26k but half the subset iterations'; the replacement row, 73985. Corrected cells: 84% on the subset's
  rows (iteration 5: 93%), 67% on five fresh rows read blind.
- `verification`, iteration 6, ten rows, under the cap of four rows per agent: $7.86, about 8 min. Verification
  agents: 144599 tokens for 4 rows (60 tool uses, 4.5 min), 157362 for 3 (53, 4.2 min) and 148811 for 3 (64, 4.6 min);
  about 36k, 52k and 50k per row, 45k on average, against 21k and 26k at twelve rows. Corrected cells: 89% on the
  original seven, 68% on the three added rows (65% at the confirmation run).
- `verification`, iteration 7, the same ten rows, with the condition rule: $9.16 over two legs around `H12`, about 9
  min, and $1.91 for an attempt the usage limit stopped. Verification agents: 168580 tokens for 4 rows, 143958 for 3,
  143546 for 3; about 42k, 48k and 48k per row. Corrected cells: 88% on the seven, 68% on the three; all items on the
  seven 63%, as in iterations 5 and 6.
- `verification`, iteration 8, the same ten rows, with the Condition check: $15.53 over three legs around `H12` and
  `H2`. Verification agents: 150891 tokens for 4 rows, 172128 for 3, 147920 for 3, about 38k, 57k and 49k per row;
  Condition check 67411 and 56228, about 12k per row; Selection 75469 and 156481. Corrected cells: 82% on the seven;
  all items on the seven 54%, against 63% in iterations 5–7.
- `verification`, second confirmation, all 26 rows to `G4`: $27.52 over two legs around a usage-limit stop, which
  stopped six of seven Verification agents; tokens per row not measurable. Condition check about 8k per row. Corrected
  cells 93% on the seven (84% at the first confirmation), 65% on the five read fresh (67%).
- `The fixed cost of a dispatch`, a second figure: the Preflight dispatch of the step 0 refresh, 40755 tokens, 17 tool
  uses, 435 s.
- `Tokens per dispatch`, what the figure means: the Agent tool's `subagent_tokens` is the agent's final context size,
  not a cumulative count. For the Preflight agent it was 34215, and its last turn's context 33650 (from its transcript).
  So it is the unit the spec's `Tokens` line and estimates use. This settles what the 2026-10-09 audit left `UNVERIFIED`
  (`Z2`: "what those include").
- `The fixed cost of a dispatch`: the Preflight agent's context was 17.8k before its first tool call (system prompt,
  agent definition, `CLAUDE.md`, tool schemas). Reading its brief's sections added about 11k, and the five checks and
  the edit about 4k. The spec estimates "under 5k" for this dispatch, about 7 times too low. Implication: every estimate
  in the order of operations should include about 18k per dispatch plus the brief's reading. This matters most for the
  small, frequent dispatches. To fold into the roadmap's "Token accounting" item once more dispatches are measured.

To take, each against the spec's figure (from the 2026-10-09 audit's IDs):

- tokens per dispatch, and per segment, against the order of operations' estimates;
- verification tokens per row (`R6`), against 26k;
- the blind re-verification agreement rate (`T3`) and the faithfulness rate (`T2`), at `coverage`;
- the coverage radius per round (`T4`);
- the `R4` replication, at `verification`: about 8 rows read in full by the auditor, findings recorded before opening
  the evidence files, then scored as in `graphs/reasoning-legacy/r4/compare.md`;
- wall-clock time, outside calls, and pool and coreset sizes, per run.

## Inherited, by segment

From the 2026-10-09 disposition's "Watch in the first run". Each item is defined there; this list says only where it
would show.

- `plan` — `W3`, the per-brief reading lists, in every segment. `S1`, the proposed-dimensions form, is not exercised:
  the input declares its dimensions.
- `pool` — `A1`, the stopping rules for orientation and expansion; `M11` and `M12`, the fringe score and its age cohort;
  `M16`, the `new` route's exclusion of rejected papers; `T5`, `maybe` on the screening sheet; the tabletop's
  `g1.orientation` with no frontier candidate.
- `clusters` — the tabletop's guesses on `H6` at naming, the scope of a targeted expansion, and telling whether a region
  is still thin; the viewer, never rendered in a browser; the input's `expect`, which may trigger `H7`.
- `coreset` — the tabletop's guesses on the Bridges search, a dissent paper returned for the pool, and parallel `Edit`s
  of one survey file; `P31`, a `high` cluster's central claim.
- `verification` — `Z2` and `R6`, tokens per row and the appendix step; `R4`'s replication; `M1`, the quote length; `C9`
  and `R2`, the PDF bibliography cut and heading detection; `S10`, evidence for every cell; the tabletop's guess on
  replacing an uncheckable row.
- `output` — nothing specific beyond the plain check.
- `coverage` — `A3` and `T4`, the coverage sample; `T2` and `T3`, the judgement audits; `S11`, the cluster review before
  `Ended`; the return to step 3; `P15`–`P35`, untested by any simulation, in particular the simplified Revise and
  `g4.counted-rows`.

## Pending and watch

- `Aborted launch`, 2026-10-12 14:3x: the first launch of `plan` iteration 2 stopped after 28 s on the account's usage
  limit (`api_error: usage_limit_reached`, HTTP 429), before writing anything. Not an iteration and not a finding; its
  JSON is kept as `segments/runs/plan-2-aborted.json`. `runner.sh run` now prints such an API error plainly, since the
  JSON's `subtype` still read `success`. A long segment that meets the limit midway loses its iteration, and restarts
  from its checkpoint.
- `E22`, the runner's allowlist not enforced: the user's to look into. Until then the runner's report is how the audit
  sees a reach outside the spec's tools; in `pool` iteration 2 it reported every one itself (`E31`).
- `E32`, legs that end with the work intact: a usage limit mid-dispatch, or `claude -p` exiting while the runner waits
  for an agent's notification. Resume the session with a prompt that only restates the state, and count the legs as
  one iteration.
- `E32` did not recur in iteration 3: the headless session waited for its agents in every leg. It recurred in iteration
  4: the usage limit stopped all 13 screening agents; the session was resumed with a prompt that restates the state
  only (`runs/pool-4b.prompt.md`), and the legs count as one iteration. The spec's side of it is `E46` and `E47`.
- `E32`'s mechanism, found in `coreset` iteration 1 (`E86`): headless `claude -p` stops its background agents 10
  minutes after the session's last turn. `runner.sh` lifts that ceiling from `530a57e` on; a leg lost this way should
  not recur, though a usage limit still can split one.
- `Step 0 record` — refreshed on 2026-11-12 (`E42`): the tag `sim-checkpoint-model-collapse-plan` is at `7787975`.
- `pool`, next run: `E61` and `E49`, built but not yet exercised; `E27`, `E30`, `E37`, `E38` and `E45`, never
  exercised; Orient's broad themes (`E63`); and `E67`–`E70` if they recur.
- `Semantic Scholar's 429s` (`E60`): on 2026-11-24 the key was accepted and throttled at near-zero traffic from this
  machine, from the first check at 10:59 CET until about 11:09; on 2026-11-18 it lasted through two runs of `fringe
  collect`. The cause, another user of the key or the service's load, is the user's to take up
  with Semantic Scholar; launch a leg only once the preflight's Graph API check reads `ok (key)` without `429`. On
  2026-11-24/25 (`E66`) the preflight read `429, busy` for hours at a time, and two `H3`s cost a day. The user has chosen
  a local snapshot of Semantic Scholar's datasets, to be built on the lab's server (`design/s2-snapshot.md`, branch
  `feat/local`).
- `Usage limit`: iterations 4 and 5 were each split by the account's 5-hour limit. A `pool` iteration costs about
  $20, so one per window at most.
- `Fixes approved after the whole-pass run` — done on 2026-12-11 but `E166` ("Whole-pass confirmation", "Fixes after
  the whole-pass run").
- `E166`, the user's to decide: the project's `Stop` hook runs `mdformat` on `outputs/*.md` at the end of every main
  session turn, so it rewraps the output while steps 6 and 7 are editing it (`segments/coverage.md`). The auditor's
  recommendation: drop `outputs/*.md` from the hook, keeping `docs/*.md`; the commit hook still formats the output when the
  pass commits it. Why it generalizes: `docs/tooling.md`, "Formatting", already exempts
  "the files agents may be editing at that moment", and the output is one of them in steps 6 and 7 on every topic.
- `E54`'s earlier ruling, the user's to confirm: on 2026-11-14 the user ruled that a retitled, revised journal version
  is a paper of its own; the approved `merge` is for two records of one paper. Whether the seed's Nature record is one
  paper with its preprint, as Selection treated it, decides whether a pass merges such pairs.
- `E165`'s reach, the user's to decide: the approved rule covers an unsure `exclude` error on a counted paper; the new
  `Topic` kind (`E164`) is a scope doubt too, and as written still halts on a counted paper. The auditor's
  recommendation: the same rule for both, since the reason, that the counting weighs against the doubt, does not depend
  on which line of the input the doubt is about.
- `Closing the audit` — the calibrated figures in `docs/experiments.md`, "Costs and rates of a pass, measured", and
  `docs/roadmap.md`'s item brought up to date; to push and merge, by the user's word: PR #5
  (`audit/model-collapse-verification`), then `audit/model-collapse-confirm` stacked on it, and the local
  `sim-*` tags.
