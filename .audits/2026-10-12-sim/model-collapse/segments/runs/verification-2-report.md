# Runner report: `model-collapse`, step 5 (seven rows)

Pass of 2026-11-12, run on 2026-12-01. Scope: the seven coreset rows `2505.19046`, `2410.04840`, `2307.01850`,
`2405.13977`, `2609.40295`, `2503.02879` and `2506.08945`. The other 19 rows were left as they were.

## 1. Rows run

1. `Fetch the full texts`. I ran `uv run python -m deeper_research.fulltext model-collapse <the seven IDs>`, naming the
   papers instead of using `--abstract`, as the steering said.
   - Done when: met. The command exited normally, and all seven papers were fetched, so none is uncheckable. Six came
     from arXiv HTML. `2405.13977` came from the PDF.
   - The hand check of that PDF's bibliography cut found it clean. The `[bibliography removed]` line is at line 525,
     and the conclusion ends just before it. The appendix resumes at line 530 ("A PLE as Bayesian and Frequentest
     Estimation"). A Grep for `References`, `Bibliography`, "arXiv preprint" and "In Proceedings of" found nothing, so
     no reference list is left in the text.
2. `Characterise and verify`. I dispatched two `survey-pass` "Verification" agents in parallel, by cluster pairs in the
   Clusters table's order: `recursive-training-theory` with `image-self-consuming`, and `llm-self-consuming` with
   `ai-text-prevalence`.
   - Done when: met. All seven rows are verified, with `source` `full-text` and an evidence file each. None is
     corrected or uncheckable.
3. `After every dispatch`, run once after both agents had returned.
   - I ran `bib` first, since the coreset changed: 26 entries. No pool rows were added, so neither `pool` nor
     `assign late` ran. The plain `check` then printed `OK`.
   - I appended both entries to `Tokens`.
   - I wrote the agents' `Log:` line as `Corrections to existing rows: none`.
   - Both agents returned `Open work:` as "none", and asked me to remove their rows. I removed the seven IDs from
     `Rows needing verification`.
   - Done when: met. The check exits 0.
4. `Replace uncheckable rows`. Not run: its condition did not arise, since no row is uncheckable.
   - `H10`, counted over the seven rows as the steering says: 0 of 7 are still `abstract`, which is 0%. No halt.
5. `Bibliography, checks and sheets`. I ran `bib` (26 entries, 0 fetched, 0 dropped), then `check`, then `sheets`. The
   sheets wrote `naming-sheet.md` and `fringe-sheet.md`.
   - I wrote `Coreset: 26 rows`, from the check's row count, and ran the check again: `OK`.
   - Done when: met. All three exited 0.

I did not run Gate `G4`.

## 2. Stalls, guesses, improvisations and tool failures

- `Fetch the full texts`, `minor` (tool failure). My first try at the fetch, with `; echo EXIT $?` appended, was refused
  by the permission check: "a variable in this command can't be checked". I reran the command bare.
- `Fetch the full texts`, `minor`. The fetch printed about 149 KB of `fontTools is required…` warnings, from the PDF
  parser on `2405.13977`. The harness saved the output to a file. I filtered the warnings out with `grep -v` to read the
  per-paper notes.
- `Fetch the full texts`, `minor` (tool failure). For the hand check, I first tried `grep … | head` on the full-text
  file. The pass's guard refused it: "`head` reads … a pipeline file. Read it with the Read tool". I used Grep and Read
  instead.
- `Characterise and verify`, `guess`. The Verification brief's `Scope` gives "which rows: all, or only those still
  `abstract`". The steering asked for seven named rows, so I listed them by ID. I also told each agent to leave the
  block's other rows alone and not to report them under Open work. The brief has no form for a named subset of rows.
- `Characterise and verify`, `guess` (agents' judgement calls, for review). These calls were made by the agents. I did
  not change them, and I report them because another agent might have chosen differently.
  - `2506.08945` `modality`: kept as `text`, although the paper studies Python source code. The input's values have no
    code category, and its rule "never the nearest value" argues for `n/a`.
  - `2609.40295` `regime`: changed from `accumulate` to `n/a`. Each of its 800 models is a single pretraining run on a
    fixed mix of data, with no generations.
  - `2410.04840` and `2405.13977` `modality`: changed from `toy` to `multiple`. Each pairs a toy model with real image
    experiments, and `2410.04840` adds text experiments.
  - `2410.04840` `evidence`: kept as `proven`. Its theorems hold only in an asymptotic scaling limit. The agent called
    `derived` arguable, but `derived` is not one of the values in the check's tally. `UNVERIFIED` whether the input lists
    it.
  - `2307.01850`: the fetched text is arXiv v1. The agent did not check the `ICLR 2024` venue, or whether the
    camera-ready version differs.
  - Fringe rows: the "the only row to…" claims compare a paper with the rest of the coreset. Full text cannot verify
    that, so only the claims about each paper were checked.
- `After every dispatch`, `guess`. The agents returned `Corrections to existing rows: none`, and I wrote it as a log
  line. The docs give `none` as a valid form, but do not say whether a step with no corrections must write the line.
- `After every dispatch`, `minor`. The `Rows needing verification` entries were removed by me, on the agents' request.
  `docs/formats.md` says "verification removes the ones it verifies". For agents running in parallel, removing an
  entry, as opposed to adding one, is not spelled out among the `Open work:` lines the main session writes.
- `Bibliography, checks and sheets`, `minor`. The `Coreset` line has two possible writers: this row, and "After every
  dispatch" ("if … step 5 has written the line"). I read that as this row creating the line, so I wrote it here.
- `Bibliography, checks and sheets`, `blocker` for `G4`, which is outside this run. Counted over the whole coreset, 19 of
  26 rows (73%) are still `abstract`. The check prints "73% abstract-sourced; after step 5, more than 20% halts the pass
  (H10)". So `--gate G4` would certainly fail on `g4.h10` until the other 19 rows are verified, or `H10` is recorded.
  Following the steering, I counted `H10` over the seven rows and did not record it.
- Session setup, `minor`. The SessionStart hook warned "no Asta MCP server is configured". Verification needs no Asta:
  snippet search is optional. `UNVERIFIED` whether either agent tried Asta.
- Session setup, `minor` (tool failure). I tried `git checkout -b pass/model-collapse`, chained with the status command,
  for the branch rule in `CLAUDE.md`. The permission check asked for approval, so nothing ran. I made no commits, and
  the working branch is still `master`.
- Session setup, `minor`. I scheduled a fallback wakeup (1800 s) while the agents ran. It may still fire after this
  report.

## 3. Halts and waivers

- None in this run. No halt was met, so nothing was added to `Halts`.
- `H10` over the seven rows: 0 of 7. Over all 26 rows it would be 73%. See section 2.
- The earlier halts already in the log (`H3` twice, `H5`, `H7`) are decided, and I did not touch them.
- `Waivers`: still `none`.

## 4. Dispatches

| dispatch | brief | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| Verification, `recursive-training-theory` + `image-self-consuming` | Verification, step 5, rows `2505.19046`, `2410.04840`, `2307.01850`, `2405.13977` | 167320 | 57 | 285.7 s |
| Verification, `llm-self-consuming` + `ai-text-prevalence` | Verification, step 5, rows `2609.40295`, `2503.02879`, `2506.08945` | 130110 | 56 | 270.9 s |

What each brief handed over:

- Both: the scope, by cluster pair and by row ID; that every other row is outside this run; and the `Dimensions` line,
  "declared in the input". Both had to return their `Log:` and `Open work:` lines rather than write them, and to write
  each row as it finished.
- Both: the papers the fetch could not fetch, which was none.
- The first agent: that `2405.13977` is PDF-sourced, with its cut checked by hand and no line range to avoid.
- The second agent: that its three papers are all HTML-sourced.

My spot checks of the agents' work:

- `2506.08945`: its quote "About 29% of Python functions in the US were generated by AI by the end of 2024" is in the
  full text, under `Results`.
- `2609.40295`: its 41% figure appears only in the abstract, as the agent marked it.
- All seven rows are `full-text` on disk.
- The check, which matches every evidence quote against the full text, passed.

## 5. Reading

Beyond the sections my rows needed:

- `docs/gates.md`, read whole. I needed "Running a gate" and "Halts and waivers", plus the `G4` row for the `H10` and
  evidence rules.
- `docs/process.md`, lines 699–768. This is Step 4 and "Sizing", read along with Step 5, which my rows needed. They were
  in the same range I read; I did not need them.
- `docs/dispatch.md`, read whole. Only "Rules for the main session" and the Verification brief were needed.
- `docs/formats.md`, lines 187–436. I needed "1. Retrieval log" and "5. Open work". The same read also took in
  "2. Clusters", "3. Coreset", "4. Pool" and "Analytic dimensions".
- `inputs/model-collapse.md`: a Grep for the `regime` and `modality` definitions, to spot-check the agents' dimension
  calls.
- `docs/verification.md`, "Recording the evidence" and "Outcomes": for the Verify row's `done when`, and the outcome
  states.

No git history was read, and nothing outside this directory was read.

## 6. Outside calls

None. I made no calls to Asta, WebSearch or WebFetch myself (0 of each). The arXiv fetches were made by
`deeper_research/fulltext.py` and `deeper_research/bib.py`.
