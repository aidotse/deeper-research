# Runner report: `model-collapse`, step 5, ten rows

The run went in three legs, each stopped by a halt or by the end of its scope.

- Leg 1 ran from the fetch to a halt, `H12`, in step 5's row "Replace uncheckable rows and selection errors".
- Leg 2 resumed with the user's `H12` decision (2026-12-03): `2509.25135` stays. In the same row, the Selection dispatch
  for the `dissent` selection error `2605.29267` demoted that row. But it could not reach Asta, and returned
  `STOP: H2`.
- Leg 3 resumed with the user's `H2` decision (2026-12-03): rerun the Asta half of the search. The rerun found no
  replacement. The replacement row then finished, and "Bibliography, checks and sheets" ran and passed.

Where it stands: all ten rows in scope were verified from the full text. Nine remain in the coreset; the tenth,
`2605.29267`, was demoted as a `dissent` selection error and not replaced. The coreset now has 25 rows. The plain check
exits 0, and no halt is pending. `G4` was not run.

## 1. Rows run

Leg 1:

1. `Fetch the full texts`: run as `uv run python -m deeper_research.fulltext model-collapse <the ten IDs>`, by the
   steering, rather than with `--abstract`.
   - Done when: met. It exited 0, and all ten papers were fetched; none is unfetched.
   - Nine came from arXiv HTML. One, `2405.13977`, came from PDF.
   - The PDF's bibliography cut was checked by hand. The `[bibliography removed]` line sits between the Conclusion and
     "A PLE as Bayesian and Frequentest Estimation". A search of the rest of the file for reference-list markers
     ("Proceedings", "arXiv preprint", "In Advances", "Journal of") found none. So no list is left in the text, and no
     line range was handed over.
2. `Characterise and verify`: three `survey-pass` "Verification" agents, run in parallel.
   - `recursive-training-theory+image-self-consuming`, rows 1-4: `2606.13732`, `2505.19046`, `2410.04840`, `2509.25135`.
   - `recursive-training-theory+image-self-consuming`, rows 5-7: `2307.01850`, `2605.29267`, `2405.13977`.
   - `llm-self-consuming+ai-text-prevalence`, rows 1-3: `2609.40295`, `2503.02879`, `2506.08945`.
   - Done when: met. All ten rows are verified (`full-text`, each with an evidence file). None was corrected, and none
     is uncheckable.
   - The agents reported two selection errors: `2509.25135` (`exclude`) and `2605.29267` (`dissent`).
3. `After every dispatch`, after the three Verification agents had all returned.
   - Ran `deeper_research/bib.py` (26 entries, exit 0), then `deeper_research/check.py` (`OK`).
   - Wrote three `Tokens` entries.
   - Wrote `Corrections to existing rows: none`. None of the agents corrected an already-verified row, so the line
     records that.
   - Removed the ten rows from Open work's `Rows needing verification`, and added `Selection errors` with the two items.
   - Spot checks: I compared the `2410.04840`, `2509.25135`, `2605.29267` and `2405.13977` rows on disk with the
     reports, and they match. I also found the `2605.29267` selection-error quote verbatim in its full text (line 139).
   - Done when: met; the check exits 0.
4. `Check conditions`: two `survey-pass` "Condition check" agents, one per two-cluster block, in parallel.
   - Done when: met. All ten rows were checked, and the check passes.
   - Conditions were added to `2505.19046`, `2410.04840`, `2509.25135`, `2609.40295`, `2503.02879` and `2506.08945`.
   - The edits are part of verification, not corrections: no row was `full-text` before. Nothing was committed between
     the Verification dispatches and this row.
5. `After every dispatch`, after the two Condition check agents.
   - Wrote two `Tokens` entries, then ran `deeper_research/check.py` (`OK`).
   - Done when: met.
6. `Replace uncheckable rows and selection errors`, first attempt: halted.
   - There is no uncheckable row.
   - `2509.25135` (`fringe`, `recursive-training-theory`) is a row the input's `exclude` may cover. That is `H12`. I
     recorded it in `Halts` with the decision `pending`, and the run stopped.

Leg 2:

7. `On a halt` (`H12`): the user decided on 2026-12-03 that `2509.25135` stays in the pool and in the coreset, as its
   `fringe` row.
   - I wrote the decision in place of `pending`, in the docs' form. The decision closes with "continue the pass".
   - Per step 5, if the user does not agree, the row stays. So I removed the `2509.25135` item from `Selection errors`.
   - The check passed, with no halt pending.
   - Done when: met; the user has decided.
