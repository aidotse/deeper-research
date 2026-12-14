# Runner report: pass of 2026-12-08, `model-collapse`, stopped at halt `H12` (step 5, before Gate `G4`)

This segment ran from the row after Gate `G3` into step 5. The usage limit stopped it twice, and it ends at halt `H12`, which is `pending`. Gate `G4` was not run.

## Rows run

1. `5 Fetch the full texts`. `fulltext.py model-collapse --abstract` fetched all 24 rows' texts, with no `rerun:`: 22 as HTML and 2 as PDF.
   - `CorpusId:292863766` (PDF): the cut ran to the list's last entry, but the tail of one reference entry was left in the text after it, at lines 911–915. I handed that range to its Verification agent.
   - `2405.13977` (PDF): the cut is clean, ending at the appendix heading on line 530.

   Done when: met. The run exited 0, no paper was unfetchable, and I checked both PDF cuts by hand.
2. `5 Characterise and verify`, first round. Six `survey-pass` "Verification" dispatches ran in parallel, each on 4 rows of one block in table order. The usage limit stopped all six; see "Stalls" for what each left on disk.
3. `5 Characterise and verify`, re-dispatched. Six new agents ran with the same briefs. Each was told what was on disk for its rows, and covered its whole scope. All six returned, and all 24 rows now read `full-text`, each with its evidence file. They returned:
   - `Corrections to existing rows`: none;
   - 4 `Selection errors`, all marked unsure: `2609.40295`, `2611.01059`, `2501.10476` and `2002.05715`;
   - no uncheckable row.
4. `any After every dispatch` (the Verification agents). The plain check printed `OK`, with 0% `abstract`-sourced. I removed the 24 `Rows needing verification` items and wrote the 4 `Selection errors`, `Corrections to existing rows: none`, and 12 `Tokens` entries: 6 marked stopped and 6 new.
5. `5 Check conditions`. Two `survey-pass` "Condition check" dispatches ran in parallel, one per block. They added conditions to 14 rows' cells and found no contradiction. They returned 45 `Unbacked phrases`, which I wrote to Open work. The check printed `OK`. Done when: met.
6. `5 Replace uncheckable rows and selection errors`. There was no uncheckable row.
   - `2611.01059`, an unsure `dissent` error: I dispatched `survey-pass` "Selection" once for `llm-self-consuming-loops`. It applied the dissent test, which the row failed, demoted the row, and replaced it with the pool paper `2611.08892`. I ran `bib.py` (24 entries), and wrote the `Dissent searches` review and replacement entries, `Demotions`, and the Open work changes.
   - The new row then went through the rows again. The fetch got it as HTML. One Verification agent verified it, reporting it as an unsure `dissent` error; I settled that as kept (see below). A Condition check was dispatched, stopped on the usage limit, was re-dispatched, and returned. It added conditions and returned 4 `Unbacked phrases`.
   - `2609.40295`, `2501.10476` and `2002.05715`: verification reports that each paper may be out of scope, and so should perhaps leave the pool. That needs your permission, so it is `H12`. I recorded `H12` in `Halts` with `pending`, with the full text's words as the argument. The check printed `OK`, with the note `halt pending (H12)`.

   Done when: not met. `Selection errors` still holds the 3 `H12` items.
7. Not run: `5 Bibliography, checks and sheets`, `5 Gate G4`, and steps 6 and 7. The halt holds them.

## Stalls, guesses, improvisations and tool failures

