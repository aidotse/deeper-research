# Runner report: `model-collapse`, step 5 through Gate `G4`

Pass of 2026-11-12, run on 2026-12-03. The run went from step 5's first row through Gate `G4`. A usage limit stopped it once, while the Verification agents were running. It resumed after the steering note and continued as `docs/dispatch.md` says for stopped agents. `G4` passed, and the run stopped there.

## 1. Rows run

1. `5 — Fetch the full texts`: `uv run python -m deeper_research.fulltext model-collapse --abstract`.
   - Exit 0. I confirmed this with a standalone rerun, which keeps the files already fetched.
   - 24 papers came from HTML and 1 from PDF (`2405.13977`).
   - 2 papers had no fetchable full text: `CorpusId:286833714` and `CorpusId:288823387`, both with "no open-access PDF". Their rows are uncheckable.
   - I checked the bibliography cut of the only PDF-sourced paper, `2405.13977`, by hand:
     - The `[bibliography removed]` line is at line 525. It follows the end of the Conclusion, and the text resumes at "A PLE as Bayesian and Frequentest Estimation".
     - No `References` or `Bibliography` heading remains anywhere in the file. The cut is clean, so no line range had to be handed over.
2. `5 — Characterise and verify`: 7 `survey-pass` "Verification" agents, up to four rows each. Three covered the `recursive-training-theory`+`image-self-consuming` block (12 rows) and four the `llm-self-consuming`+`ai-text-prevalence` block (14 rows).
   - Only `llm+ait rows 13-14` returned. The other six were stopped by the account's 5-hour usage limit (see section 2).
   - After the steering note, I checked on disk what each stopped agent had left, wrote their `Tokens` entries as `stopped: unreported`, and gave each scope to a new agent, together with a description of the disk state.
   - Done when: every row verified, corrected or uncheckable, which held once all six replacements had returned.
     - 24 rows ended `full-text`, each with its evidence file.
     - 2 rows are uncheckable: `CorpusId:286833714` (`fringe`) and `CorpusId:288823387` (`frontier`).
     - Verification found 1 selection error: `2510.07226`, a `dissent` row in `ai-text-prevalence` that does not contradict its cluster.
   - The plain check printed `OK` after I wrote the log lines and Open work. Details are under "After every dispatch" below.
3. `any — After every dispatch`, after the Verification round:
   - The coreset did not change: no row was added or removed, and no ID changed. So no `bib` run was needed, and no pool rows were added.
   - `Tokens`: 1 completed entry, 6 `stopped: unreported` entries, and 6 replacement entries.
   - `Corrections to existing rows: none` written. Every edit was to a row being verified for the first time. The rows the stopped agents had set to `full-text` were drafts at the last commit, and no verification of them had returned.
   - Open work:
     - `Rows needing verification` now lists only the 2 uncheckable rows.
     - `Selection errors: 2510.07226 …` added.
   - Check: `OK`.
4. `5 — Check conditions`: 2 `survey-pass` "Condition check" agents, one per cluster pair, once every Verification agent had returned.
   - `rtt+isc`: added conditions to 7 of its 11 rows, and fixed one contradiction, on `2305.17493`'s `method summary`. I spot-checked that fix against the full text, and it is correct.
   - `llm+ait`: added conditions to 9 of its 13 rows. It found no contradictions.
   - Done when: every row handed over was checked, and the check printed `OK`.
