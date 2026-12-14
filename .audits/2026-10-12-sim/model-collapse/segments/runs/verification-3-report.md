# Runner report — `model-collapse`, step 5, seven rows

Run on 2026-12-01, for the pass of 2026-11-12. Scope: the seven coreset rows `2505.19046`, `2410.04840`, `2307.01850`,
`2405.13977`, `2609.40295`, `2503.02879`, `2506.08945`. The other 19 rows were left as they were. The run stopped after
the "Bibliography, checks and sheets" row. Gate `G4` was not run.

## 1. Rows run

1. `5 — Fetch the full texts`. I ran `uv run python -m deeper_research.fulltext model-collapse` with the seven IDs, as
   the steering asked, not `--abstract`. All seven were fetched: six from HTML, and `2405.13977` from PDF. Nothing failed
   to fetch. I checked the PDF's bibliography cut by hand. The `[bibliography removed]` line (line 525) sits cleanly
   between the Conclusion and Appendix A, and no reference list remains anywhere else in the text. Done when: met.
2. `5 — Characterise and verify`. Two `survey-pass` "Verification" agents ran in parallel:
   `recursive-training-theory` with `image-self-consuming` (4 rows), and `llm-self-consuming` with `ai-text-prevalence`
   (3 rows). All seven rows are now `full-text`, each with an evidence file in `graphs/model-collapse/evidence/`. None is
   uncheckable. Done when: met.
   - `After every dispatch`, run once after both agents had returned. `bib` gave 26 entries. I wrote the
     `Corrections to existing rows: none` line, appended both `Tokens` entries, and removed the seven IDs from Open
     work's `Rows needing verification`. No pool rows were added, so neither `pool` nor `late` ran. `check` printed `OK`.
3. `5 — Replace uncheckable rows`. Not run, because no row in scope was uncheckable. Over the seven rows, the
   `abstract` share is 0 of 7 (0%), so `H10` does not trigger. Done when: met, since nothing needed replacing.
4. `5 — Bibliography, checks and sheets`. `bib` gave 26 entries, 0 fetched and 0 dropped. `check` printed `OK` with 26
   rows. I then wrote `Coreset: 26 rows` from that count. `sheets` rewrote `naming-sheet.md` and `fringe-sheet.md`. A
   second `check`, run after the `Coreset` line was in place, also printed `OK`. Done when: met, since all exited 0.

## 2. Stalls, guesses, improvisations and tool failures

- `Characterise and verify` — `minor`. The SessionStart hook warned that no Asta MCP server is configured. The
  Verification brief lists snippet search only as a way to find passages, so I did not halt. I added a note to both
  briefs telling the agents to work from `fulltext.py show` and Grep if Asta failed. Both reported that they never used
  Asta. I made no Asta call to test whether it works.
- `Characterise and verify` — `guess`. That Asta note is an addition the brief format does not include. Another main
  session might have left it out.
- `Fetch the full texts` — `minor`. My first attempt chained `fulltext` with `tail` and `echo $?`, and the permission
  check asked for approval. I reran the command on its own. That means I never saw the exit status directly. I took it
  as 0 because the Bash tool reported no error and the printout listed all seven papers as fetched.
- `Fetch the full texts` — `minor`. The printout was long, mostly `fontTools` warnings from the PDF parser. A Grep with
  a lookahead failed because ripgrep does not support lookahead, so I filtered the printout with `grep -v` instead.
- `Fetch the full texts` (PDF cut check) — `minor`. The pass's guard refused a `tail` on the fetched text and pointed me
  to the Read tool, which I then used.
- `After every dispatch` — `guess`. Each `Tokens` entry names its scope by its two clusters, as in
  `Verification recursive-training-theory+image-self-consuming`, although each agent verified only some of those
  clusters' rows. Another session might have named the row IDs instead.
- `After every dispatch` — `guess`. The log had no `Corrections to existing rows` line. Both agents returned `none`,
  because every row they rewrote was an `abstract` draft. I wrote the line as `none`. The docs do not say whether the
  line should be written at all when there is nothing to record. For `Demotions` they say it should not, but they say
  nothing about `Corrections`.
