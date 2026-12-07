# Segment `coverage`

Step 7: the coverage rounds, Revise, the judgement audits, and `--gate G5` (`docs/audits.md`, "Segments"). Starting
state: checkpoint `sim-checkpoint-model-collapse-output` (`7f54df5`): the survey through step 6, `G0`–`G4` passed, 26
rows in 4 clusters, 25 `full-text` and the unfetchable `fringe` `CorpusId:286833714` `abstract`; the output written and
checked (`Output check: 20 problems returned, 20 fixed, 0 rejected`). The full texts, sheets and viewer are copied to
`runs/checkpoints/output/`.

What differs from the earlier segments:

- `No subset` — the coverage test draws its sample from the whole pool, so every iteration runs the whole step.
- `Spot checks` — as `docs/audits.md` gives them: every coverage verdict against the candidate's abstract; the pass's
  own faithfulness sample of 15 sentences, each verdict checked again; every sentence Revise changed, against its rows.
  This segment also measures the residuals `verification` and `output` closed with (`E137`, `E138`, `E146`), through
  the pass's own re-verification and faithfulness audits.
- `Code since the checkpoint` — `0967fd0` spaces arxiv.org requests 15 s apart, so Revise's fetches are slower and may
  exit 4 (`rerun:`) and be run again; the runner's first use of that path.
- `Clusters` — still `not yet reviewed`: the pass does not wait for the user's review (`docs/process.md`, "Cluster
  review"), so the runner records none.

## Iteration 1

### Run

- `Runner` — headless `claude -p`, session `2ff3df9c-8b7c-4c10-80e8-be426441e305`. Prompt: `runs/coverage-1.prompt.md`,
  the earlier segments' with the rows moved to step 7 through Gate `G5`. From the checkpoint above; the code and docs
  at `3bc3427`. 32 turns, about 11 minutes, $2.94.
- `Rows` — `coverage draw` round 1: 10 candidates, seed 1, from the 65 worst-covered of 258 eligible; radius max 0.476.
  One Coverage test dispatch, 132057 tokens, 48 tool uses, 557 s. 3 of 12 candidates changed the output
  (`2606.05168` Gaps, `2610.00779` and `CorpusId:296284183` Conditions), 2 of them drawn: the round does not converge.
  `assign late`: nothing late. Then `H9`, `pending`.
- `Halt` — `CorpusId:296284183`, a recency candidate counted as changing `Conditions`, was refused by `assign add`, "not
  in Semantic Scholar": the local snapshot (release 2026-11-17) lacks it, though Asta dates it 2026-10-01, so this is
  the index's lag, not the paper's date. A counted candidate must become a coreset row (`g4.counted-rows`), and no tool
  removes a sheet row, so Revise could never finish.
- `Collected` — nothing outside the topic's files. `Guards` — refusals of a `cat` and two `$?` (`runs/coverage-1-guard.jsonl`).
  `Report` — `runs/coverage-1-report.md`.

### Findings

- `E150` — `blocker`, reported by the runner: step 7 judged recency candidates before adding them to the pool, and
  covered only a candidate with no ID; one Semantic Scholar does not know can be counted and never become a row. Any
  topic meets it: recency results are the papers an index is likeliest to lack.
- `E151` — `guess`, reported by the runner: step 7 said the recency query runs "as in step 1 (WebSearch", while step 1
  runs recency queries through Asta with its date filter; the agent used Asta.
- `E152` — `guess`: out-of-scope recency results, three here, had no place to go; no row named `rejected.md` at step 7.
  Reported as `minor`, retagged, since the runner and agent each improvised.
- `E153` — `minor`: `H9` chosen over `H3` for the halt, the runner's reasoning sound under "Not `H3`"; tool refusals
  (`cat`, `$?`), each redone.

Spot checks: none run. The halt came before Revise and the audits, and the fix changes how recency candidates are
drawn, so iteration 2 is the round to check.

### Fixes

