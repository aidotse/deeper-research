# Runner report: pass of 2026-12-08, `model-collapse`, stopped at a third `H12` (step 7, Revise of coverage round 2)

This segment began from the auditor's decision on the second `H12`. It finished Revise of round 1, ran round 2, which converged, and went into Revise of round 2. It ends at a third `H12`, which is `pending`. Gate `G5` was not reached. Nothing stopped on the usage limit in this segment.

## Rows run

1. `any On a halt` (the second `H12`, decided). In `Halts`, I replaced `pending` with the decision: `2601.15417` stays, its coverage verdict stands, decided by the auditor for the user. I settled the `Selection errors` item as step 5 says for a declined removal: the row stays, and the item is removed.
2. `7 Revise`, step 5's `Bibliography, checks and sheets`. `bib.py` (26 entries), `check.py` (`OK`) and `sheets.py` all exited 0. Done when: met.
3. `7 Revise`, step 6's `Write the output`. I revised `outputs/model-collapse.md` from the three new rows:
   - `2610.22467` qualifies the amplification tension and assumption 5;
   - `2512.12381` becomes the `Conditions` bullet "A threshold, with hysteresis";
   - `2601.15417` joins assumption 4 and the `Conditions` bullet "Restorations kept as noisy data".

   The legend now gives 26 rows, and says the output follows round 1's Revise. Done when: met. The check printed `OK`, with 26 cited IDs.
4. `7 Revise`, step 6's `Check the output`. One "Output check round 1" dispatch returned 13 problems (9 `overstated`, 4 `contradicted`) and one borderline `uncited` note. I fixed all 13, rewriting the output whole. I did not act on the note, and gave the reason in the log. I extended `Output check` with `; round 1: ...`. Done when: met. The check printed `OK`.
5. `7 End the round` (round 1). It did not converge, so the next round follows, skipping the audit rows.
6. `7 Draw the coverage sample`, round 2. `coverage.py draw model-collapse 2`: 10 candidates, seed 2, from the 66 worst-covered of 262 eligible pool papers. The radius is max 0.501, p90 0.174. Done when: met (exit 0).
7. `7 Coverage test`, round 2. One dispatch.
   - The recency query `"model collapse"`, from 2026-06-08 to 2026-12-10, was recorded, and 5 recency candidates entered the pool.
   - 18 results were rejected, and 2 papers with no abstract were added to Open work.
   - All 15 candidates were judged, and the round-2 `Coverage test` line was pasted: 1 of 15 changed the output (`2605.15219`, Conditions), with a bound of 39%, and `new clusters: none`. The round converges under `F1`.

   Done when: met.
8. `7 Late papers`. `assign.py late` assigned the 5 papers, one to `self-consuming-generative-models` and four to `llm-self-consuming-loops`. It printed `Pool: 301 papers`, and the `Late papers` entry, with 6 of 301 late (2%), which I pasted. There was no `RECLUSTER:`. Done when: met.
9. `7 Revise`, round 2, which runs on a converging round too.
   - `Selection` placed `2605.15219` as `frontier` in `llm-self-consuming-loops`. I then ran `bib.py` (27 entries), set `Coreset: 27 rows`, and wrote the Open work item.
   - The fetch got it as HTML.
   - `Verification` verified it to `full-text`, and reported an unsure `exclude` selection error.
   - `Check conditions` added conditions and returned 7 `Unbacked phrases`.

   I wrote all the returned lines and `Tokens`. The check printed `OK`, with 27 rows `full-text`.
10. `7 Revise`, step 5's `Replace uncheckable rows and selection errors`. The `exclude` item on `2605.15219` is `H12`, recorded in `Halts` with `pending`. Done when: not met.
11. Not run: Revise round 2's remaining rows (bib, checks and sheets, the output rewrite and its Output check), `Draw the judgement audits`, `Re-verify the sample`, `Judge the audits`, `End the round` (which would write `Ended: finished (F1)`), and Gate `G5`.

## Stalls, guesses, improvisations and tool failures

