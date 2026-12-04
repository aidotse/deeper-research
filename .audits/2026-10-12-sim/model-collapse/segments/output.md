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