- `5 Characterise and verify` — `blocker`, the usage limit, not a halt. All six Verification agents were stopped. What I found on disk:

  | agent | finished | incomplete | not started |
  | -- | -- | -- | -- |
  | rtt+llm rows 1-4 | `2305.17493` (`full-text`, evidence file) | — | `2606.13732`, `2505.19046`, `CorpusId:292863766` |
  | rtt+llm rows 5-8 | `2404.01413` | `2511.04666`: evidence file only, row still `abstract` | `2311.16822`, `2609.40295` |
  | rtt+llm rows 9-12 | — | `2605.01130`: evidence file only | `2611.01059`, `2203.12788`, `2606.05408` |
  | ai+scgm rows 1-4 | `2403.07183` | — | `2610.36631`, `2606.12260`, `2501.10476` |
  | ai+scgm rows 5-8 | — | `2510.04226`: read `full-text`, but its evidence failed `g4.evidence` (no `modality` quote, one malformed line) | `2608.19437`, `2307.01850`, `2610.09409` |
  | ai+scgm rows 9-12 | — | `2311.12202`: evidence file only | `2605.29267`, `2002.05715`, `2405.13977` |

  What I did instead: I kept the 3 finished rows, and recorded each stopped agent's `Tokens` entry as `stopped`. Two counts came back, 94053 and 84471; the other four are `unreported`. I re-dispatched each brief to a new agent, naming the finished and incomplete rows. The new agents finished the incomplete rows, and their reports cover the whole scope.
- `5 Replace uncheckable rows and selection errors` — `blocker`, the usage limit again. The Condition check for `2611.08892` was stopped. What I found on disk: its evidence file was last written at 13:20:54, by the Verification agent. The survey was last written at 13:21:59, which fits my own `Tokens` edit just before the dispatch. So I found no sign that the stopped agent wrote anything. I could not rule out a cell edit without `git diff`, which this run's setup forbids. I recorded `stopped: unreported` and re-dispatched, telling the new agent to check the row as it stands, in full. It reports the row matched the printout and showed no sign of a partial write.
- `5 Replace uncheckable rows and selection errors` — `guess`. How to settle the replacement `2611.08892`. Its verifier reported it as an unsure `dissent` error. Yet the verifier's own reading is that it passes the dissent test as a partial dissent on output diversity. Its objection is that `selected because` misstates the paper: it says the remedies go untested, while §6.4 tests real-text mixing. The second Condition check flagged the same clause, and it may not edit it.

  The docs allow Selection "once" for a cluster's dissent at step 5. They demote "a replacement that verification again finds in error" without another dispatch. Neither fits a row the verifier itself thinks passes. I settled it as kept, and did not write it to `Selection errors`. So the clause "tests neither bias amplification nor the remedies" in `2611.08892`'s `selected because` is wrong in part, and no row of the order of operations fixes it. Step 6's output must not rely on that clause. Another agent might have demoted the row under the replacement rule; the cluster would still have `2605.01130` as its dissent.
- `5 Replace uncheckable rows and selection errors` — `guess`. Including `2002.05715` in `H12`. Its verifier says no `exclude` line covers it, so it is neither kind of selection error step 5 names. But the doubt is about scope: the paper is a predictive model retrained on its own labels, and the `Topic` is about generative models. Removing a paper from the pool needs your permission either way, so I put it to you inside `H12`, not dropped it.
- `5 Replace uncheckable rows and selection errors` — `minor`. The retried Condition check's report opened with `STOP: none`. That is not a halt id, and its report describes a completed job, so I treated it as no halt.
- `5 Characterise and verify` — `minor`. A verifier noted that `2608.19437` gives three different model counts (67, 68 and 69). The cell reports them as the paper gives them.
- `5 Check conditions` — `minor`. Several Condition check notes need attention at step 6, outside any Open work heading:
  - `2606.13732`: its Table 2 figures may have the STL-10 and CelebA values swapped.
  - `2404.01413`: its Table 2 mapping of figures to iterations and regimes is not quoted.
  - `2405.13977`: its fairness-ratio column is not quoted.

  All three are listed as `Unbacked phrases`, so step 6 must settle them before any claim rests on them.

## Halts and waivers

