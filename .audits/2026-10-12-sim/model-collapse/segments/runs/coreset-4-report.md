# Runner report: model-collapse, step 4 through Gate G3

Pass of 2026-11-12, run on 2026-11-26. Gate `G3` passed; the run stopped there, before step 5's "Fetch the full texts".

## 1. Rows run

1. `4 Set up the coreset blocks` (main). I wrote four `###` blocks in the Clusters table's order, each headed
   `### <id> — <name>`, with the 13-column header row: 9 standard columns, the 3 declared dimensions
   (`evidence`, `regime`, `modality`), then `source`. Done when: the blocks match the Clusters table and hold no rows.
   The plain check printed `OK`.
2. `4 Select per cluster` (`survey-pass` "Selection", two agents in parallel). The blocks were
   `recursive-training-theory`+`image-self-consuming` and `llm-self-consuming`+`ai-text-prevalence`. Together they
   wrote 17 rows, all `source` `abstract`:
   - one anchor per cluster, each the in-degree leader;
   - one frontier per cluster;
   - 2, 2, 3 and 2 dissent rows, all partial dissents.

   "After every dispatch": I appended the `Tokens` entries and wrote the `Dissent searches` line. Under Open work I
   wrote `Rows needing verification` (17 rows) and the two no-abstract dissent candidates under
   `Papers that could not enter the pool`. Then I ran `bib` (17 entries) and `check`. Done when: after `bib`, the
   check passes. Result: `OK`.
3. `4 Bridges`. Not run. Its condition was not met: `deeper_research/check.py` noted no trading pair.
4. `4 Rewrite the sheets` (main, `deeper_research/sheets.py`). Done when: exit 0. Result: exit 0.
5. `4 Fringe` (`survey-pass` "Fringe selection", once). It wrote 9 `fringe` rows: 3 in `recursive-training-theory`,
   1 in `image-self-consuming`, 2 in `llm-self-consuming` and 3 in `ai-text-prevalence`. It wrote their
   `Rows needing verification` items itself. "After every dispatch": I appended `Tokens`, then ran `bib`
   (26 entries) and `check`. Done when: the check passes. Result: `OK`, with 26 rows and 26 unique IDs.
6. `4 Gate G3` (main). Done when: it passes. Result: it passed ("G3 passed"), and I added `G3 2026-11-26` to `Gates`.

## 2. Stalls, guesses, improvisations and tool failures

- Row 2, `minor` (tool failure). My first `bib` + `check` run, after the first Selection agent returned, exceeded the
  Bash tool's 120 s timeout and was moved to the background. It finished with exit 0. It ran while the second
  Selection agent was still writing, so I ran `bib` again after both had returned. The rerun read the full 17 rows,
  and hit one arXiv HTTP 429, which its own retry cleared.
- Row 2, `minor` (tool failure). One compound Bash command (`bib`, then `check`, in one call) was refused by the
  permission layer. I ran the two commands separately instead.
- Row 2, `guess`. Both Selection agents ran in parallel, and "Rules for the main session" says each returns its log
  lines rather than writing them, so I wrote the `Dissent searches` line myself. Its place in the entry, after
  `Dimensions`, follows the template's line order in `docs/formats.md`. The two returned parts were joined with `;`.
- Row 2, `guess`. Two dissent candidates outside the pool had no abstract: `CorpusId:290638020` and
  `CorpusId:286849112`. Following step 4, I recorded both under `Papers that could not enter the pool` with
  `no abstract`, and wrote no `Empty roles` entry, since each cluster still has dissent rows. The docs give no order
  within that heading, so I put the new items first, each saying it came from Selection.
- Row 2, `minor`. For the `Tokens` entry names, the docs' example is `Selection c1+c2`. I used the cluster ids instead
  (`Selection recursive-training-theory+image-self-consuming`), since the survey has no `c1`-style names after naming.
- Row 2, `minor`. Both Selection agents returned an `Errored queries: none` item under `Log:`. I did not write it: the
  line is owned by Orient, already reads `none`, and neither agent reported an errored query. Each reported one Asta
  call that failed once and then succeeded on retry.
- Row 5, `minor`. The Fringe selection agent noted that the check failed `in coreset but not bib` after it added rows,
  and left `bib` to me. That is the expected order: "After every dispatch" runs `bib` before the check. It was fixed
  by that run.
