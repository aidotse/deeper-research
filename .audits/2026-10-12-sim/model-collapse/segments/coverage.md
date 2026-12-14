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

## Whole-pass confirmation

The confirmation run's last segment (`plan.md`, "Whole-pass confirmation", for the setup), continuing the same runner
session from the pause after step 6's "Check the output".

### Run

- `Runner` — session `d252e906-4a55-448b-a34a-d149b36d05b1`, six legs: `runs/whole-1-go-6.prompt.md` (stopped by the
  usage limit in Revise 1's Verification); `runs/whole-1-coverage-resume.prompt.md` (ended at the second `H12`);
  `runs/whole-1-h12-2.prompt.md` (ended at the third `H12`); `runs/whole-1-h12-3.prompt.md` (stopped by the usage
  limit after 3 turns, no agent running); `runs/whole-1-coverage-resume-2.prompt.md` (`G5` passed, checked again by the
  auditor in the copy). JSON `runs/whole-1-coverage{,-2,-3,-4,-5}.json`; reports `runs/whole-1-coverage-h12-report.md`,
  `runs/whole-1-coverage-h12-3-report.md`, `runs/whole-1-coverage-report.md`. The session's cost through `G5`, $119.48
  cumulative.
- `Round 1` — 10 drawn of 68 worst-covered (272 eligible), radius max 0.500; the recency query through Asta, one
  in-scope result (`2608.22118`) into the pool before the sheet, 46 rejected, 4 to Open work; 3 of 11 changed the
  output (`2610.22467` Assumptions, `2512.12381` and `2601.15417` Conditions), bound 61%, no new cluster: not
  converged. Revise: Selection (`fringe`, `frontier`, `frontier`), the fetch, Verification (stopped, re-dispatched),
  Condition checks, `H12` on `2601.15417`, the output revised, Output check round 1, 13 problems fixed, one rejected.
- `Round 2` — 10 drawn of 66 (262 eligible), radius max 0.501; 5 recency results into the pool; 1 of 15 changed the
  output (`2605.15219`, Conditions), bound 39%: converged. Revise: Selection (`frontier`), Verification, Condition
  check, `H12`, the output revised, Output check round 2, 3 fixed and 1 rejected.
- `Audits` — re-verification 21 of 40 cells agree, 18 partly, 1 differs; faithfulness 14 of 15 supported, 1 partly, 0
  unsupported. `Ended: finished (F1); round 2: 1 of 15, bound 39%; radius 0.501, p90 0.174; 2 rounds; 27 rows`. Pool
  301, 6 late papers (2%), no recluster.
- `Dispatches` — 17: Coverage test 212626 and 227965; Selection 108277, 83509 and 90428; Verification two stopped
  (`unreported`), 121666, 108245, 110954; Condition check 63760, 54861, 65350; Output check 177722 and 171607;
  Re-verification 129408; Judgement audit 121014.
- `Collected` — nothing outside the topic's files. `Guards` — 58 refusals over the whole run
  (`runs/whole-1-coverage-guard.jsonl`), each redone.

The `H12`s, decided by the auditor under the user's delegation of 2026-12-10 (`runs/whole-1-h12-2.prompt.md`,
`runs/whole-1-h12-3.prompt.md`): `2601.15417` (Ambient Dataloops) and `2605.15219` (NOVA) stay; each builds or studies
a loop to see where it degrades, which the self-training `exclude` ("the question is the gain rather than whether the
model degrades") leaves in.

Fixes met: `E150`–`E152`, `E156` (recency results new, in scope, in the pool before the sheet, the rest rejected or
noted); `E154` (Revise's Selection hand-over and `Tokens` names); `E155` (Output check fixes toned down to the
evidence); the Output check after each Revise; the stopped-agent rule.

### Findings

- `E165` — `guess`, reported by the runner: an unsure `exclude` selection error on a paper the coverage round just
  counted halts the pass (`H12`), though Revise "never demotes" a counted paper. Two of this run's three `H12`s in step 7
  were such, both on the self-training `exclude`, both kept; each cost a leg. The spec leaves open whether the counting
  settles the scope doubt.
- `E166` — `minor`, reported by the runner: `outputs/model-collapse.md` reflowed between the runner's own edits (three
  edits failed on stale text, and the harness reported the file changed); the auditor found it byte for byte the step 6
  version at the first report. The source is `UNVERIFIED`, likely a hook formatting `outputs/` on write.
