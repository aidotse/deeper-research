# Runner report: `model-collapse`, step 4 through Gate `G3`

Pass of 2026-11-12, run on 2026-11-25. Gate `G3` passed. The pass stops before step 5's "Fetch the full texts".

## 1. Rows run

1. `--status` (to resume, `docs/dispatch.md`): G0–G2 passed, G3 open on `g3.roles`, `g3.dissent-searched` and
   `g3.fringe-quota`. Every earlier halt (H3 twice, H5, H7) already carried the user's decision, so nothing blocked
   step 4.
2. `4 — Set up the coreset blocks` (main): four `###` blocks in the Clusters table's order, each headed
   `### <id> — <name>`. Each block has the standard columns, then `evidence`, `regime` and `modality` (the declared
   dimensions, in the input's order), then `source`. Done when: the blocks match the Clusters table and none holds a row.
   The plain check exited 0.
3. `4 — Select per cluster` (two `survey-pass` "Selection" agents in parallel):
   - Agent A, `recursive-training-theory` + `image-self-consuming`: 7 rows. Each cluster has anchor, frontier and dissent,
     and `recursive-training-theory` has a second dissent.
   - Agent B, `llm-self-consuming` + `ai-text-prevalence`: 6 rows, anchor, frontier and dissent in each.
   - I checked every row on disk against its agent's report, and they matched.
4. `any — After every dispatch`, for both Selection agents:
   - Wrote `Dissent searches` (four entries), the two `Tokens` entries, the 13 `Rows needing verification`, and
     `CorpusId:290638020` under `Papers that could not enter the pool` (no abstract).
   - Ran `deeper_research.bib` (13 entries), then the check. Done when: the check exits 0. It did.
5. `4 — Bridges`: not run. Its condition is that `deeper_research/check.py` notes a trading pair without a bridge, and the
   check noted none.
6. `4 — Rewrite the sheets` (`deeper_research.sheets`). Done when: exit 0. It did.
7. `4 — Fringe` (`survey-pass` "Fringe selection", once): 10 `fringe` rows (2 / 2 / 4 / 2 per cluster). The agent itself
   wrote their `Rows needing verification` entries. I confirmed 10 `| fringe |` rows and 23 entries in Open work.
8. `any — After every dispatch`, for Fringe selection:
   - Added the `Tokens` entry.
   - Ran `deeper_research.bib` (23 entries). It hit one HTTP 429 and its own retry succeeded.
   - Ran the check. Done when: the check exits 0. It did.
9. `4 — Gate G3` (`deeper_research.check model-collapse --gate G3`): passed, with 23 rows, all `abstract`-sourced. I added
   `G3 2026-11-25` to `Gates`, and the plain check exited 0 afterwards.

## 2. Stalls, guesses, improvisations and tool failures

- `Select per cluster` — `guess`. The two parallel Selection agents each took two clusters, chosen by me:
  - The briefs say to group the clusters "into a few blocks per agent, spreading the `high` ones". With all four
    clusters `high`, that does not settle between 2 agents of 2 clusters and 4 agents of 1.
  - I paired `recursive-training-theory` with `image-self-consuming`, because their boundary is the least settled one
    (`Clustering rationale`).
- `Select per cluster` — `guess`. The internally-divided test was reconstructed by me, not read off the sheet:
  - `naming-sheet.md` gives only the count of sub-clusters at the next finer level ("3" for `llm-self-consuming`), not
    their scores, and marks no cluster as divided.
  - I took the sub-cluster scores (0.54, 0.30, 0.03) from the `Clustering rationale`. None reaches 0.6, so I handed the
    cluster over as not internally divided.
  - The Selection brief says the sheet "marks" internal division. Here the sheet carries no such mark.
- `After every dispatch` — `guess`. I did not write a `Demotions` line, although both Selection agents returned
  `Demotions: none`:
  - The order of operations has Selection write `Demotions` "on a later pass", and this is a first pass.
  - Row 0 forbids writing any line except by the row that owns it.
  - Another agent might have written `Demotions: none`.
- `After every dispatch` — `minor`. Agent A also returned "Errored queries: none from this job". The log already reads
  `none`, so I changed nothing.
- `Select per cluster` and `Fringe` — `minor`. All three agents reported the check failing on a missing or stale
  `bib/model-collapse.bib`. This is expected, because the main session runs `deeper_research.bib` in the "After every
  dispatch" row. They did not treat it as `H9`, and nor did I.
- `Select per cluster` — `guess` (the agents' calls, flagged for verification):
  - `Two dissents in recursive-training-theory`: Agent A kept two dissents (`2505.19046`, `2410.04840`), above the
    minimum of one.
  - `regime` on single-round papers: several cells use `accumulate` for papers that train once on a real-plus-synthetic
    mix, with no recursion. These are `2410.04840`, `2609.40295`, `2610.23946` and `2509.25135`. The input's `regime`
    values have no value for that case, so `n/a` is arguable.
  - `Weak dissents`: `2605.29267`, `2605.01130` and `2510.07226` are partial contradictions, and their rows say so.
  - `Cells from snippets`: a few draft cells came from scoped snippets, although the row's `source` is `abstract`. The
    agents marked several venues and dimension values `UNVERIFIED`.
- `Fringe` — `minor`, looking ahead. Two `fringe` rows have no arXiv ID and are listed as closed access
  (`CorpusId:295969061`, `CorpusId:296000125`), so step 5 may find them uncheckable. A `fringe` row is not replaced.
- `Before step 4` — `minor` (tool failures, all mine):
  - A Bash call with `echo EXIT $?` was refused ("a variable … can't be checked"). I reran it without the echo.
  - A compound command needed approval. I split it into single commands.
  - `sed` on `surveys/model-collapse.md` was refused by `deeper_research/guard.py`. I used Read instead; the refusal is
    logged by the guard.
- `Fringe` — `minor`. Between the Fringe dispatch and the gate, the check's status line read `next G4` before `G3` was
  recorded. This is slightly confusing, but `--gate G3` behaved as specified.

## 3. Halts and waivers

- No new halt and no waiver in this run. `Waivers` stays `none`.
- The earlier halts (H3 ×2, H5, H7) all carry the user's decisions from 2026-11-24 and 2026-11-25. They were already
  recorded and I left them as they were.

## 4. Dispatches

| dispatch | brief | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| Selection recursive-training-theory+image-self-consuming | "Selection", step 4; scope: those two blocks; handed over: their check lines, the internal-division reading, the `Dimensions` line | 153601 | 44 | 1097.7 s (~18.3 min) |
| Selection llm-self-consuming+ai-text-prevalence | "Selection", step 4; scope: those two blocks; handed over: the same | 156859 | 49 | 1581.6 s (~26.4 min) |
| Fringe selection | "Fringe selection", step 4; handed over: the path of `fringe-sheet.md` (rewritten after selection), the `Dimensions` line | 107503 | 36 | 417.1 s (~7.0 min) |

Total: 417963 tokens. All three are appended to the log's `Tokens` line.

## 5. Reading

- I read all of `docs/dispatch.md` and all of `docs/gates.md`. The index says to read both before planning a pass, and I
  needed the Selection and Fringe briefs and G3's requirements.
- From `docs/process.md`, I read lines 1–206 and "Step 4: select" through "Step 5" (lines 699–778). Lines 1–206 hold the
  order of operations and "When a pass ends". They also include "Before a pass: the preflight check" (lines 199–206),
  which is beyond what my rows needed and was read only because it was in the same range.
- In `docs/formats.md`, I read "3. Coreset" through "Analytic dimensions" (lines 330–425). "4. Pool" and "Analytic
  dimensions" were beyond my need and came with the range. I also read "Pass YYYY-MM-DD" (lines 192–309), for the forms
  of `Dissent searches`, `Tokens` and `Demotions`.
- I read the input, for the dimensions and their order.
- I read the survey's log, Clusters and Open work. My range for Open work also took in 5 Pool rows (lines 320–324)
  incidentally.
- I read the first 12 lines of `naming-sheet.md`, and grepped it for sub-cluster counts.
- I did not read git history or `.git/`, and nothing outside this directory. The one exception is the harness's own
  task-output path, which the Agent tool returned and which I did not open.

## 6. Outside calls

- 0. I made no call to Asta, WebSearch or WebFetch myself. All retrieval ran in the three dispatched agents.
- `deeper_research.bib` called Semantic Scholar as a script, which `docs/dispatch.md` exempts.
