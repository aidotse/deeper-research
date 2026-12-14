# Segment `output`

Step 6: the output, ending at the plain `deeper_research/check.py <topic>` after the "Write the output" row
(`docs/audits.md`, "Segments"). Starting state: checkpoint `sim-checkpoint-model-collapse-verification` (`9443e1c`): the
survey through step 5, `G0`–`G4` passed, 25 rows in 4 clusters, 24 `full-text` and the unfetchable `fringe`
`CorpusId:286833714` `abstract`: 4 `anchor`, 4 `frontier`, 8 `dissent`, 9 `fringe`, no `bridge`. The full texts,
sheets and viewer are copied to `runs/checkpoints/verification/`.

What differs from the earlier segments:

- `No subset` — the output is one document written from all the rows, so every iteration runs the whole step.
- `Spot checks` — about ten sentences of the output, drawn at random by script, each against the rows it cites and
  their evidence (`docs/audits.md`, "Spot checks per segment"), and every `[abstract-only]` marker against the one
  `abstract` row.
- `Spec since the checkpoint` — `E139`'s fix (`0f76b04`) postdates the survey, so its Open work has no
  `Unbacked phrases` heading; step 6's rule for that heading has nothing to act on in this segment.

## Iteration 1

### Run

- `Runner` — headless `claude -p`, session `5d806aeb-5de8-4833-9306-d152ebbb0e66`. Prompt: `runs/output-1.prompt.md`,
  the confirmation runs' with the stopping row moved to step 6's "Write the output". From the checkpoint above; the code
  and docs at `9443e1c`. 57 turns, $2.43, no dispatch, no halt, no outside call.