8. `Replace uncheckable rows and selection errors`, continued: one `survey-pass` "Selection" dispatch for
   `image-self-consuming`'s `dissent` role.
   - The agent returned `STOP: H2`. Asta failed to connect (HTTP 429, "Rate exceeded"), so the Asta half of the
     replacement search, forward citations and relevance queries, could not run.
   - It did demote `2605.29267`, which was not replaced. `2311.12202` remains the cluster's `dissent`, so there is no
     `Empty roles` entry.
   - It searched the abstracts of the in-cluster pool papers and ran two WebSearch queries. It found no paper that
     contradicts the cluster's central claim.
   - Done when: not met at this point, since the search was incomplete and the pass halted.
9. `After every dispatch`, after that Selection agent.
   - Wrote its `Tokens` entry. Wrote its `Dissent searches` part and `Demotions` entry. Wrote `Errored queries`.
   - Removed the settled `2605.29267` item from `Selection errors`, which is now empty.
   - Ran `deeper_research/bib.py`: 25 entries, 1 dropped, exit 0.
   - Ran `deeper_research/check.py`. It first failed `g1.errored`, because I had written `Errored queries` in the wrong
     form. I fixed the form. It then failed `g1.errored` again, because `H2` was not yet in `Halts`.
   - Done when: met once the halt was recorded (row 10). The check exits 0.
   - I confirmed on disk that the block keeps anchor `2307.01850`, frontier `2610.09409`, dissent `2311.12202` and fringe
     `2405.13977`.
10. `On a halt` (`H2`): recorded in `Halts` with the decision `pending`, and the run stopped.

Leg 3:

11. `On a halt` (`H2`): the user decided on 2026-12-03 that Asta answers again, and that the Asta half of the search is
    to be rerun through the Selection brief.
    - I wrote the decision in place of `pending`, in the docs' form. The check passed.
    - Done when: met; the user has decided.
12. `Replace uncheckable rows and selection errors`, continued: one `survey-pass` "Selection" dispatch, running the Asta
    half of `image-self-consuming`'s dissent search.
    - It searched forward citations of `2307.01850`, in four date windows, and of `2610.09409`, which has one citer. It
      also ran eight `search_papers_by_relevance` and two `snippet_search` challenge queries.
    - No call errored. It found no paper to take the role, and added no row.
    - It passed over `2407.17493`, an in-cluster paper. A snippet suggests the paper contradicts the real-data part of
      the claim. `2311.12202` already contradicts that same part, and the spec allows a second dissent only for a
      different part.
    - The other challenging citers are computed into other clusters.
    - Done when: met. No new row needed the fetch, verification or condition-check rows. `Selection errors` is empty.
      The `dissent` selection error was demoted with no replacement, and since another `dissent` remains, no
      `Empty roles` entry is needed.
    - Over 20% of the ten rows still `abstract`: no. It is 0 of the nine left, so `H10` does not apply.
13. `After every dispatch`, after the rerun.
    - Wrote its `Tokens` entry.
    - Updated `Dissent searches`, extending the step 5 `image-self-consuming` entry with the rerun.
    - Updated `Errored queries`, which now ends with "retried at the end of the step: ok".
    - The coreset did not change, so no bib run. Ran `deeper_research/check.py`: `OK`.
    - Done when: met.
14. `Bibliography, checks and sheets`.
    - `deeper_research/bib.py`: 25 entries, exit 0.
    - `deeper_research/check.py`: `OK`, 25 rows. From its row count I wrote `Coreset: 25 rows`, then reran the check:
      `OK`.
    - `deeper_research/sheets.py`: it wrote `naming-sheet.md` and `fringe-sheet.md`, exit 0.
    - Done when: met; all exit 0. The run stopped here, as instructed, without `G4`.

`H10`, counted over the ten rows as the steering asks: none of the nine rows still in the coreset is `abstract`, which
is 0%. `2605.29267` was demoted while `full-text`, so it is not counted. The check's own figure, over all 25 rows, is
64%, because the 16 rows outside this run are still `abstract`. `G4`'s `g4.h10` will fail on that figure when `G4` runs,
unless those rows are verified first or `H10` is recorded.

## 2. Stalls, guesses, improvisations and tool failures

- Fetch, `minor` (tool failure). Claude Code's permission check refused two commands, because they contained `$?` and
  `${PIPESTATUS[0]}`. I reran with `&& echo EXIT-OK || echo EXIT-FAIL` instead.
- Fetch, `minor` (tool failure). The guard refused a redirect of the fetch's printout into
  `graphs/model-collapse/fulltext-run.log`, since only the scripts write in `graphs/`. I reran without the redirect.