The user's decision, 2026-12-04, on the auditor's recommendation, for `E150`–`E152` together (`b083727`, reviewed
independently): the recency results taken in Asta's rank order until five are on the sheet; one already a row, a pool
paper or on an earlier sheet skipped; one out of scope rejected with `assign reject`; one in scope added to the pool
with `assign add` before it goes on the sheet; one that cannot enter noted under Open work's `Papers that could not
enter the pool`. `coverage.py judge --recency` refuses a paper not in the pool, and one not new, with tests. Late
papers now include in-scope recency results. Not resumed: the stuck sheet row cannot be removed, so iteration 2 runs
from the checkpoint. Doc sizes: `docs/process.md` 97906 → 98987 B, `docs/dispatch.md` 31195 → 31757 B,
`docs/formats.md` 46916 → 46977 B, `docs/tooling.md` 45646 → 45742 B.

## Iteration 2

### Run

- `Runner` — headless `claude -p`, session `3e728506-89ae-41f1-b8e3-9a3d5d7e9dda`. Prompt: `runs/coverage-2.prompt.md`,
  iteration 1's. From the checkpoint above; the code and docs at `8421dc9`.
- `First leg` — 89 turns, about 51 minutes, $12.26; stopped by the account's usage limit during the judgement audits.
  Kept as `runs/coverage-2-stopped.json`.
- `Resume` — the auditor's first note, copied from `verification`'s, named Verification agents as stopped; stopped by
  the auditor after the runner's first command, a read (its transcript holds no other tool call). The second note,
  `runs/coverage-2-resume.prompt.md`, says so and gives the real state; 14 turns, $14.95 cumulative.
- `Rows` — `coverage draw` round 1; a Coverage test dispatch: the recency query through Asta, four results new and in
  scope entered the pool, the in-scope `CorpusId:296284183` noted under `Papers that could not enter the pool`, the
  out-of-scope rejected. 1 of 14 changed the output (`2606.05168`, Gaps): converged. Revise: Selection, Verification
  and a Condition check for `2606.05168`, joining as `bridge:ai-text-prevalence`, 27 rows; the output revised; the
  Output check round 1, 7 problems, all fixed. The judgement audits: re-verification 19 of 40 cells agree, 18 partly, 3
  differ; faithfulness 12 of 15 supported, 3 partly, 0 unsupported. `G5` passed; `Ended: finished (F1)`.
- `Dispatches` — 8: Coverage test 225408 tokens (75 tool uses, 1793 s); Selection 73092; Verification 104832;
  Condition check 59110; Output check 159588; Re-verification 117286; Judgement audit stopped, 45559; Judgement audit
  again, 112902.
- `Collected` — nothing outside the topic's files. `Guards` — 8 refusals (`runs/coverage-2-guard.jsonl`). `Report` —
  `runs/coverage-2-report.md`.

The fixes, as met:

- `E150`–`E152` — met: every recency candidate was new, in scope, and in the pool before the sheet; the one Semantic
  Scholar lacked was noted, not counted; the out-of-scope were rejected. The stopped-agent rule, met again.

### Findings

- `E154` — `guess`, reported by the runner, Revise's dispatches: the Selection brief does not say which of its
  hand-overs apply in Revise (the frontier candidates, the seeds); and no `Tokens` form names a Revise dispatch, as
  step 6's now does.
- `E155` — `guess`, reported by the runner: an Output check problem whose fix lies in an evidence file, which only a
  verifying agent writes. The runner toned the output down to what the recorded quotes support, rather than dispatch
  Verification; step 6 says to verify only "where the row itself is wrong".
- `E156` — `minor`: a recency result rejected on an earlier step was rejected again, a duplicate in `rejected.md`, since
  step 7's "not new" list omits earlier rejections; the recency query run at three limits, the sheet recording only the
  last; two Open work items joined on one line by the runner's edit, caught by itself; a doubled `Tokens` entry the
  runner could not explain and reduced to one, not from the auditor's stopped resume, whose transcript shows one read;
  tool refusals, each redone.

Spot checks:

- Every coverage verdict, 14, against the candidate's abstract through Asta, by an agent
  (`/tmp/auditor-mc/coverage-2-verdicts.md`, sha256 `2510b042…`): 12 agree, 2 borderline, none wrong. The counted
  `2606.05168` is the weakest: it feeds prevalence into an epidemic model, not into the accumulation theory the gap names,
  and the revised output keeps the gap's claim. A stricter reading gives K = 0, with `F1` either way. `2410.07302`, a
  `no change`, fills its gap in part as much: the two should be judged alike. The `Coverage test` line matches the sheet.
- The pass's own faithfulness sample, 15 verdicts, checked again, with the re-verification's 3 `differ` cells and every
  sentence Revise changed (`/tmp/auditor-mc/coverage-2-output.md`, sha256 `a25b51f5…`): the auditor's checker differs
  on 3 of 15 verdicts, one each way and one a reading of an `abstract` row; of the `differ` cells, the survey is right
  on two and the re-verification on `2611.01059`'s `method name` ("entropy matching"); the suspected missing "single
  seed" is not missing. Of the sentences Revise changed, two are overstated ("runs between clusters", where it runs
  within one too; a regression said to calibrate the model, where it sets one rate) and none wrong.
- Against the residuals `verification` and `output` closed with: the pass's re-verification finds 3 of 40 cells
  differing, one a verification miss (`2611.01059`'s method name), and its faithfulness finds 0 of 15 unsupported;
  the auditor's checks find mild overstatements in changed sentences, no worse than `E146`.

### Fixes

The user took the recommendation on 2026-12-07 (`f2e4b8a`, docs only, not reviewed independently, given its size):

- `E154` — Revise's Selection gets step 4's hand-overs but the frontier candidates and seeds, plus each counted paper;
  a `Tokens` entry in step 5, 6 or 7 names the step and paper, such as `Selection <cluster id> Revise 1 <id>`.
- `E155` — an Output check problem needing a quote the evidence lacks tones the output down to what is quoted; only a
  claim a target turns on is worth a Verification dispatch for that row.
- `E156` — a recency result already in `rejected.md` is skipped as not new.

Doc sizes: `docs/process.md` 98987 → 99306 B, `docs/dispatch.md` 31757 → 31997 B.

### Result

Converged, by the user's decision of 2026-12-07: `G5` passed and the pass ended (`F1`); every spot check found no wrong
verdict, and the misses in the sentences Revise changed are no worse than `output`'s residual (`E146`). The checkpoint
is iteration 2's end, tagged `sim-checkpoint-model-collapse-coverage`. With this, every segment has converged; the
whole-pass confirmation run follows (`docs/audits.md`, "Confirmation runs").