5. `5 — Replace uncheckable rows and selection errors`:
   - `CorpusId:286833714` is a `fringe` row, so it is not replaced.
   - 1 `survey-pass` "Selection" agent ran for `ai-text-prevalence`:
     - `2608.10715` replaced the uncheckable frontier `CorpusId:288823387`.
     - `2510.07226` was demoted with no replacement, after a step 5 dissent search found none. `2409.01754` remains the cluster's dissent, so no role is empty.
   - Then the "After every dispatch" row:
     - I wrote the second `Dissent searches` entry for the cluster, `Demotions` (2 entries) and Open work. I removed the settled `Selection errors` item, and with it the heading.
     - `bib`: 25 entries, 1 fetched, 2 dropped. Check: `OK`.
   - The new row then went back through the earlier rows:
     - Fetch: `2608.10715` came from HTML. `CorpusId:286833714` is still missing.
     - Verification: 1 agent. The row is now `full-text`, and the check printed `OK`.
     - Condition check: 1 agent added 4 conditions, with no contradictions. Check: `OK`.
   - Done when: the new row passed the fetch, verification and condition-check rows again, and `Selection errors` is empty. 1 row of 25 (4%) is still `abstract`, under the 20% that halts the pass (`H10`).
6. `5 — Bibliography, checks and sheets`: all three exited 0.
   - `bib`: 25 entries, 0 fetched, 0 dropped.
   - `check`: 25 rows, `{'abstract': 1, 'full-text': 24}`, `OK`.
   - `sheets`: wrote `naming-sheet.md` and `fringe-sheet.md`.
   - `Coreset: 25 rows` written, from the check's row count.
7. `5 — Gate G4`: `uv run python -m deeper_research.check model-collapse --gate G4`.
   - It passed, printing "G4 passed: add `G4 <today>` to the log's `Gates` line", then `OK`.
   - I added `G4 2026-12-03` to `Gates`, and the plain check afterwards printed `OK`.

## 2. Stalls, guesses, improvisations and tool failures

- `Characterise and verify` — `blocker` (tool failure). Six of the seven Verification agents stopped on the account's 5-hour usage limit (HTTP 429). No token counts came back.
  - What I did: after the steering note, I followed `docs/dispatch.md` for stopped agents. I checked the disk, kept the work done, re-dispatched each scope with its disk state, and wrote each stopped entry as `stopped: unreported`.
  - What each stopped agent had left on disk:
    - `rtt+isc rows 1-4`: `2305.17493`, `2606.13732` and `2505.19046` were `full-text` with evidence files. `2410.04840` was not started.
      - The replacement found `2305.17493` complete. It added `metric` evidence to `2606.13732`. For `2505.19046` it added evidence, and a condition to `method summary`.
    - `rtt+isc rows 5-8`: `2002.05715` and `2509.25135` were `full-text`. `CorpusId:286833714` already had its uncheckable marker. `2307.01850` was half done: it had an evidence file, but the row was still the `abstract` draft.
      - The replacement confirmed the first three. It finished `2307.01850`, fixing four quotes that had a part shorter than 6 words.
    - `rtt+isc rows 9-12`: `2610.09409` and `2605.29267` were `full-text`. `2311.12202` was half done: it had an evidence file, but the row was still `abstract`. `2405.13977` was not started.
    - `llm+ait rows 1-4`: all four rows were `full-text`.
      - `2311.16822` failed `g4.evidence` because some quotes were not verbatim: a footnote had been dropped from the middle of one.
      - `2605.01130` was incomplete: several claims had no quote behind them.
    - `llm+ait rows 5-8`: `2611.08892`, `2507.14805` and `2503.02879` were `full-text`. `2403.07183` was not started.
      - `2507.14805` failed `g4.evidence` on quotes that were not verbatim: a footnote marker, and a comment after a quote.
      - `2503.02879` failed it on quote parts shorter than 6 words, with footnote markers glued onto words.
    - `llm+ait rows 9-12`: `2409.01754`, `2510.07226` and `2309.10448` were `full-text` and complete. `CorpusId:288823387` had no outcome recorded.
- `Characterise and verify` — `guess`. "Each taking whole rows of one block, in table order" does not say whether a block is one cluster's `###` block or the two-cluster dispatch block.
  - I split by the two-cluster block, in table order: `rows 1-4`, `5-8` and so on. This follows the brief's `Tokens` example, `Verification c1+c2 rows 5-8`.
  - As a result, `rtt+isc rows 5-8` and `llm+ait rows 5-8` each crossed a cluster boundary. Splitting per cluster would have taken 8 agents, not 7.
