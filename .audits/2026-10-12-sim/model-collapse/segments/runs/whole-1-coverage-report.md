# Runner report: pass of 2026-12-08, `model-collapse`, ended at Gate `G5` (finished, `F1`)

This segment covers step 7, from `Draw the coverage sample` to Gate `G5`, which passed. It spans five sessions: two usage-limit stops, and two halts on `H12` decided by the auditor for the user. The pass ended `finished (F1)` after 2 coverage rounds, with 27 coreset rows, all `full-text`.

## Rows run

1. Before step 7: the harness reported that `outputs/model-collapse.md` had changed since step 6. It reported this twice more later. You confirmed the file was byte for byte what I left, and my later failed edits fit a reflow of line wrapping. The check passed each time.
2. `7 Draw the coverage sample`, round 1. 10 candidates, seed 1, from the 68 worst-covered of 272 eligible pool papers. Radius max 0.500, p90 0.211. Done when: met.
3. `7 Coverage test`, round 1. One `survey-pass` dispatch.
   - The recency query ran from 2026-06-08 to 2026-12-10. It added 1 pool paper, `2608.22118`, rejected 46 results, and added 4 items to Open work.
   - 3 of the 11 candidates changed the output: `2610.22467` (Assumptions), `2512.12381` and `2601.15417` (Conditions). Bound 61%. No new cluster.

   Done when: met.
4. `7 Late papers`, round 1. `assign.py late` assigned `2608.22118` to `llm-self-consuming-loops`. Pool: 296 papers. Done when: met.
5. `7 Revise`, round 1.
   - `Selection`: two dispatches placed `2512.12381` as `fringe` and `2610.22467` and `2601.15417` as `frontier`, with no demotions. I ran the bib (26) and set `Coreset: 26 rows`.
   - Fetch: all three as HTML.
   - `Verification`: two dispatches, stopped by the usage limit, then re-dispatched; all three rows `full-text`. `2601.15417` was reported as an unsure `exclude` selection error.
   - `Check conditions`: two dispatches. They added conditions and returned 14 `Unbacked phrases`.
   - `Replace ... selection errors`: `H12` on `2601.15417`, pending. The auditor decided for the user: it stays. I removed the item.
   - `Bibliography, checks and sheets`: all exit 0.
   - Step 6: I revised the output with the three rows. `Output check round 1` returned 13 problems and one borderline note; I fixed all 13 and rejected the note.

   The check printed `OK`.
6. `7 End the round`, round 1: not converged, so round 2 followed, skipping the audit rows.
7. `7 Draw the coverage sample`, round 2. 10 candidates, seed 2, from 66 of 262. Radius max 0.501, p90 0.174. Done when: met.
8. `7 Coverage test`, round 2. One dispatch.
   - The recency query `"model collapse"` ran up to 2026-12-10. It added 5 pool papers, rejected 18 results, and added 2 Open work items.
   - 1 of the 15 candidates changed the output: `2605.15219` (Conditions). Bound 39%. No new cluster. The round converges.

   Done when: met.
9. `7 Late papers`, round 2. `assign.py late` assigned the 5 papers. Pool: 301 papers. 6 of 301 papers are late (2%), with no recluster. Done when: met.
10. `7 Revise`, round 2.
    - `Selection` placed `2605.15219` as `frontier`. I ran the bib (27) and set `Coreset: 27 rows`.
    - Fetch: HTML.
    - `Verification`: `full-text`, with an unsure `exclude` selection error.
    - `Check conditions`: conditions added, 7 `Unbacked phrases` returned.
    - `Replace ... selection errors`: `H12`, pending. The auditor decided: it stays. A usage-limit stop then came three turns later, after I had recorded the decision but before I removed the item. I removed it on resuming.
    - `Bibliography, checks and sheets`: all exit 0.
    - Step 6: I revised the output for NOVA (assumption 4 and a `Conditions` bullet), and the legend to 27 rows and round 2. `Output check round 2` returned 4 problems; I fixed 3 and rejected 1, the same borderline `uncited` note.

    The check printed `OK`.