- `7 Revise`, `Replace uncheckable rows and selection errors` — `guess`. Halting again. The verifier marked `2605.15219` unsure and leaned in scope. The auditor's delegated call settled `2601.15417` only, and the steering for this run is that decision and nothing else. So I treated this as a new `H12`, as for `2601.15417`, and did not decide it myself. Another agent might have read the delegation, or the verifier's lean, as enough to keep the row. If the paper leaves, round 2 still converges, since K becomes 0.
- `7 Revise`, step 6's `Write the output` — `minor`, a tool failure. Three of my edits failed with "String to replace not found". The file's line wrapping had changed since I wrote it, probably reflowed by a formatter. That would also explain the change the harness reported earlier, which you confirmed was not a content change. I re-read the lines and applied the edits to the current text. For the Output check fixes I read the whole file and wrote it back once.
- `7 Revise`, step 6's `Check the output` — `guess`. The borderline `uncited` note asked to cite the removed fringe row in the legend. I did not cite it. The sentence reports a decision of the pass, which `Halts` and `Demotions` record. The paper is no longer a coreset row, and citing a non-coreset ID could fail the check. The reason is in the log's `Output check` line.
- `7 Revise`, step 6's `Write the output` — `minor`. I caught one overreach of my own before the Output check ran: "a kind of degradation that no diversity measure registers" (`2610.22467`). I toned it down to "measured as compliance with harmful requests, not as diversity".
- `7 Late papers` — `guess`. The `Late papers` line format has room for one entry. The second batch ran the same day, so I appended it to the first with `; `, keeping both counts. The check accepts this.
- `7 Revise`, round 2's `Selection` — `minor`. The agent reported one Asta "Rate exceeded" on `snippet_search` that succeeded on retry. Earlier agents treated a call that succeeds on retry as not errored, and so did I: I wrote no `Errored queries` entry. `docs/formats.md`'s example, "failed after 3 retries", suggests only calls that still fail belong there.
- `7 Revise`, round 2's `Verification` — `minor`, the agent's. It replaced a quote in `selected because` that came from another version of the paper and was not in the fetched v4 text. That is Selection's cell, but the quote could not be checked. It also notes that the paper might fit `recursive-training-theory` better, but placement is computed.
- `7 Coverage test`, round 2 — `guess`, the agent's. Its closest call toward a second change was `CorpusId:289342525` (watermark persistence), judged `no change`. A second change would have meant no convergence and `H11`. It also first rejected some on-policy RL and self-distillation papers. `reject` then refused a pool paper among them. That led it to the pass's `Reconciliation` precedent, which rules that group in, and it discarded those rejections before recording them.
- `7 Coverage test`, round 2 — `minor`, the agent's. It notes that the output says nothing about detection as a defence against collapse, though the input's `Topic` names it. No coreset row covers it, and no target sentence claims otherwise.

## Halts and waivers

- `H5`, `H7`, and the first two `H12` — as decided on 2026-12-09 and 2026-12-10.
- `H12`, the third — `pending`. In Revise of coverage round 2, which converged, verification reports that the input's `exclude` on "self-training for capability gains" may cover `2605.15219` (NOVA, `frontier` in `llm-self-consuming-loops`). It is marked unsure, and the verifier leans in scope.
  - For leaving: the paper's question is "How far can AI systems expand knowledge through recursive discovery, what limits this process, and at what cost?".
  - For staying: it shows unanchored feedback "can lock generation onto early discoveries", narrowing the generator across iterations, and positions itself against the model-collapse literature.

  Round 2 counted it under `Conditions`. If it leaves, its verdict is judged again, and round 2 still converges, with K = 0. Its `frontier` role is offered to Selection once. No fringe quota is affected. The decision needed: does the paper leave the pool?
- No waivers.

## Dispatches

Each dispatch below used the brief form of `docs/dispatch.md`: topic, job, step, `Scope:`, and `Handed over:`.

| dispatch | handed over | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| Output check round 1 | the output path, and `Unbacked phrases` by pointer | 177722 | 41 | 251261 ms |
| Coverage test round 2 | the round, the sheet path and draw facts, the `Recency window` extended to 2026-12-10, round 1's sheet to skip, the output and targets | 227965 | 65 | 1055360 ms |
| Selection, `llm-self-consuming-loops` Revise 2 2605.15219 | the counted paper with its change and a proposed role, alignment, check lines, `Dimensions`, `exclude` | 90428 | 27 | 368912 ms |
| Verification, rtt+llm Revise 2 | the row, fetch status, Selection's notes, `Dimensions`, `exclude` | 110954 | 28 | 411558 ms |
| Condition check, rtt+llm Revise 2 | the row | 65350 | 15 | 86381 ms |

## Reading

- `outputs/model-collapse.md`, read whole, to apply the Output check's 13 fixes to its reflowed text.
- `grep` and `check --print Coreset`, for the three round-1 Revise rows and the counted paper's cluster.
- I did not read git history or list `.git/`, and I read nothing outside this directory.

## Outside calls

None. I made no direct calls to Asta, WebSearch or WebFetch in this segment.