- `minor`, as the runner reported them: the legend's removed fringe row not cited, rejected twice with a reason; a
  second `Late papers` batch on the same line after `; `; an Asta rate error that succeeded on retry not logged; a
  verifier replacing a `selected because` quote from another version of the paper (`E163`'s neighbour); the `Clusters`
  line's `reviewed by user` beside Open work's unreviewed cluster (from `clusters`).

Spot checks:

- Every coverage verdict, 26 over both rounds, against the candidates' abstracts through Asta, by a blind agent
  (`/tmp/auditor-mc/whole/coverage-verdicts.md`): 25 agree, 1 borderline (`2605.04266`, `no change` holds on scope,
  its reason mapped to the wrong rows), 0 wrong. All four counted papers hold.
- The pass's faithfulness sample, 15 verdicts checked again (`/tmp/auditor-mc/whole/coverage-output.md`, part A): 14
  hold; on `S11` the pass is over-conservative (`partly` for a supported sentence). Not blind: `faithfulness.md` prints
  the pass's verdict beside each sentence.
- Every sentence Revise changed, against its rows (part B): 25 judged, 23 faithful, 1 overstated, 1 unsupported, 0
  wrong, both checked by the auditor in the full texts: L91–92 states as the cause of `2610.22467`'s amplification what
  its authors call "only … an initial hypothesis" (L193); L214's "The decline is not always immediate" for `2311.16822`,
  where correctness drops at once "in every data cycle" and then recovers (L139).
- Against the residuals: the pass's re-verification finds 1 differing cell of 40 (3 in iteration 2); its faithfulness
  0 unsupported of 15; Revise's sentences 2 slightly off in 25, below `E146`'s 3 in 10.

### Result

No `blocker`. The pass ended `finished (F1)`, and every spot check found no wrong verdict. Tagged
`sim-confirm-model-collapse-coverage`.

### Fixed after the run

- `E165` — `6771e85`, as the user approved on 2026-12-11: an `(unsure: …)` `exclude` selection error on a paper a
  coverage round counted does not halt; it waits under `Selection errors`, and the main session puts it to the user at
  the end of the pass, recording the decision as `H12`. A sure one still halts. Step 5's row of the order of operations
  allows that one item at its end. `docs/process.md`, step 5, "Cluster review" and the order of operations. Extended by
  the user on 2026-12-14, as the auditor recommended, to an unsure `Topic` selection error (`E164`) on a counted paper.
- `E166` — found, and closed with no change: the reflow is the project's own `Stop` hook (`.claude/settings.json`),
  which runs `mdformat` on `docs/*.md` and `outputs/*.md` whenever a turn of the main session ends. In the runner's
  transcript (session `d252e906-…`, lines 1582–1625): a whole-file `Write` of `outputs/model-collapse.md` at 10:34:28,
  the turn's end at 10:35:01, the hook at 10:35:03, and at the next leg's start the harness's "changed on disk". The
  hook's `mdformat`, run on an exact copy of what the runner wrote, rewraps 135 of its lines. `docs/tooling.md`,
  "Formatting", says it leaves alone "the files agents may be editing at that moment (surveys and sheets)"; in steps 6
  and 7, agents edit `outputs/<topic>.md`. Closed by the user's decision of 2026-12-14, on the auditor's revised
  recommendation: only the main session edits the output, and the hook runs after its turn ends, so no edit is lost;
  `mdformat` only rewraps, and the cost is a failed `Edit` read again, three times in this run.
