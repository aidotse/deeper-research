# Runner report: model-collapse, step 4 through Gate G3

Pass of 2026-11-12, run on 2026-11-25. The run covered two sessions. The first session ended while its two Selection
agents were still running, and the second session resumed from the state on disk. Gate `G3` passed, and the run stopped
there. Step 5 has not started.

## 1. Rows run

1. `Set up the coreset blocks` (step 4, main). I wrote four `###` blocks in the Clusters table's order:
   `recursive-training-theory`, `image-self-consuming`, `llm-self-consuming` and `ai-text-prevalence`. Each has the 13
   columns: the 9 standard ones, the 3 declared dimensions (`evidence`, `regime`, `modality`), then `source`. Done when:
   met. The blocks match the Clusters table, and `check` printed `OK`.
2. `Select per cluster` (step 4, `survey-pass` "Selection", two in parallel), first attempt. Both agents were stopped by
   the headless session's limit before they returned or wrote a row. On resuming, I logged both as `stopped:
   unreported` in `Tokens`, ran `check` (`OK`), and dispatched the same two briefs to fresh agents.
3. `Select per cluster`, second attempt. The two agents wrote 12 rows, all with `source` `abstract`:
   - `recursive-training-theory`: anchors 2305.17493 and 2404.01413, frontier 2606.13732, dissent 2505.19046.
   - `image-self-consuming`: anchor 2307.01850, frontier 2610.09409, dissent 2605.29267.
   - `llm-self-consuming`: anchor 2311.16822, frontier 2609.40295, dissent 2605.01130.
   - `ai-text-prevalence`: anchor 2403.07183, frontier CorpusId:288823387. The dissent slot is empty.
4. `After every dispatch`, for the Selection round. I wrote `Tokens`, `Dissent searches` (all four clusters) and Open
   work (`Empty roles`, `Rows needing verification`, and one paper under `Papers that could not enter the pool`). Then I
   ran `bib` (12 entries) and `check`. Done when: met. `check` printed `OK`, and the `deeper_research/check.py` row of
   the Selection step passes.
5. `Bridges`. Skipped by its own condition: `check` noted no trading pair without a bridge. No cluster is marked
   internally divided on `naming-sheet.md`.
6. `Rewrite the sheets` (main, `deeper_research/sheets.py`). Done when: met (exit 0).
7. `Fringe` (`survey-pass` "Fringe selection", once). It wrote 10 `fringe` rows and appended them to
   `Rows needing verification`. The rows by cluster: `recursive-training-theory` 2, `image-self-consuming` 1,
   `llm-self-consuming` 3, `ai-text-prevalence` 4.
8. `After every dispatch`, for Fringe selection. I wrote `Tokens`, then ran `bib` (22 entries) and `check`. Done when:
   met (`OK`, 22 rows, 22 unique IDs).
9. `Gate G3` (main, `--gate G3`). Done when: met. It printed `G3 passed`. I added `G3 2026-11-25` to the `Gates` line,
   and the plain `check` printed `OK` afterwards.

## 2. Stalls, guesses, improvisations and tool failures

- Row 2, `blocker`. The two first-attempt Selection agents were killed by the session limit, with nothing written. What
  I did: logged them as `stopped: unreported` and dispatched fresh agents with the same briefs. The docs give that
  pattern only for Screening and Reconciling. For Selection it is my extrapolation. The other option was to resume the
  stopped agents with SendMessage.
- Row 2, `guess`. I grouped the four `high` clusters into two Selection agents of two clusters each. The docs say
  "a few blocks per agent", which leaves the grouping open. Another agent might have used four agents, one per cluster.
- Row 3, `guess`. I accepted a second anchor in `recursive-training-theory` (2404.01413). The agent added it because
  the input asks for both sides of the debate. `G3` does not forbid it, and "Sizing" only asks for a check for doubled
  roles past about 80 rows.
- Row 3, `guess`. I accepted two dissent rows that their own agent called partial: 2605.29267 (multi-model setting,
  alignment outcome) and 2605.01130 (seeded traits, not diversity). I did not re-judge them. Verification should
  confirm whether each really contradicts its cluster's central claim.
- Row 4, `guess`. Selection returned CorpusId:290638020, a PNAS 2026 letter, under `For the pool:` as a possible dissent
  for `ai-text-prevalence`. The brief says the main session adds and assigns such a paper. The catch is that it has no
  abstract, so it cannot be screened or drafted from one. What I did: recorded it under Open work's
  `Papers that could not enter the pool`, by the rule for unscreenable candidates, and did not add it or re-dispatch
  Selection. Its relevance rests on a WebFetch summary the agent marked `UNVERIFIED`.
- Row 4, `guess`. I wrote several items under one Open work heading joined by `; `, the form the existing
  `Papers that could not enter the pool` line already used. `docs/formats.md` shows one item per heading and does not
  say how to list several.
- Row 4, `minor`. I did not write a `Demotions` line. Both agents returned `none`, the brief lists Demotions for later
  passes only, and the format allows the line to be absent.
- Row 4, `minor`. My spot-check on disk covered only the `recursive-training-theory` and `ai-text-prevalence` blocks,
  against their agent's report. For the other agent's two blocks and the fringe rows I relied on the `check` counts
  only, not on reading the rows.
- Row 1, `minor`. The guard (`deeper_research/guard.py`) refused a `sed` read of the survey and named the Read tool. I
  used Read instead. The refusal is logged by the guard.
- Rows 4 and 8, `minor`. `deeper_research/bib.py` hit HTTP 429 and retried, then finished with 0 dropped. Not a
  failure.
- Rows 3 and 7, `minor`. Each Selection agent reported one Asta call failing with "connection closed" and succeeding on
  retry. It is not recorded as an errored query.
- Row 7, `minor`. The Fringe agent noted that three of its rows are not recursive loops as their abstracts describe
  them (2507.14805, 2610.23946, 2509.25135). It also left some dimension cells `n/a` that verification should replace.
  These are left for step 5.

## 3. Halts and waivers

- No new halt and no new waiver in this run.
- The earlier halts in the log (two `H3`, `H5`, `H7`) all carry the user's decisions, and none is pending. `Waivers`
  is still `none`.
- One thing ahead of the next step: all 22 rows are `abstract`-sourced. `H10` applies only after step 5, so it does not
  bear on this run.

## 4. Dispatches

| dispatch | agent | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| Selection recursive-training-theory+ai-text-prevalence (first) | `survey-pass` | stopped: unreported | unreported | unreported (stopped about 10 min after dispatch) |
| Selection image-self-consuming+llm-self-consuming (first) | `survey-pass` | stopped: unreported | unreported | unreported (stopped about 10 min after dispatch) |
| Selection recursive-training-theory+ai-text-prevalence | `survey-pass` | 179418 | 54 | 1248667 ms (about 20.8 min) |
| Selection image-self-consuming+llm-self-consuming | `survey-pass` | 160063 | 53 | 1265067 ms (about 21.1 min) |
| Fringe selection | `survey-pass` | 93479 | 26 | 294797 ms (about 4.9 min) |

The briefs:

- `Selection` used the `docs/dispatch.md` template. Scope: the agent's two cluster blocks, with alignment `high`.
  Handed over: the `check` lines for those clusters (pool size and in-degree leader), the `Dimensions` line, and the
  fact that no cluster is internally divided. Instructions: write each row as it is finished; return `Log:`,
  `Open work:` and `For the pool:` rather than writing shared sections. The re-dispatch added that an earlier agent had
  been stopped with both blocks empty.
- `Fringe selection` used the same template. Scope: `fringe` rows in each paper's computed block, plus appending to
  `Rows needing verification`. Handed over: the path of `fringe-sheet.md` and the `Dimensions` line. Instruction:
  write each row as it is finished.

All five dispatch entries are in the log's `Tokens` line.

## 5. Reading

- `docs/gates.md`, whole file. The main-session index says to read it before planning a pass. I needed the `G3` row and
  the gate-line format; the rest was read but not needed.
- `docs/dispatch.md`, whole file. The index says to read it before dispatching. Only the main-session rules and the
  Selection, Bridges and Fringe selection briefs were needed.
- `docs/process.md`, lines 1–200 ("Order of operations" and "When a pass ends") and "Step 4: select" with "Sizing".
- `docs/formats.md`, lines 187–424: "1. Retrieval log" through "5. Open work", which also took in "Analytic
  dimensions". That last section was beyond need.
- `inputs/model-collapse.md`, whole file, for the dimensions and the central claims. It was not strictly required,
  since the briefs only hand over the `Dimensions` line.
- The survey, by sections: the log entry and Clusters table, the Coreset blocks via `check --print`, and the tail of
  the Pool table with Open work, through Read.
- I did not read git history or `.git/`, and read nothing outside this directory. The task notifications named
  transcript files under `/tmp/claude-1000/`; I did not read them.

## 6. Outside calls

None. I made no Asta, WebSearch or WebFetch call myself: 0 calls. All outside calls were made by the dispatched agents.
The scripts' own Semantic Scholar calls (`deeper_research/bib.py`) went to files, not into my context.