11. `7 Draw the judgement audits`. `audit.py reverify` sampled 5 rows (seed 1); `audit.py trace` sampled 15 of 84 citing sentences (seed 1). Done when: met.
12. `7 Re-verify the sample`. A fresh, blind agent filled all 40 cells. Done when: met.
13. `7 Judge the audits`. `audit.py compare` wrote 40 cells to judge, and the `Judgement audit` agent judged both sheets.
    - Re-verification: 21 of 40 cells agree, 18 partly, 1 differs.
    - Faithfulness: 14 of 15 sentences supported, 1 partly, 0 unsupported.

    It pasted the line. Done when: met.
14. `7 End the round`, round 2. It converged (`F1`). You gave no cluster review, so `Clusters` stands, and the pass did not wait. I wrote `Ended: finished (F1); round 2: 1 of 15, bound 39%; radius 0.501, p90 0.174; 2 rounds; 27 rows`.
15. `7 Gate G5`. `check --gate G5` printed `G5 passed`. I wrote `G5 2026-12-11` to `Gates`, and the final plain check printed `OK`, with all gates `G0` to `G5` passed and declared.

## Stalls, guesses, improvisations and tool failures

- `7 Revise` round 1, `Characterise and verify` — `blocker`, the usage limit, not a halt. Both Verification agents were stopped. What I found on disk for each:
  - rtt+llm (`2512.12381`, `2610.22467`): nothing. No evidence files, and both rows still `abstract`.
  - ai+scgm (`2601.15417`): nothing. No evidence file, and the row still `abstract`.

  I recorded both as `stopped: unreported` and re-dispatched each whole brief.
- `7 Revise` round 2, after the third `H12` decision — `blocker`, the usage limit. No agent was running. On disk, the decision was in `Halts` and the `Selection errors` item was still in Open work. I removed the item on resuming, as the note said, and carried on.
- `7 Revise`, both rounds, `Replace ... selection errors` — `guess`. Halting on unsure `exclude` items for counted papers. Revise "never demotes" a counted paper, but step 5 still sends an `exclude` row to `H12`. So I halted twice, and the auditor decided both times. Another agent might have kept the rows without halting.
- `7 Revise` round 1, step 6 — `minor`, a tool failure. Three edits failed: "String to replace not found". The file had been reflowed. I re-read it, and wrote it back whole for the Output check fixes.
- `7 Revise` round 2, step 6 — `minor`. `sed` on the output was refused by the pass's guard, as a pipeline file. I read the lines with the Read tool instead.
- `7 Revise`, both Output checks — `guess`. The borderline `uncited` note, on the legend's removed fringe row, was rejected both times. The sentence reports a decision of the pass, recorded in `Halts` and `Demotions`, and the paper is no longer a coreset row. Reasons are in `Output check`.
- `7 Revise` round 2, step 6 — `minor`. I added "(the log's `Coverage test` lines)" to the legend's round counts. The checker noted the source was unnamed, though it did not count this as `uncounted`.
- `7 Late papers` — `guess`. The second batch went into the same `Late papers` line, after `; `.
- `7 Revise` round 2, `Selection` — `minor`. An Asta "Rate exceeded" that succeeded on retry was not written to `Errored queries`, consistent with earlier agents and the format's "failed after 3 retries".
- `7 Revise` round 2, `Verification` — `minor`, the agent's. It replaced a quote in `selected because` that came from another version of the paper and was not in the fetched v4 text.
- `7 Coverage test`, both rounds — `guess`, the agents'.
  - Round 1's closest calls were `2605.04266` and `2610.07237`; counting either would have raised K to 4.
  - Round 2's closest call toward a second change, and so toward `H11`, was `CorpusId:289342525`, judged `no change`.
  - Round 2's agent nearly rejected some on-policy self-distillation papers, then followed the pass's `Reconciliation` precedent and kept them.