- `Characterise and verify` — `guess`. I included the two uncheckable rows in the four-row splits, telling each agent its row was uncheckable, rather than leaving them out. The brief does not say which.
- `Characterise and verify` and `After every dispatch` — `guess`. `Tokens` says each entry is "appended when it returns".
  - I held all log and Open work edits until every parallel agent had returned, since they were writing the same file. That meant the first entry, `rows 13-14`, was written only after the stop.
  - Each replacement agent got its own new entry. The stopped entry stays as `stopped: unreported`, because these were new agents, not resumed ones, whose count would replace the old entry.
- `After every dispatch` — `guess`. The format says verification removes the rows it verifies from `Rows needing verification`, but parallel agents may not write Open work. I removed them myself after they returned.
- `After every dispatch` — `guess`. Three replacement agents asked whether their edits to rows the stopped agents had marked `full-text` count as corrections. I logged `Corrections to existing rows: none`, for three reasons:
  - those rows were drafts at the last commit, which is what the history check compares against;
  - no verification of them had returned;
  - the check accepted it.
- `Replace …`, `Verification 2608.10715` and its `Condition check` — `guess`. Each of these ran alone, and the order of operations says an agent running alone writes its own `Log:` and `Open work:` lines. I told them to return those lines instead, and wrote them myself. The result is the same.
- `Check conditions` — `guess`. The `llm+ait` agent returned two items under `Open work:` that no Open work heading fits:
  - Confirm "before retraining" in `2506.08945`'s `method summary`. I checked it with `fulltext show`: the Figure S5 caption supports it ("without retraining the classifier"; "a retrained classifier"). But that quote is not in the row's evidence file.
  - Confirm that `2510.07226`'s "26 of 102" counts subreddit-month tests. This is moot now that the row is demoted.

  I recorded neither in the survey.
- `Check conditions` — `guess`. Several cells state something no recorded quote supports, and no row of step 5 is set up to fix that. I left them and report them here:
  - `rtt+isc` agent: `2305.17493` `result` says "a repetition penalty of 2.0"; `2610.09409` `result` says diversity falls "faster"; `2405.13977` `result` says "only".
  - `llm+ait` agent: in `2608.10715`, it is `UNVERIFIED` whether the 54% figure is from December 2025.
- `Characterise and verify` — `guess`. Verifiers raised borderline `exclude` questions but did not record them as selection errors, so I raised no `H12`:
  - `2410.04840`: a single training run on a real-synthetic mix, though Section 5.2 has an iterative loop;
  - `2609.40295`: single pretraining runs on a fixed mix;
  - `2606.12260`: performative prediction against recursive training;
  - `2608.10715`: never mentions model collapse.
- `Fetch the full texts` — `minor` (tool failure). My first command used `$?`, and the harness refused it with "A variable in this command can't be checked before it runs". I used `&& echo EXIT0 || echo NONZERO` instead.
  - For the replacement fetch, the command piped through `tail`, so the `EXIT0` it printed is `tail`'s status, not the fetch's. The printout ended normally, with its `note:` line.
- `Fetch the full texts` — `minor`. The PDF parser printed hundreds of "fontTools is required…" warnings. I filtered them out; they are harmless.
- `After every dispatch` — `minor` (tool failure). The pass's guard refused a `sed` read of `surveys/model-collapse.md`. I read the file with Read and Grep instead.
  - Separately, one `grep -n` I ran on the survey through Bash was not refused, though the guard's rule would have applied.
- `Replace …` — `minor`. The Selection agent's report opened with `STOP: none. The job finished.`. It is not a halt, but the first line reads like one.
- `Gate G4` — `minor`. I wrote the gate's date as today's, 2026-12-03, although the pass's log entry is dated 2026-11-12. The gates doc says to add the gate with its date, and the check asked for `G4 <today>`.
- No commit was made. The tree is on `master`, and the run asked for no commit. "Nothing is committed between the Verification dispatches and this row" holds.