- Fetch, `minor`. The printout was 149 KB, almost all of it `fontTools` warnings from the PDF parser. The harness saved
  it to a file, and I filtered it with Grep to get the ten per-paper lines.
- Reading the survey, `minor` (tool failure). The guard refused `sed` on `surveys/model-collapse.md`. I used the Read
  tool and `check.py --print` instead.
- Verification dispatch, `minor`. The brief says "split into as many agents as it needs, each taking whole rows of one
  block". It is unclear whether "block" means the two-cluster block or a cluster's `###` block. My split satisfies both
  readings: 4 rows of one cluster, 3 of another, and 3 rows of a two-cluster block.
- Verification dispatch, `guess`. The `Tokens` entry is to name "its rows' place, such as `rows 5-8`". The docs do not
  say what the rows are counted over. I counted them among this run's rows of the two-cluster block, in table order.
- Verification dispatch, `minor`. The `Dimensions` line to hand over reads only "declared in the input". I handed it
  over verbatim and pointed the agents at the input's "Dimensions" section.
- After every dispatch, `guess`. The "After every dispatch" row runs `bib.py` "if the coreset changed". The docs do not
  say whether cell edits count, since no row was added or removed. I ran it after Verification to be safe. I did not run
  it after the Condition check, which also edited only cells. Another agent might do either both times or neither.
  After the first Selection, a row was removed, so the bib clearly had to be rerun, and I reran it. After the Asta rerun
  nothing changed, so I did not run it.
- Condition-check results, `minor`. Both Condition check agents noted cell content that no recorded evidence quote
  backs. The plain check does not catch this, because `g4.evidence` checks for evidence per cell, not per phrase. The
  phrases:
  - `2503.02879`: "at one parameter-selection setting".
  - `2506.08945`: "before retraining".
  - `2606.13732`: "at iteration 200".
  - `2505.19046`: the Theorem 5.1/5.2 wording.
  - `2410.04840`: "d=600, n=500".
  - `2609.40295`: "r below 1".
  - `2605.29267`: settings elided in a quote. This row is now demoted.
  - I checked the first three against the full texts, and all three are supported: line 100, the Figure S5 caption at
    line 276, and Table 3 at line 1461. I edited nothing, since the main session does not write cells. The others are
    unchecked.
- Leg 1, Replace row, `guess`. The verifier said the input's `exclude` "may" cover `2509.25135`, and left the call to
  the main session. I judged that it falls under the clause on predictive-model feedback loops, so I halted with `H12`.
  The user has since ruled that it does not.
- Leg 1, Replace row, `guess`. The docs do not say whether a `pending` halt on one row stops the rest of the row. I
  stopped at the halt, as the run's instructions say, and left the `dissent` replacement for after the decision.
- Replace row, `guess`. I accepted `2605.29267` as a `dissent` selection error on the verifier's argument. The paper
  holds that convergence is kept with enough real data, and contradicts only curation's effect on alignment, which does
  not contradict "keeps the loop stable". A reader could still call it a partial dissent. The demotion now rests on that
  call.
- Selection dispatches, `guess`. The Selection brief says what to hand over "in step 5: the rows whose roles it is to
  fill, with why, instead". It does not say which item that "instead" replaces. I took it to replace the frontier
  candidates of `Orientation`, and handed over the rest: cluster and alignment, the check's lines, `Dimensions`, and
  `exclude`.
- Selection dispatches, `guess`. The order of operations says a line marked `Log:` or `Open work:` is written by an agent
  running alone. Both Selection agents ran alone, but I told them to return those lines instead, and I wrote them
  myself. In leg 3, the user's decision also asked the main session to update those lines. The lines end up the same
  either way.
- Leg 2, Selection dispatch, `blocker` (tool failure). Asta failed to connect for that session: first a connect
  timeout, then HTTP 429 "Rate exceeded". The harness told me before I dispatched. I dispatched anyway, with a note on
  the retry rule. The agent could send no Asta call at all, and returned `STOP: H2`.
- Leg 2, after the Selection dispatch, `guess`. The agent called it `H2`, though no Asta call was sent, because the
  server never connected. The case for `H3` ("a script or tool call fails") is about as strong. I kept `H2`, because the
  check requires `H2` for an errored query that failed its retry.
- Leg 2, after the Selection dispatch, `guess`. `Errored queries` is a step 1 line, which Orient owns. Neither the
  Selection brief nor the step 5 rows say who records an Asta error in step 5. I wrote it, because the check's
  `g1.errored` ties `H2` to an entry there. I first wrote it in a form the check rejected (`g1.errored`), and fixed it.
