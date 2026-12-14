# Runner report: model-collapse, step 7 from its first row

The run stopped at a halt (`H9`) after step 7's "Late papers" row. Gate `G5` did not run.

## Rows run

1. `7 Draw the coverage sample` — `uv run python -m deeper_research.coverage draw model-collapse 1`. Exit 0. It wrote `graphs/model-collapse/coverage-1.md`: 10 candidates, seed 1, from the 65 worst-covered of 258 eligible papers. Radius: max 0.476, p90 0.179, mean 0.085. Done.
2. `7 Coverage test` — one `survey-pass` "Coverage test" dispatch, round 1. `deeper_research/coverage.py line` prints the line, and the line pasted in the survey matches it. Result: 3 of 12 sampled candidates changed the output (`2606.05168` Gaps, `2610.00779` Conditions, `CorpusId:296284183` Conditions). No new clusters. Bound: 2 of the 10 drawn candidates, so at most 51% at 95% confidence. Done.
3. `any After every dispatch`, which here is also `7 Late papers`:
   - `bib` was not run, since the coreset did not change.
   - `uv run python -m deeper_research.assign late model-collapse` exited 0 with "no late papers to assign". The `Pool` line is unchanged, so it was not re-pasted.
   - `Tokens` got one entry appended.
   - `uv run python -m deeper_research.check model-collapse` exits 1, on `g4.counted-rows` only. For `2606.05168` and `2610.00779` that is Revise's expected open work. For `CorpusId:296284183` nothing can fix it, which is the halt below.
4. `any On a halt` — `H9` written in `Halts` with the decision `pending`. The run stopped here.

Rows not run: `7 Revise`, `7 End the round`, round 2 (round 1 did not converge, since 2 drawn candidates alone exceed the allowed 1), and `Gate G5`. The audit rows would have been skipped this round anyway.

## Stalls, guesses, improvisations and tool failures

- `7 Coverage test` — `blocker`. The agent judged recency candidate `CorpusId:296284183` as `changes Conditions` before trying to add it to the pool. The add then failed: `deeper_research/assign.py add` reports it "not in Semantic Scholar", although Asta returns a record for it. I retried the add once myself, with the same refusal. Step 7 does say to replace a candidate that cannot join the pool with the next result, but that rule covers a candidate with no paper ID. This one has a `CorpusId`. In any case the agent says the query had no other in-scope result outside the pool. `coverage.py` can replace a verdict but cannot remove a row, and flipping it to `no change` would misstate the paper. So `g4.counted-rows` can never pass for it, and Revise cannot finish. What I did: recorded a halt and stopped.
- `7 Coverage test` — `guess`, on the halt's ID. No halt in "When a pass ends" names this case. I chose `H9`: a `check.py` failure the agent cannot fix. `H3` was the alternative, a tool call that fails with no allowed action to repair it. I ruled `H3` out because `assign add`'s refusal is designed behaviour that names its next step (Open work), and "Not `H3`" covers that kind of refusal.
- `7 Coverage test` — `guess`, made by the agent. Step 7 says the recency query is run "as in step 1 (WebSearch, ...)". Step 1's Orient brief, however, runs recency queries through Asta with its date filter. The agent ran a single Asta `search_papers_by_relevance` query, date range 2026-05-24:2026-12-04, and no WebSearch. Another agent might have used WebSearch.
- `7 Coverage test` — `minor`. The agent found three recency results out of scope: `CorpusId:296679389`, `CorpusId:295400856` and `CorpusId:296283222`. It did not record them with `assign.py reject`, because the brief's `writes` does not name `rejected.md`. I did not record them either, since the order of operations gives me no row for it.
- `After every dispatch` — `minor`. The pass's guard refused my `cat` of `coverage-1.md` and pointed me to the Read tool, which I used instead.
- `After every dispatch` — `minor`. My first two Bash calls were refused by the harness ("A variable in this command can't be checked before it runs"), once for `echo EXIT $?` and once for `echo EXIT=$?`. I reran them without the variable.

## Halts and waivers

- `H9` — `pending`. The cause is the counted recency candidate `CorpusId:296284183`, which cannot enter the pool, as described above. Options for the user:
  - Wait for Semantic Scholar to index the paper, then add it and revise.
  - Let the round's verdict for it stand without a coreset row. No tool currently allows this, and `g4.counted-rows` would still fail.
  - Accept a replacement or re-judgement of the row. No spec rule covers this.
  - Either way, Revise for `2606.05168` and `2610.00779` and a round 2 are still owed, since round 1 did not converge.
- Waivers: none.

## Dispatches

- `survey-pass` "Coverage test", round 1. Brief: topic `model-collapse`, job Coverage test, step 7 of the pass of 2026-11-12. Scope: round 1's ten drawn candidates plus up to five recency candidates. Handed over: round 1, the path `graphs/model-collapse/coverage-1.md`, and the `Recency window` line, extended to 2026-12-04. Usage: 132057 tokens, 48 tool uses, 556823 ms (about 9.3 min).

## Reading

- `docs/tooling.md`, "Coverage" and "Pool table". I read these to decide whether a counted sheet row can be withdrawn, and how `assign add` treats a paper Semantic Scholar does not know. Both were needed to judge the halt; they are not part of my rows' main-session reading.
- `docs/formats.md`, the `Tokens` and `Halts` lines only, through Grep, for the form of the two log lines I wrote.
- Read through `check.py --print`: the survey's `Retrieval log` and `Open work`. Read through `--status`: the survey's status.
- I read no git history, did not list `.git/`, and read no file outside this directory.

## Outside calls

- None. I made no Asta, WebSearch or WebFetch calls myself. The `assign add` retry and `assign late` contact Semantic Scholar by script.
