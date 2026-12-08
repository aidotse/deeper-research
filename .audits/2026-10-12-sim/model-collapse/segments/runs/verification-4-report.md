# Runner report: model-collapse, step 5 (seven rows)

Pass of 2026-11-12. This run covered step 5 of the order of operations in `docs/process.md`, from "Fetch the full texts"
through "Bibliography, checks and sheets". It was limited to the seven steered rows: 2505.19046, 2410.04840,
2307.01850, 2405.13977, 2609.40295, 2503.02879 and 2506.08945. It stopped after the "Bibliography, checks and sheets"
row. Gate `G4` was not run.

## 1. Rows run

1. `Fetch the full texts`. I ran `uv run python -m deeper_research.fulltext model-collapse <the seven IDs>`, naming the
   papers as the steering asked, instead of using `--abstract`.
   - `done when`: met. The command exited 0, and all seven papers were fetched. Six came from arXiv HTML. One,
     2405.13977, came from the PDF, with the bibliography cut at file line 525.
   - I checked that cut by hand. The `[bibliography removed]` line comes right after the Conclusion, and the text resumes
     at line 530 with "A PLE as Bayesian and Frequentest Estimation". I also searched the rest of the file for leftover
     reference-list text ("arXiv preprint", "In Proceedings", "Advances in Neural", "Journal of", "pp. N") and found
     none. So there was no line range to hand over, and no paper was unfetched or uncheckable.
2. `Characterise and verify`. I dispatched two `survey-pass` "Verification" agents in parallel, one per pair of clusters
   in the Clusters table's order:
   - `recursive-training-theory` + `image-self-consuming`: 2505.19046, 2410.04840, 2307.01850, 2405.13977;
   - `llm-self-consuming` + `ai-text-prevalence`: 2609.40295, 2503.02879, 2506.08945.
   - `done when`: met. All seven rows are now `full-text`, each with an evidence file in
     `graphs/model-collapse/evidence/`. None was corrected (they were all `abstract` drafts) and none was uncheckable.
   - I checked each report against the disk, by printing the four blocks and listing the evidence files. Two details are
     under section 2 below (the 2506.08945 developer count, and the `[abstract-only]` marker in 2410.04840).
3. `After every dispatch`, run once both agents had returned:
   - `uv run python -m deeper_research.bib model-collapse` printed "26 entries (0 fetched, 0 dropped)", and the check
     exited 0 (`OK`). No pool rows were added, so neither `pool` nor `assign late` ran.
   - In the log I appended both entries to `Tokens`, and added `Corrections to existing rows: none` (both agents
     returned none).
   - In Open work I removed the seven IDs from `Rows needing verification`, as both agents returned.
4. `Replace uncheckable rows`. There were no uncheckable rows, so I dispatched nothing.
   - `done when`: met trivially.
   - `H10`, counted over the seven rows as the steering asks: 0 of 7 are `abstract`-sourced (0%), so it did not fire.
5. `Bibliography, checks and sheets`. All three exited 0:
   - `bib`: 26 entries;
   - `check`: `OK`, 26 rows;
   - `sheets`: wrote `naming-sheet.md` and `fringe-sheet.md`.
   - I wrote `Coreset: 26 rows` from the check's row count. `done when`: met.
   - A final `check --status` exits 0, with `G0`–`G3` passed. Only `g4.h10` is open under `G4`: the script counts
     19 of 26 rows `abstract` (73%) across the whole coreset, while the steering counts the seven rows only. See section 2.

## 2. Stalls, guesses, improvisations and tool failures

- `Fetch the full texts`, `minor`: I could not check the guard's environment variable. A first Bash call that included
  `env` (to see whether `DEEPER_RESEARCH_PASS` was set) was refused by the permission check, so I dropped `env` and ran
  the rest of the call. I never learned whether the guard applies to the main session.
- `Fetch the full texts`, `minor` (tool failure): a command can't pipe output and read `$?` here. My first fetch call, with
  `| tail` and `echo EXIT=$?`, was refused by the permission check ("A variable in this command can't be checked"). I
  reran the plain command. Later, a combined bib/check/sheets call with `echo $?` was refused the same way, so I ran the
  three commands one at a time.
- `Fetch the full texts`, `minor` (tool failure): the fetch's printout was about 149 KB, almost all font warnings from
  pypdf ("fontTools is required..."). The harness saved it to a file outside the repo. A Grep with a look-ahead to filter
  the warnings failed, because ripgrep lacks look-around. I filtered with `grep -v '^fontTools'` instead. That read a file
  outside this directory; see section 5.
- `Fetch the full texts`, `guess`: the docs leave open how the main session checks a cut that looks clean. `docs/tooling.md`
  says to "read the lines around each `[bibliography removed]` line". I did that, and also searched the rest of the file
  for reference-list phrases. Another agent might have stopped at the surrounding lines.
- `Characterise and verify`, `guess`: the docs have no form of the Verification brief for a subset of a block's rows. The
  brief offers only "all, or only those still `abstract`", and the run's steering selected a subset. So I handed over
  the named rows, and told each agent that the other rows of its blocks were outside the run, and not to touch them or
  list them under Open work.
- `Characterise and verify`, `guess`: the brief does not say to tell a parallel agent to return its lines rather than
  write them. `docs/dispatch.md` says parallel agents do so. I told them explicitly, and that each write must happen as
  the row finishes.