- Judgement calls passed on for step 5, not changed by me:
  - The first Selection agent called its own dissent `2410.04840` (Strong Model Collapse) the weakest. Its collapse
    is a scaling plateau within one training run, not degradation over generations.
  - The second agent called `2611.08892` its weakest dissent: one author, posted this month.
  - Some dimension cells are flagged as unsettled from the abstract. Examples: `regime` for `2609.40295` and
    `2610.09409`, and `evidence` for `2305.17493` and `CorpusId:286833714`.
  - Fringe kept `2507.14805` (subliminal learning), which sits near the input's exclusion of synthetic data used once.
  - I left all of these to verification, which re-derives every cell from the full text.

## 3. Halts and waivers

- No new halt, and no waiver.
- The earlier halts stand as recorded, each already decided: H3 twice, H5 and H7.
- Not a halt now, but expected later: `--status` shows `g4.h10` open, because 100% of rows are `abstract`-sourced.
  That is expected before step 5. It becomes a halt only if more than 20% of rows are still uncheckable after
  verification.
- Open work still lists `Clusters not yet reviewed by the user`. The pass does not wait on that review.

## 4. Dispatches

| dispatch | brief | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| Selection `recursive-training-theory`+`image-self-consuming` | Selection, step 4; scope the two blocks; handed over the check lines for those clusters, a note that neither cluster is internally divided, the `Orientation` frontier candidates pasted, and the `Dimensions` line; told to return `Log:`, `Open work:` and `For the pool:` and to write rows as it goes | 195244 | 54 | 1489646 ms (about 24.8 min) |
| Selection `llm-self-consuming`+`ai-text-prevalence` | the same, for those two clusters | 203067 | 66 | 1637262 ms (about 27.3 min) |
| Fringe selection | Fringe selection, step 4; scope the whole coreset's `fringe` rows; handed over the path of `fringe-sheet.md` (rewritten after selection) and the `Dimensions` line; told it runs alone, so it writes its own Open work | 121315 | 35 | 590003 ms (about 9.8 min) |

## 5. Reading

- `docs/process.md`, lines 1–112: the overview and the order of operations, which I needed for the checklist. The
  overview paragraphs before the table were beyond what step 4 needed.
- `docs/process.md`, "Step 4: select" and "Sizing": needed.
- `docs/dispatch.md`, whole. I needed "Rules for the main session" and the Selection, Bridges and Fringe selection
  briefs. The other briefs were read only because I read the file whole.
- `docs/formats.md`:
  - "3. Coreset", "4. Pool", "5. Open work" and "Analytic dimensions", read as one range. Only "3. Coreset" and
    "5. Open work" were needed; the other two were read because they fell inside the range.
  - The "1. Retrieval log" template and its rules on `Dissent searches`, `Demotions`, `Tokens`, `Halts` and `Ended`.
    `Ended` and the lines after it were beyond what step 4 needed.
- `docs/gates.md`: the gate table's header and the `G2` and `G3` rows.
- `docs/tooling.md`: grep hits for "bib" and its "Bibliography" paragraph, to see why `bib` was slow (it fetches from
  arXiv). Those hits included a few unrelated lines on guards and full text.
- `inputs/model-collapse.md`, whole, for the dimensions.
- `surveys/model-collapse.md`:
  - Lines 1–120 through Read. That is the log, the Clusters table and the first ~80 Pool rows, which is more of the
    Pool than I needed.
  - The Open work section, and the section headings.
- `graphs/model-collapse/naming-sheet.md`: a grep for the `Sub-clusters at the next finer level` lines only.
- `surveys/reasoning-legacy.md`: a grep of its `###` headings, to see the block-heading style. It turned out to be a
  legacy layout and was not used.
- I did not read git history or `.git/`, and read nothing outside this directory. The git status shown at session start
  was supplied automatically by the harness, not read by me.

## 6. Outside calls

- None made by the main session: 0 to Asta, 0 to WebSearch, 0 to WebFetch.
- The repo scripts `bib` (three runs) and `check` called arXiv and Semantic Scholar themselves. Those calls are exempt
  under `docs/dispatch.md`.