- `7 Re-verify the sample` — `minor`, the agent's. The guard refused a `printf … | fill` pipe as a compound command, and it used a heredoc.
- `7 Judge the audits` — `guess`, the agent's. It judged `2305.17493`'s `result` `partly`, though `differ` is arguable. It judged sentence `S11` `partly`: its claim that no row joins the two pathways cannot be checked from the cited rows.
- `7 End the round` — `minor`. You gave no cluster review. Open work still lists `self-consuming-generative-models` under `Clusters not yet reviewed by the user`, beside `Clusters: ... reviewed by user 2026-12-09`. This tension dates from step 3 and is in the earlier report.

## Halts and waivers

- `H5`, `H7` — decided by you on 2026-12-09.
- `H12`, the first (`2609.40295`, `2501.10476`, `2002.05715`) — decided by you on 2026-12-10. Only `2501.10476` left the pool.
- `H12`, the second (`2601.15417`) — decided by the auditor for the user on 2026-12-10: stays, and its coverage verdict stands.
- `H12`, the third (`2605.15219`) — decided by the auditor for the user on 2026-12-10: stays, and its coverage verdict stands.
- No halt is pending, and there are no waivers. `Ended` reads `finished (F1)`.

## Dispatches

Each dispatch below used the brief form of `docs/dispatch.md`: topic, job, step, `Scope:`, and `Handed over:`.

| dispatch | tokens | tool uses | duration |
| -- | -- | -- | -- |
| Coverage test round 1 | 212626 | 64 | 1229392 ms |
| Selection, rtt+llm, Revise 1 | 108277 | 27 | 278609 ms |
| Selection, scgm, Revise 1 | 83509 | 18 | 440212 ms |
| Verification, rtt+llm, Revise 1, stopped | unreported | — | — |
| Verification, ai+scgm, Revise 1, stopped | unreported | — | — |
| Verification, rtt+llm, Revise 1, re-dispatched | 121666 | 37 | 213920 ms |
| Verification, ai+scgm, Revise 1, re-dispatched | 108245 | 29 | 163532 ms |
| Condition check, rtt+llm, Revise 1 | 63760 | 20 | 104555 ms |
| Condition check, ai+scgm, Revise 1 | 54861 | 16 | 79122 ms |
| Output check round 1 | 177722 | 41 | 251261 ms |
| Coverage test round 2 | 227965 | 65 | 1055360 ms |
| Selection, `llm-self-consuming-loops`, Revise 2 | 90428 | 27 | 368912 ms |
| Verification, rtt+llm, Revise 2 | 110954 | 28 | 411558 ms |
| Condition check, rtt+llm, Revise 2 | 65350 | 15 | 86381 ms |
| Output check round 2 | 171607 | 38 | 217249 ms |
| Re-verification | 129408 | 38 | 168804 ms |
| Judgement audit | 121014 | 26 | 147121 ms |

What each was handed:
- Coverage test: the round, the sheet path and draw facts, the `Recency window` extended to the day of the round, earlier sheets to skip, and the output and targets.
- Selection in Revise: each counted paper with its `Coverage test` reason and a proposed role, the alignment, the check lines, `Dimensions` and `exclude`.
- Verification and Condition check: their rows, fetch status, Selection's notes, `Dimensions` and `exclude`. A re-dispatch also got what was on disk.
- Output check: the output path, and `Unbacked phrases` by pointer.
- Re-verification: only the path of `reverify.md` and the `Dimensions` line, by design.
- Judgement audit: the paths of the two audit sheets.

## Reading

- `docs/tooling.md`, "Judgement audits", grepped, for the audit commands.
- `outputs/model-collapse.md`, read whole once (Revise 1), and in parts with the Read tool, to apply edits after reflows.
- `check --print Coreset`, grepped for each new Revise row; `grep` of the survey for the counted papers' clusters and for the closing log lines; `ls` of `evidence/`, to see what stopped agents left.
- I did not read git history or list `.git/`, and I read nothing outside this directory.

## Outside calls

None. I made no direct calls to Asta, WebSearch or WebFetch in this segment.
