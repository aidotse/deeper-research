# Runner report: pass of 2026-12-08, `model-collapse`, stopped at halt `H12` (step 7, Revise of coverage round 1)

This segment ran step 7 from `Draw the coverage sample`, through the coverage test and into Revise. The usage limit stopped it once, during Revise's Verification. It ends at a new halt, `H12`, which is `pending`. Gate `G5` was not reached.

## Rows run

1. Before the first row: the harness reported that `outputs/model-collapse.md` had changed on disk since step 6, last written 2026-12-10 10:35, though you said nothing had changed. I took it as the current state, as the harness note asks. The check printed `OK`, with 23 cited IDs. I could not tell what changed without git diff, which this run's setup forbids.
2. `7 Draw the coverage sample`. `coverage.py draw model-collapse 1` wrote `coverage-1.md`: 10 candidates, seed 1, from the 68 worst-covered of 272 eligible pool papers. The coreset's radius is max 0.500, p90 0.211. Done when: met (exit 0).
3. `7 Coverage test`. One `survey-pass` "Coverage test" dispatch.
   - It ran the recency query through Asta, from 2026-06-08 to 2026-12-10, and recorded it on the sheet. One in-scope result, `2608.22118`, entered the pool and the sheet.
   - It rejected 46 results as out of scope. It added 4 to Open work's `Papers that could not enter the pool`.
   - It judged all 11 candidates and pasted the `Coverage test` line. 3 of the 11 changed the output, with a bound of 61% at 95% confidence on the 10 drawn: `2610.22467` (Assumptions), `2512.12381` (Conditions) and `2601.15417` (Conditions). No new cluster was proposed.

   Done when: met. `coverage.py line` printed the line.
4. `any After every dispatch` and `7 Late papers` (one row here). `assign.py late` fetched and assigned `2608.22118` to `llm-self-consuming-loops`. It printed `Pool: 296 papers` and the `Late papers` line, which I pasted. There was no `RECLUSTER:`. I wrote `Tokens`. The check then failed only `g4.counted-rows`, which is Revise's open work. Done when: met (exit 0).
5. `7 Revise`, `Selection`, for the clusters of the counted papers, in blocks paired in table order. Two `survey-pass` "Selection" dispatches ran in parallel:
   - `2512.12381` became `fringe` in `recursive-training-theory`, not the proposed `frontier`;
   - `2610.22467` became `frontier` in `llm-self-consuming-loops`;
   - `2601.15417` became `frontier` in `self-consuming-generative-models`, not `dissent`.

   No demotions. After the dispatches: `bib.py` (26 entries), the 3 `Rows needing verification`, `Coreset: 26 rows`, and `Tokens`.
6. `7 Revise`, step 5's `Fetch the full texts`. `fulltext.py --abstract` fetched the 3 new rows, all as HTML. No bibliography check by hand was needed.
7. `7 Revise`, step 5's `Characterise and verify`. Two Verification dispatches, one per block, were stopped by the usage limit. I re-dispatched both, and both returned with all 3 rows `full-text`.
   - `2610.22467` and `2512.12381` were verified with conditions added, and no selection error.
   - `2601.15417` was verified, with an unsure selection error: the input's `exclude` on self-training for capability gains may cover it.

   I removed the 3 `Rows needing verification` items, wrote the `Selection errors` item and `Tokens`, and the check printed `OK`.
8. `7 Revise`, step 5's `Check conditions`. Two dispatches, one per block, added conditions to all 3 rows and fixed no contradictions. They returned 14 `Unbacked phrases`, which I wrote, with `Tokens`. The check printed `OK`.
9. `7 Revise`, step 5's `Replace uncheckable rows and selection errors`. No row is uncheckable. The `exclude` selection error on `2601.15417` is `H12`, recorded in `Halts` with `pending`. Done when: not met, since `Selection errors` still holds that item.
10. Not run: Revise's `Bibliography, checks and sheets`, its step 6 rewrite of the output and its Output check, `End the round` (round 1 did not converge, so round 2 would follow), and Gate `G5`.

## Stalls, guesses, improvisations and tool failures

- `7 Revise`, `Characterise and verify` — `blocker`, the usage limit, not a halt. Both Verification agents were stopped. What I found on disk for each:
  - `Verification recursive-training-theory+llm-self-consuming-loops Revise 1`: nothing. No evidence file for `2512.12381` or `2610.22467`, and both rows still `abstract`.
  - `Verification ai-text-prevalence+self-consuming-generative-models Revise 1`: nothing. No evidence file for `2601.15417`, and its row still `abstract`.

  What I did instead: I recorded both as `stopped: unreported`, since no counts came back, and re-dispatched each whole brief, telling the new agent that nothing was on disk.