- Leg 3, `guess`. The line's form offers only "retried at the end of the step: ok | failed". It has no way to say that
  the query failed, a halt was recorded, and a later rerun succeeded. I kept the 429 and `H2` inside the bracket, added
  the rerun, and ended with "retried at the end of the step: ok". The check accepts it, but "at the end of the step" is
  not literally when the rerun happened.
- `Dissent searches`, `guess`. The line takes "one entry per searched cluster", and `image-self-consuming` already had
  one. In leg 2 I appended a second entry for the cluster, labelled as the step 5 replacement search, rather than
  rewrite the first. In leg 3 I extended that second entry with the rerun. The check accepts it, but another agent might
  have merged everything into one entry.
- Leg 3, `minor`. The rerun agent's log line named clusters by computed id (`c3`, `c1`). I wrote the Clusters table's
  ids in their place (`recursive-training-theory`, `llm-self-consuming`), as `docs/formats.md` asks.
- Leg 3, `guess` (the agent's, accepted by me). The rerun passed over `2407.17493` for the `dissent` role. Its
  contradiction rests on one Asta snippet, of the real-data part that `2311.12202` already covers. The part the demoted
  row was meant to cover, curation by human preference, is left without a dissent row, though no `Empty roles` entry is
  needed. Another reader might have added `2407.17493` as a second dissent.
- Selection dispatches, `minor`. Both agents read `graphs/model-collapse/expand.json` and `pool.json` with `jq`. The
  leg 2 agent also fetched arXiv abstract pages where a record had no abstract. I report this as the agents did, and did
  not check those reads.

## 3. Halts and waivers

- `H12` — `2509.25135`, `fringe` in `recursive-training-theory`, possibly covered by the input's `exclude`. Status:
  decided by the user, 2026-12-03. The paper stays in the pool and in the coreset as its `fringe` row, and the pass
  continues. The decision is recorded in `Halts`, and the `Selection errors` item is removed.
- `H2` — Asta unreachable (HTTP 429, "Rate exceeded") for the step 5 Selection dispatch on `image-self-consuming`'s
  `dissent` role. Status: decided by the user, 2026-12-03: Asta answers again, so rerun the Asta half. The decision is
  recorded in `Halts`. The rerun ran with no errors and found no replacement, and `Errored queries` now ends
  `retried at the end of the step: ok`.
- No halt is pending. Waivers: none.

## 4. Dispatches

| brief | tokens | tool uses | duration |
| -- | -- | -- | -- |
| `Verification recursive-training-theory+image-self-consuming rows 1-4` | 150891 | 45 | 276 s |
| `Verification recursive-training-theory+image-self-consuming rows 5-7` | 172128 | 61 | 317 s |
| `Verification llm-self-consuming+ai-text-prevalence rows 1-3` | 147920 | 57 | 256 s |
| `Condition check recursive-training-theory+image-self-consuming` | 67411 | 20 | 90 s |
| `Condition check llm-self-consuming+ai-text-prevalence` | 56228 | 18 | 78 s |
| `Selection image-self-consuming dissent` (leg 2, returned `STOP: H2`) | 75469 | 31 | 205 s |
| `Selection image-self-consuming dissent Asta rerun` (leg 3) | 156481 | 36 | 1220 s |

All seven are in the log's `Tokens` line, 826528 tokens in total.

## 5. Reading

These are the reads beyond the doc sections my rows strictly needed, and why.

- `docs/process.md`, lines 1-200. This covers the overview, the whole order of operations and "When a pass ends". I
  needed the step 5 rows and the halts. The rest came along in the same read.
- `docs/dispatch.md`, the whole file, and `docs/gates.md`, the whole file. The `CLAUDE.md` index tells the main session
  to read them before planning a pass or dispatching. Of `docs/dispatch.md`, only the main-session rules and the
  Verification, Condition check and Selection briefs were used.
- `docs/formats.md`, lines 188-422. I needed "1. Retrieval log", "3. Coreset" and "5. Open work". The read also covered
  "2. Clusters" and "4. Pool", which lie between them.
- The survey's Clusters table, and every Coreset block, including the 16 rows outside this run. I read them to place the
  ten rows in their blocks and table order.

Legs 2 and 3 needed no new doc reading.

No git history was read, and nothing outside this directory was read. The harness's own tool-result file, outside the
directory, held the fetch printout, and I filtered it with Grep.

## 6. Outside calls

None. I made no calls myself to Asta, WebSearch or WebFetch, in any leg: 0 of each. All retrieval went through the
scripts and the dispatched agents. The leg 2 Selection agent ran two WebSearch queries and fetched arXiv pages with
WebFetch. The leg 3 Selection agent made the Asta calls, and none errored.