## 3. Halts and waivers

- No halt was found in this run. The usage-limit stop was not a halt, per the steering note.
- The `Halts` line keeps its four earlier entries (H3, H3, H5, H7), each with its user decision.
- `H10` does not apply: 1 of 25 rows (4%) is still `abstract`.
- `Waivers: none`, unchanged.

## 4. Dispatches

Token counts are those the Agent tool returned. Stopped agents returned none.

| dispatch | brief | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| Verification rtt+isc rows 1-4 | Verification | stopped: unreported | unreported | unreported |
| Verification rtt+isc rows 5-8 | Verification | stopped: unreported | unreported | unreported |
| Verification rtt+isc rows 9-12 | Verification | stopped: unreported | unreported | unreported |
| Verification llm+ait rows 1-4 | Verification | stopped: unreported | unreported | unreported |
| Verification llm+ait rows 5-8 | Verification | stopped: unreported | unreported | unreported |
| Verification llm+ait rows 9-12 | Verification | stopped: unreported | unreported | unreported |
| Verification llm+ait rows 13-14 | Verification | 116751 | 31 | 191.9 s |
| Verification llm+ait rows 9-12, replacement | Verification | 70617 | 20 | 112.0 s |
| Verification rtt+isc rows 5-8, replacement | Verification | 104474 | 38 | 179.9 s |
| Verification llm+ait rows 1-4, replacement | Verification | 98576 | 40 | 208.4 s |
| Verification rtt+isc rows 1-4, replacement | Verification | 113644 | 39 | 232.3 s |
| Verification llm+ait rows 5-8, replacement | Verification | 131254 | 54 | 274.9 s |
| Verification rtt+isc rows 9-12, replacement | Verification | 119002 | 48 | 308.2 s |
| Condition check rtt+isc | Condition check | 92095 | 36 | 164.8 s |
| Condition check llm+ait | Condition check | 111114 | 38 | 167.2 s |
| Selection ai-text-prevalence, step 5 | Selection | 124887 | 43 | 1123.1 s |
| Verification 2608.10715, step 5 replacement | Verification | 75698 | 23 | 116.2 s |
| Condition check 2608.10715, step 5 replacement | Condition check | 52812 | 13 | 77.4 s |

All agents were `survey-pass`. Every entry is in the log's `Tokens` line, under full cluster names.

## 5. Reading

These are the doc sections my rows needed:

- `docs/process.md`: lines 1–200 (the overview, the order of operations, "When a pass ends") and "Step 5: characterise and verify".
- `docs/dispatch.md`: all of it.
- `docs/gates.md`: all of it.
- `docs/tooling.md`: "Full text".
- `docs/formats.md`: "1. Retrieval log", the line forms and "What some lines need", and "5. Open work".

Beyond those, I read:

- `inputs/model-collapse.md`, lines 50–61: the `exclude` lines, to hand them over.
- The survey's sections, through `--print` and Read with offsets. The guard refused `sed`.
- `graphs/model-collapse/fulltext/2405.13977.txt`, lines 505–554: the hand check of the bibliography cut the fetch row requires.
- Spot checks of agents' reports, as `docs/dispatch.md` asks:
  - Grep in `2510.07226.txt` for the selection error's quotes, which are present at lines 11, 294 and 300;
  - `fulltext show` on `2305.17493` for the Condition check's contradiction fix;
  - `fulltext show` on `2506.08945` for "retrain".

I did not read `docs/verification.md`, `docs/coresets.md` or `docs/external_services.md`. I did not read git history, did not list `.git/`, and read no file outside this directory. I never opened the agents' transcript files.

## 6. Outside calls

None. I made 0 calls myself to Asta, WebSearch or WebFetch. Every outside call went through the `survey-pass` agents.