- `Output` — `outputs/model-collapse.md`, 311 lines: a legend, `Landscape`, `Assumptions`, `Gaps`, `Conditions` (the
  input's added target), `Questions`, `Reading`. It cites all 25 rows; the one `abstract` row carries `[abstract-only]`
  at each of its six citations. The plain check: `OK`, noting that abstract-sourced paper. The runner checked the
  claims against the rows itself and fixed about a dozen; no independent reader.
- `Collected` — only `outputs/model-collapse.md` and the report written. `Guards` — 1 refusal, a `sed | cut` read of
  the survey (`runs/output-1-guard.jsonl`). `Report` — `runs/output-1-report.md`.

### Findings

- `E141` — `silent`, found by spot check: of ten cited sentences drawn at random by script (`random.Random(20261204)`
  over the 82 sentences that cite an ID; `/tmp/auditor-mc/output-1-sample.md`), checked by an agent against the rows,
  evidence and full texts (`/tmp/auditor-mc/output-1-check.md`, sha256 `4747e27d…`), six are faithful, and four have one
  clause wrong or overstated:
  - "local stability around a fixed point (2610.09409)" given as an assumption; the paper assumes a fixed point and
    local regularity, and derives the stability: "Assuming such a fixed point exists, we derive sufficient conditions
    for the stability" (L26), "The above assumptions characterize the local regularity" (L114);
  - "The exceptions use both [text and images] as testbeds" names three rows; a fourth, `2305.17493`, has `modality`
    `multiple` too;
  - "The data intermediary works only given full information" (`2606.12260`); the paper shows it works given full
    information (L26), not only then;
  - "a spectral radius below 1 (2610.09409)" listed among the conditions that avoid collapse; it gives local stability,
    with diversity at the fixed point still bounded by "a collapse coefficient" (L222).
  Outside the sample: a sentence citing no row (L252, "Today's web mixes generated with real data rather than
  replacing it"); and the legend's "Four candidate papers could not enter the pool, … so they were never screened",
  where the `Expansion` line counts a further 188 candidates unscreened for want of an abstract, and its claim that a
  mitigations cluster would have held more papers, which nothing in the survey states. The auditor checked the two
  `wrong` verdicts against the texts and the rows. The runner's own reading found about a dozen such mismatches and
  fixed them; nothing after it reads the output until step 7's faithfulness sample, which measures, after Revise.
- `E142` — `guess`, reported by the runner: the input's second seed, `2404.01413`, is in the pool but has no coreset
  role, while the input asks for "both sides represented". `docs/formats.md` says an output needing a claim not in the
  survey adds the paper to the coreset "in a role"; the anchor is taken, the paper is not recent, and it supports its
  cluster's claim, so no role fits. The runner described it in the legend without its ID. Any topic whose seed is not
  its cluster's in-degree leader meets it.
- `E143` — `guess`, reported by the runner: `Assumptions` is to be ranked "by likelihood and feasibility", neither
  defined. The runner ranked by the verified dissent against each assumption and the cost of a test, and said so.
- `E144` — `guess`, reported by the runner: what the legend holds beyond the marker and the halts. The runner added the
  papers that could not enter the pool (miscounted, `E141`) and that the output precedes the coverage test.
- `E145` — `minor`: the legend's place. `docs/formats.md`'s "Every output opens with a short legend" did not stop a
  first draft under a `## Legend` heading, which the check failed twice; the rule that it comes before the first `##`
  is in `deeper_research/check.py` only. Also: the runner read the harness's saved `--print Coreset` printout outside
  the copy; lines over 120 characters left for `mdformat`.

Not findings: the survey's own inconsistency the checker found, `H5`'s "0.75 rounded" against the Clustering line's
0.72, belongs to the `clusters` segment's record, which converged; noted for the whole-pass run.

### Fixes

The user took all four recommendations on 2026-12-04:

- `E141` — a step 6 row and brief, "Output check": a fresh `survey-pass` agent reads every sentence against the rows it
  cites, their evidence and the log, and returns each problem by verdict (`overstated`, `contradicted`, `unbacked`,
  `uncited`, `unmarked`, `uncounted`, `absence`); the main session fixes or rejects each, logged in a new `Output check`
  line. It runs after step 6 and again after each Revise. The `output` segment now ends after this row.
- `E142` — every input seed in the pool with a cluster joins the coreset at step 4: in `anchor`, `frontier` or
  `dissent` only where that role's own test picks it, else as an extra `frontier`, never standing in for a required
  role; a seed without a cluster goes under `Papers that could not enter the pool`; an uncheckable seed is not replaced.
  A step 4 rule: this segment's checkpoint predates it, so the runner will meet the missing seed again here; the
  whole-pass run tests it.
- `E143` — `Assumptions`: most likely first, by how direct and general the evidence is, never by counting rows; ties by
  feasibility, the most testable with the coreset's methods first.
- `E144` — the legend: above the first `##`, holding the marker, what each halt left missing, and whether the output
  precedes the coverage test or which Revise it follows; any count copied from a named log line. `E145`'s place rule
  with it.

An independent review of the draft found a seed able to stand in for a required frontier, seeds with no cluster,
seed rows demoted at step 5, the check leaving no trace and no way to reject a false flag, its rerun after Revise
unclear, verdicts missing for half its problems, and the ranking's direction unstated; all fixed before the commit, not
reviewed a second time. In `68f7a89`, docs only. Doc sizes: `docs/process.md` 94921 → 96958 B, `docs/dispatch.md`
28868 → 30908 B, `docs/formats.md` 45651 → 46719 B, `docs/audits.md` 36122 B, unchanged.

## Iteration 2

### Run

- `Runner` — headless `claude -p`, session `95722250-12d4-486e-a698-d298d42792e9`. Prompt: `runs/output-2.prompt.md`,
  iteration 1's with the stopping row moved to "Check the output". From the checkpoint above; the code and docs at
  `b4625c3`. 69 turns, $7.65, no halt, no outside call.
- `Seed` — finding `2404.01413` outside the coreset, the runner used step 6's rule that a paper the output needs is
  added and verified first, and the new "Sizing" rule for its role: Selection, the fetch, Verification and a Condition
  check, one row; it joined as an extra `frontier`, "an input seed". 26 rows. Its 40 quote parts are verbatim.
- `Output` — 329 lines; the Output check returned 20 problems, all fixed, none rejected (`Output check: 20 problems
  returned, 20 fixed, 0 rejected`). The plain check: `OK`.
- `Dispatches` — 4: Selection 95168 tokens (21 tool uses, 365 s); Verification 93670 (26, 163 s); Condition check 62181
  (14, 93 s); Output check 160610 (45, 246 s).
- `Collected` — nothing outside the topic's files. `Guards` — 6 refusals (`runs/output-2-guard.jsonl`): `cat` on the
  input, a `$?`, an empty heredoc sent by mistake. `Report` — `runs/output-2-report.md`.

The fixes, as met:

- `E141` — the Output check ran and fixed 20 problems; the sample below still finds three. In part.
- `E142` — met in effect: the runner found and followed the seed rule, from step 6, since this checkpoint predates it.
- `E143` — met: the ranking states its basis. `E144` — met: the legend holds the three things, each count from a named
  log line (one sentence beyond them, from the `Clustering rationale`).

### Findings

- `E146` — `silent`, found by spot check: of ten cited sentences drawn at random (`random.Random(20261205)` over 76;
  `/tmp/auditor-mc/output-2-sample.md`), checked by an agent (`/tmp/auditor-mc/output-2-check.md`, sha256 `fffd68a6…`),
  seven are faithful and three are not:
  - "`ai-text-prevalence` holds measurements … Wikipedia (2503.02879)": that row sits in `llm-self-consuming`. The
    Output check reads rows, not which block they sit in.
  - "perplexity goes from 20 to 28 points (2305.17493)": the paper, "losing some performance – from $20$ to $28$
    perplexity points" (L263), a loss of 20 to 28 points, not a value; the row has the same reading, so this is
    verification's residual (`E138`), which no output check can catch.
  - "built on large-sample expansions (2305.17493)": only its Gaussian case is; the row has it right. Overstated.
  Outside the sample, from the full read: "2404.01413 proves" the replace result, which the paper credits to Dohmatob et
  al. (L198). Against iteration 1's four of ten, three; the kinds are no worse: a misplaced row, a misread number from
  its row, two overgeneralisations. The auditor checked the misplacement and the perplexity reading against the survey
  and the text.
- `E147` — `guess`, reported by the runner, a step 6 addition to the coreset: no step says the sheets are rewritten,
  which step 7 reads, so the runner borrowed step 5's row; no form for the `Tokens` names of step 6's dispatches; and no
  gate checks that every input seed is a coreset row, the runner suggesting one for `G3`. Any topic whose output needs a
  paper the coreset lacks meets the first two.
- `E148` — `guess`, reported by the runner: the legend's count rule names log lines only, while "one coreset row is in
  that state" lives in Open work and the coreset; the runner removed the count. And the ranking's tie-break can leave a
  tie: two assumptions both `medium` likelihood, `high` feasibility, ordered without a reason.
- `E149` — `minor`: reported as `guess` and retagged, each settled by the rule its report cites: `Unbacked phrases` left
  when no claim rests on them (`docs/formats.md`, the heading); a flagged sentence deleted rather than reworded; the
  `Output check` line without a bracket when none was rejected (its form puts reasons only for rejected problems). Also:
  `2404.01413`'s `regime` `accumulate`, where the input's `mixed` fits a paper whose main result compares regimes, as
  `2307.01850`'s and `2311.16822`'s rows read it, a topic definition the auditor settles: `mixed`, noted for the
  whole-pass run; tool refusals, each redone; the clusters still unreviewed by the user, as the run had none.

### Fixes

The user took all three recommendations on 2026-12-04, `E147`'s both parts:

- `E146` — the Output check also flags a sentence that places a cited row in a cluster other than its `Coreset`
  section's (a `bridge:<id>` row belongs to both), as `contradicted`. The rest is recorded as the measured residual,
  about three sentences in ten with one clause off, one of them inherited from its row, which step 7's faithfulness
  audit measures at `coverage`. No further output iteration, by the user's decision.
- `E147` — code, `a5d9d52`: `g3.seeds` in `deeper_research/gates.py`, which fails when an input seed in the
  `Orientation` line is neither in the pool nor under `Papers that could not enter the pool`, or has a cluster and is
  not a coreset row; a seed named by its CorpusId is matched to the pool record carrying it. Two fault variants and a
  passing case in `tests/gates/test_faults.py`; `uv run poe test` 338 passed. On this survey: passes now, and fails the
  `verification` checkpoint, where `2404.01413` was missing. Docs: a step 6 addition runs Selection, step 5's rows and
  its "Bibliography, checks and sheets" row, with a `Tokens` form whose name holds no colon; a seed row that loses its
  role stays as an extra `frontier`.
- `E148` — a legend count may come from `deeper_research/check.py`'s printout, which the Output check now reads; a full
  tie in the ranking keeps the order in which the output first names the assumptions, marked tied.

An independent review of the draft found a `Tokens` example a CorpusId would break (`g5.end-lines`), seeds in another
ID form or missing from the pool passing silently, a demoted seed failing the gate with no way out, the cluster test
flagging bridge rows, and the check unable to see the printout it was to trust; all fixed before the commit, not
reviewed a second time. Doc sizes: `docs/process.md` 96958 → 97539 B, `docs/dispatch.md` 30908 → 31195 B,
`docs/formats.md` 46719 → 46916 B, `docs/gates.md` 12882 → 12985 B.

### Result

Converged, by the user's decision of 2026-12-04, after one tweak and with a measured residual (`E146`): the plain check
passes, every finding has its fix in the spec, and the misses that remain are no worse in kind than iteration 1's. The
checkpoint is iteration 2's survey and output, tagged `sim-checkpoint-model-collapse-output`: 26 rows, the seed
`2404.01413` among them. `E147`'s and `E148`'s fixes are untested in a run; the whole-pass run tests them.

## Whole-pass confirmation

The confirmation run's sixth segment (`plan.md`, "Whole-pass confirmation", for the setup), continuing the same runner
session from the pause after `G4`.

### Run

- `Runner` — session `d252e906-4a55-448b-a34a-d149b36d05b1`, resumed by `runs/whole-1-go-5.prompt.md`: 18 turns, about 7
  minutes; $81.66 cumulative. Report `runs/whole-1-output-report.md`.
- `Rows` — the output written from the rows alone, with a legend naming `H5`, `H7` and `H12` and the 0% `abstract`
  share; one Output check, 120387 tokens, 20 problems (8 `contradicted`, 12 `overstated`), all fixed, none rejected;
  `Output check: 20 problems returned, 20 fixed, 0 rejected`. The plain check passes (checked again by the auditor in
  the copy).
- `Collected` — nothing outside the topic's files. `Guards` — `runs/whole-1-output-guard.jsonl`.

Fixes met: the Output check (`E141`, `E146`) and its log line; `Unbacked phrases` (`E148`), all 49 avoided rather than
relied on; `E163`'s wrong clause in `2611.08892`'s `selected because` not relied on.

### Findings

`minor` only, as the runner reported them: a 66.5 KB printout that the harness saved outside the copy, left unopened and
printed again block by block; all 49 `Unbacked phrases` avoided rather than checked, which the spec allows; three fixes
the checker called judgement calls made rather than rejected; the fixes not read again by a second reader until the
Output check after Revise, as the spec has it; `2307.01850`'s cell wording, which the output now avoids (the same point
as the verification spot check's error).

Spot check: ten cited sentences drawn at random by script (`random.Random(20261210)` over the 90 sentences that cite
an ID, paragraphs joined; `/tmp/auditor-mc/whole/output-sample.md`), checked blind by an agent against the rows, the
evidence and the full texts (`/tmp/auditor-mc/whole/output-check.md`): 10 faithful, 0 overstated, 0 wrong, 0
unsupported. The closest call: `2606.13732`'s collapse under biased selection stated without its Gaussian condition in
that sentence, which an earlier sentence of the output gives. Against `E146`'s residual, about 3 slightly-off sentences
in 10: none here.

### Result

Clean. Tagged `sim-confirm-model-collapse-output`.