- `7 Revise`, `Replace uncheckable rows and selection errors` — `guess`. Halting on a counted paper. `2601.15417` was counted by the coverage round, and Revise "never demotes" a counted paper. Step 5 still sends an `exclude`-covered row to `H12`, and says the halt must state that a coverage round counted it. So I halted. Another agent might have read "never demotes a counted paper" as settling the doubt in favour of keeping the row, given that the verifier was unsure.
- `7 Revise`, `Replace uncheckable rows and selection errors` — `guess`. Order. I ran `Check conditions` before recording `H12`, since it does not depend on the decision. That is as at step 5 in the earlier segment.
- `7 Revise`, `Selection` — `guess`, the agent's. `2512.12381` went in as `fringe`, because step 7's list puts `fringe` before `frontier`, although it is not on `fringe-sheet.md`'s top-score list. The fringe count is now 9, inside the quota of 5 to 10. `2601.15417` went in as `frontier`, not `dissent`, because the cluster's central claim already allows a corrected loop to stay stable.
- `7 Coverage test` — `guess`, the agent's. It named its closest calls, all judged `no change`: `2605.04266`, `2610.07237`, `2501.03937`, `2509.25135` and `2608.22118`. On another reading, `2605.04266` or `2610.07237` would raise K to 4. It also rejected `CorpusId:296628896` on a judgement call, and judged `CorpusId:291021654` from its `tldr`. It ran the same recency query three times; the third run was only to count results, and returned the same papers.
- `7 Coverage test` — `minor`. The pasted `Coverage test` line carries `[abstract-only]` after `2610.22467`, as `coverage.py line` printed it from the agent's reason. The check accepts it.
- `—` — `minor`. The change the harness reported to `outputs/model-collapse.md` (row 1) is unexplained. I did not undo or inspect it beyond the check.

## Halts and waivers

- `H5`, `H7`, and the first `H12` — as you decided on 2026-12-09 and 2026-12-10.
- `H12`, the second — `pending`. In Revise of coverage round 1, verification reports that the input's `exclude` on "self-training for capability gains" may cover `2601.15417` (Ambient Dataloops, `frontier` in `self-consuming-generative-models`), marked unsure.
  - For leaving: the paper's own framing is a gain, "Ambient Dataloops achieve state-of-the-art performance".
  - For staying: it measures degradation past a denoising limit, a "madness regime" where "performance degrades significantly", and guards against it.

  Round 1 counted it under `Conditions`. If it leaves, its verdict is judged again, and its `frontier` role is offered to Selection once. No fringe quota is affected. The decision needed: does the paper leave the pool?
- No waivers.

## Dispatches

Each dispatch below used the brief form of `docs/dispatch.md`: topic, job, step, `Scope:`, and `Handed over:`.

| dispatch | handed over | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| Coverage test round 1 | the round, the sheet path with its draw facts, the `Recency window` extended to 2026-12-10, the output path and targets | 212626 | 64 | 1229392 ms |
| Selection, rtt+llm, Revise 1 (2512.12381, 2610.22467) | each counted paper with its `Coverage test` reason verbatim and a proposed role, alignments, check lines, `Dimensions`, `exclude` | 108277 | 27 | 278609 ms |
| Selection, scgm, Revise 1 (2601.15417) | the same, for its one paper | 83509 | 18 | 440212 ms |
| Verification, rtt+llm, Revise 1, stopped | its two rows, fetch status, Selection's note, `Dimensions`, `exclude` | unreported | — | — |
| Verification, ai+scgm, Revise 1, stopped | its one row, the same | unreported | — | — |
| Verification, rtt+llm, Revise 1, re-dispatched | the same, plus that nothing was on disk | 121666 | 37 | 213920 ms |
| Verification, ai+scgm, Revise 1, re-dispatched | the same, plus that nothing was on disk | 108245 | 29 | 163532 ms |
| Condition check, rtt+llm, Revise 1 | its two rows | 63760 | 20 | 104555 ms |
| Condition check, ai+scgm, Revise 1 | its one row | 54861 | 16 | 79122 ms |

## Reading

- `grep` of the Pool table for the counted papers' clusters, and of the survey's `Coverage test` line, to brief Selection.
- `ls` of `graphs/model-collapse/evidence/`, and the Coreset's `source` cells, to see what the stopped agents left.
- `stat` of `outputs/model-collapse.md`, after the harness reported a change.
- I did not read git history or list `.git/`, and I read nothing outside this directory.

## Outside calls

None. I made no direct calls to Asta, WebSearch or WebFetch in this segment.
