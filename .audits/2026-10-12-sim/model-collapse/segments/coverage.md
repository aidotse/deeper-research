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