- `H5` and `H7` — as you decided on 2026-12-09.
- `H12` — `pending`. Three coreset rows whose papers may be out of scope, each judged unsure by its verifier:
  - `2609.40295`, `frontier` in `llm-self-consuming-loops`. It trains once on fixed mixes of AI and human text, which the `exclude` line on synthetic data used once may cover. But it also measures the AI share of web text, which the `Topic` asks for. If it leaves the pool, its `frontier` role is offered to Selection once.
  - `2501.10476`, `fringe` in `ai-text-prevalence`. It is an abstract agent model with no generative model trained, close to the `exclude` line on feedback loops of predictive models.
  - `2002.05715`, `fringe` in `self-consuming-generative-models`. It is self-distillation of a regressor: a predictive, not a generative, model. No `exclude` line covers it, but the `Topic` may not include it.

  The decision needed, paper by paper: does each leave the pool? If both fringe rows leave, 7 remain, so no waiver of `g3.fringe-quota` is needed. No coverage round has counted any of the three.
- No waivers.

## Dispatches

Every brief used the form of `docs/dispatch.md`: topic, job, step, `Scope:`, and `Handed over:`.

Verification, first round, all stopped by the usage limit. Each was handed: its 4 rows, the unfetched papers (none), any PDF bibliography range, the `Dimensions` line, and the `exclude` lines verbatim.

| scope | tokens | tool uses | duration |
| -- | -- | -- | -- |
| rtt+llm rows 1-4 | 94053 | 27 | 88066 ms |
| rtt+llm rows 5-8 | unreported | — | — |
| rtt+llm rows 9-12 | 84471 | 21 | 79794 ms |
| ai+scgm rows 1-4 | unreported | — | — |
| ai+scgm rows 5-8 | unreported | — | — |
| ai+scgm rows 9-12 | unreported | — | — |

Verification, re-dispatched: the same briefs, plus what was on disk.

| scope | tokens | tool uses | duration |
| -- | -- | -- | -- |
| rtt+llm rows 1-4 | 134905 | 49 | 258610 ms |
| rtt+llm rows 5-8 | 133862 | 55 | 248639 ms |
| rtt+llm rows 9-12 | 158776 | 74 | 335298 ms |
| ai+scgm rows 1-4 | 146192 | 45 | 214518 ms |
| ai+scgm rows 5-8 | 157719 | 57 | 261888 ms |
| ai+scgm rows 9-12 | 143943 | 52 | 262451 ms |

Condition check, one per block. Each was handed its cluster ids, its 12 rows, and that none was `full-text` before.

| scope | tokens | tool uses | duration |
| -- | -- | -- | -- |
| rtt+llm | 100321 | 33 | 169452 ms |
| ai+scgm | 99321 | 31 | 154272 ms |

The step 5 replacements:

| dispatch | handed over | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| Selection, `llm-self-consuming-loops` step 5 2611.01059 | the cluster and alignment, the check lines, the `Selection errors` item verbatim, `Dimensions`, `exclude` | 115307 | 35 | 348880 ms |
| Verification, replacement `2611.08892` | the row, fetch status, `Dimensions`, `exclude` | 107944 | 23 | 175087 ms |
| Condition check, replacement, stopped | the row | unreported | — | — |
| Condition check, replacement, re-dispatched | the row, plus what the disk showed | 68323 | 29 | 131269 ms |

## Reading

- `docs/tooling.md`, "Full text", before the fetch, for the bibliography-cut check by hand.
- `docs/process.md`, "Step 5: characterise and verify", to settle the selection errors.
- Each PDF full text, read around its `[bibliography removed]` line: `CorpusId_292863766.txt` lines 890–916, and `2405.13977.txt` lines 510–539.
- `ls` and `stat` of `graphs/model-collapse/evidence/` and the survey, to see what the stopped agents left on disk.
- I did not read git history or list `.git/`, and I read nothing outside this directory.

## Outside calls

None. I made no direct calls to Asta, WebSearch or WebFetch in this segment.