- `Characterise and verify`, `minor`: one report overstated what changed on disk. The `llm-self-consuming` agent said it
  changed 2506.08945's developer count to 170,000. The row does not contain that figure. It gives "about 100k US
  developers and 2,000 sampled per country-year", which is the methods-section count. The evidence file quotes the
  abstract's 170,000 figure for `selected because` and the 100k figure for `datasets / models`. Both are supported, so I
  changed nothing.
- `Characterise and verify`, `guess`: 2410.04840's `result` cell contains an `[abstract-only]` marker, inside a
  `full-text` row. `docs/formats.md` defines that marker for outputs, not survey rows. The check passes with it, and the
  claim does come from the paper's own abstract, so I left it as the agent wrote it. A reviewer may want it reworded.
- `Characterise and verify`, `guess`: agents used the 73% share of mid-run checks. The first agent ran `check --gate G4`
  while the other agent was still writing; it read only, and wrote nothing based on it. I ran my check only after both
  had returned.
- `After every dispatch`, `guess`: whether to remove the other 19 rows' entries from Open work. The steering says not to
  list them under Open work. They were already listed in `Rows needing verification`, from step 4. "Leave the other 19
  rows as they are" could also mean removing their entries. I left those entries as they were, and neither added nor
  removed any. Only the seven verified rows were removed.
- `After every dispatch`, `guess`: the docs don't fix the order of `Tokens` entries from parallel agents. I appended the
  two entries in the order the agents returned: `llm-self-consuming+ai-text-prevalence` first.
- `After every dispatch`, `guess`: the agents changed several dimension values without logging them as corrections. The
  docs treat a rewritten draft as no correction, so `Corrections to existing rows` is `none`. The changes were:
  - `modality` `toy` -> `multiple` for 2410.04840 and 2405.13977;
  - `regime` `accumulate` -> `n/a` for 2609.40295.
  The `recursive-training-theory` agent flagged the `modality` and `evidence` choices for review (see its report).
- `Bibliography, checks and sheets`, `blocker` for `G4` (not run): the check computes `H10` over the whole coreset. So
  `g4.h10` stays open, at 73% (19 of 26 rows `abstract`). The 19 rows outside this run cause that number. Over the
  seven rows the steering names, the share is 0%, so I recorded no `H10` halt. Gate `G4` would certainly fail as things
  stand.

## 3. Halts and waivers

- None raised in this run. `Halts` and `Waivers` are as they were (four earlier halts, all decided; `Waivers: none`).
- `H10` was not recorded. Counted over the seven steered rows, it is 0 of 7. The script's whole-coreset count (73%) is
  noted under section 2.

## 4. Dispatches

| brief | scope | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| `survey-pass` "Verification" | `recursive-training-theory` + `image-self-consuming`: 2505.19046, 2410.04840, 2307.01850, 2405.13977 | 158224 | 60 | 311765 ms (about 5.2 min) |
| `survey-pass` "Verification" | `llm-self-consuming` + `ai-text-prevalence`: 2609.40295, 2503.02879, 2506.08945 | 142109 | 64 | 286843 ms (about 4.8 min) |

Each brief handed over:
- the clusters and the named rows;
- "papers not fetched: none";
- for the first agent, the PDF note on 2405.13977 (cut checked, no range to avoid);
- the `Dimensions` line, verbatim;
- the instruction to return its `Log:` and `Open work:` lines, and to write each row as it finishes.

## 5. Reading

- `docs/process.md`, lines 1–200. Beyond "Order of operations" and "When a pass ends", this range also covers the
  Overview and the start of the preflight section. I read them because they fell in the range.
- `docs/process.md`, lines 699–785. I needed "Step 5". The range also covers "Step 4: select" and "Sizing", read
  because they fell in it.
- `docs/dispatch.md`, the whole file (251 lines). I needed the main-session rules and the Verification brief; the
  other briefs came with it.
- `docs/tooling.md`, three ranges:
  - lines 1–90 ("Consistency check"), for what the check prints and how `H10` is counted; "Preflight" came with it;
  - "Guards" (lines 237–272), to know what the shell refuses on pipeline files;
  - lines 328–427: "Sheets" and "Full text", needed; "Graph viewer" and "Bibliography" came with it.
- `docs/formats.md`, "1. Retrieval log" (lines 187–318), for the `Tokens`, `Coreset` and `Corrections to existing rows`
  lines.
- The survey's log section (lines 1–34), the Clusters table, the four Coreset blocks and Open work, through `check --print`,
  the Read tool and the Grep tool.
- `graphs/model-collapse/fulltext/2405.13977.txt`, lines 500–549, plus a Grep of it. This was the hand check of the
  PDF's bibliography cut.
- Evidence file `graphs/model-collapse/evidence/2506.08945.md`, by Grep, to settle the developer-count discrepancy.
- Outside this directory, by accident:
  - I read the harness's saved copy of the fetch printout, under
    `/home/mauricio/.claude/projects/-tmp-deeper-research-sim/.../tool-results/`. First a failed Grep, then
    `grep -v '^fontTools'` in Bash.
  - The persisted output of a first `check --print Coreset` was also saved there; I did not open it.
- I did not read git history or list `.git/`. `tests/gates/` does not exist in this copy; I noticed this from an `ls` and
  did not need it.

## 6. Outside calls

- None by me: 0 Asta, 0 WebSearch, 0 WebFetch.
- After a context summary, the harness listed `mcp__asta__get_paper` among the "tools used before summary". I have no
  record of calling it myself. The `llm-self-consuming` agent reports a `get_paper` call (for 2506.08945's venue), which
  is a likely source. I can't rule out a main-session call from my own record, so treat my count of 0 as
  `UNVERIFIED`.