- `Bibliography, checks and sheets` — `minor`. The `Coreset` line comes "from the check's row count". I wrote it after
  the first check and before `sheets`, then ran the check again to confirm it.
- `H10` — `minor`. Under the steering, `H10`'s share is 0 of 7, so I did not record a halt. Across the whole coreset,
  the check reports 73% (19 of 26 rows) still `abstract`. `G4`'s `g4.h10` counts over all 26 rows, so it would fail if
  `G4` were run now. `G4` was outside this run.
- `Characterise and verify`, agent judgement calls — `guess`. Step 5 only replaces uncheckable rows, so I acted on none
  of the following. I am passing them on for review:
  - `2609.40295` stays `frontier` of `llm-self-consuming`. The verifier notes that the paper says itself it is not a
    model-collapse loop: it runs one pretraining round on a fixed mix of human and AI text. Its `regime` became `n/a`.
    Whether it should keep the frontier slot is a judgement for the user or a later Selection.
  - `2503.02879` stays `fringe` in `llm-self-consuming`, although part of it measures AI-text prevalence.
  - `2405.13977`: the paper's own table contradicts its text. At a 2:1 imbalance its fairness ratio is 2.1703, against
    the baseline's 1.5817. The row reports both numbers.
  - The venues `ICLR 2024` (`2307.01850`) and `NeurIPS 2025` (`2505.19046`) are not confirmed by the fetched texts.
    They were left as they were, and are `UNVERIFIED` here.
  - The `modality` cells of `2410.04840` and `2405.13977` changed from `toy` to `multiple`.
  - `2410.04840`'s result cell carries `[abstract-only]` for the "1%" figure. `docs/verification.md` allows this.
- Spot checks — `minor`. I checked one reported change against the text: the 170,000 developers in `2506.08945`'s
  fetched abstract, which is correct. I also read the rows of `2410.04840` and `2307.01850` on disk, and they match the
  reports. Everything else rests on the reports and on `check.py`, which found every quote verbatim.
- Session anomaly — `minor`. A system reminder listed "Edit, Write" as tools used before a summary, at a point where I
  had used neither. I ran `git status` to confirm that the only changes were the agents' survey edits and evidence files.

## 3. Halts and waivers

- None recorded in this run. `Halts` and `Waivers` are unchanged.
- `H10` was not triggered under the steering's count, which gives 0 of 7 rows `abstract`. The whole coreset's 73% would
  fail `g4.h10` at `G4`, which this run did not reach.

## 4. Dispatches

| brief | scope | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| `survey-pass` "Verification" | `recursive-training-theory` + `image-self-consuming`: `2505.19046`, `2410.04840`, `2307.01850`, `2405.13977` | 158603 | 64 | 338717 ms (about 5.6 min) |
| `survey-pass` "Verification" | `llm-self-consuming` + `ai-text-prevalence`: `2609.40295`, `2503.02879`, `2506.08945` | 129372 | 44 | 192016 ms (about 3.2 min) |

## 5. Reading

- `docs/process.md`: lines 1–200 (overview, order of operations and "When a pass ends") and lines 699–788 (step 4 and
  step 5). I read step 4 in full to understand the roles the agents might query, which is slightly more than step 5
  needs.
- `docs/dispatch.md`, the whole file, as the index requires before any dispatch.
- `docs/gates.md`, the whole file, as the index requires before planning a pass.
- `docs/tooling.md`: "Full text" and "Bibliography".
- `docs/formats.md`: "1. Retrieval log" through "5. Open work", for the log lines I wrote.
- `docs/verification.md`: only a Grep hit (lines 103–104) on `[abstract-only]`, to check the marker an agent used.
- The survey, through `check --status` and `--print` of `Coreset`, `Retrieval log` and `Open work`, plus Grep for the
  `Halts` and `Tokens` lines.
- No git history and nothing outside this directory was read. `docs/roadmap.md` was not read, created or updated.

## 6. Outside calls

- Asta: 0. WebSearch: 0. WebFetch: 0.
- The scripts made their own calls to arXiv and Semantic Scholar through `fulltext` and `bib`.
