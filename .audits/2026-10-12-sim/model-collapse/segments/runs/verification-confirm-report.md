# Runner report: `model-collapse`, step 5 to Gate `G4`

The pass is the pass of 2026-11-12. The run had two parts.

- In the first part, the bibliography script failed twice with an HTTP 403 from the arXiv API. That is halt `H3`, which
  I recorded as `pending` before stopping.
- On 2026-12-02 the user decided to continue. `deeper_research/bib.py` now falls back to arXiv's abstract pages when the
  API fails. I recorded the decision, reran the halted row and carried on to Gate `G4`.
- `G4` passed on 2026-12-02. The run stopped there, as instructed.

## 1. Rows run

### Before the halt

1. `any` / `--status` at the start (orientation, not a row): G0–G3 passed, next `G4`, 26 coreset rows, all `abstract`.
2. `5` / `Fetch the full texts`: `uv run python -m deeper_research.fulltext model-collapse --abstract`. Done when: met.
    - Exit 0, confirmed by a rerun, which kept the existing files.
    - 24 of 26 fetched: 23 from HTML, 1 from PDF (`2405.13977`).
    - Missing, with no open-access PDF: `CorpusId:286833714` and `CorpusId:288823387`.
    - I checked `2405.13977`'s bibliography cut by hand. `[bibliography removed]` is at line 525, right after the
      Conclusion, and the appendix is kept from line 530. A grep for reference-list markers found nothing left. So no
      line range went to Verification.
3. `5` / `Characterise and verify`: two `survey-pass` "Verification" agents in parallel. One had
    `recursive-training-theory` and `image-self-consuming`, the other `llm-self-consuming` and `ai-text-prevalence`.
    Done when: met. Every row ended verified (24, each with its evidence file) or uncheckable (2).
4. `any` / `After every dispatch`, after both had returned. Done when: met (check exit 0).
    - `bib` ran: 26 entries. The check printed `OK`, with `source: {'abstract': 2, 'full-text': 24}`, 8%.
    - On disk: 24 evidence files, 24 `full-text` rows, and two rows ending `(uncheckable: ...)`.
    - I wrote `Tokens` (two entries) and `Corrections to existing rows: none`.
    - I replaced the stale Open work `Rows needing verification` list, which held all 26 rows as "not yet verified",
      with the two uncheckable rows.
5. `5` / `Replace uncheckable rows, if any, except fringe`: one `survey-pass` "Selection" for `ai-text-prevalence`.
    - `CorpusId:286833714` is a `fringe` row, so it was not offered for replacement.
    - `CorpusId:288823387` was that cluster's frontier row. Selection replaced it with `2608.10715` and demoted it.
    - This row's done-when was met only after the decision, in step 3 of the next part.
6. `any` / `After every dispatch`, after Selection. Done when: not met before the halt.
    - I wrote `Demotions`, the `Tokens` entry and the Open work update.
    - `uv run python -m deeper_research.bib model-collapse` crashed with `urllib.error.HTTPError: HTTP Error 403:
      Forbidden`, raised in `bib.py`'s arXiv `fetch`. It failed again on the rerun.
    - The check failed `in coreset but not bib: ['2608.10715']` and `in bib but not coreset: ['CorpusId:288823387']`.
7. `any` / `On a halt`: I recorded `H3` in `Halts` with the decision `pending`, and stopped.

### After the user's decision (2026-12-02)

1. `any` / `On a halt`: I replaced `pending` with the user's decision, dated 2026-12-02, in the form `docs/gates.md`
    gives. Done when: met.
2. `any` / `After every dispatch`, after Selection, rerun. Done when: met.
    - `bib` exited 0: `note: 1 of 1 arXiv entries read from their abstract pages, since the arXiv API failed (HTTP
      403)`, then `bib: 26 entries (1 fetched, 1 dropped)`.
    - The check printed `OK`.
3. `5` / `Replace uncheckable rows`, continued: the new row went "through the fetch and verification rows again".
    Done when: met. The new row is verified, and 4% of rows are `abstract`, so `H10` (over 20%) is not met.
    - Fetch: `2608.10715` came from HTML, about 8,962 tokens. Exit 0, confirmed by a cached rerun.
      `CorpusId:286833714` is still missing. There was no PDF, so no bibliography cut to check.
    - Verification: one `survey-pass` agent, for that row only. The row is now `full-text`, with
      `evidence/2608.10715.md`.
    - After that dispatch: I added the `Tokens` entry and removed the row from `Rows needing verification`. Corrections:
      none returned.
    - Check: 25 evidence files, `bib: 26 entries (0 fetched, 0 dropped)`, `source: {'abstract': 1, 'full-text': 25}`,
      4%, `OK`.
4. `5` / `Bibliography, checks and sheets`: `bib`, `check`, then `sheets`. Done when: met; all exit 0.
    - The check gave `coreset: 26 rows`, and `sheets` wrote `naming-sheet.md` and `fringe-sheet.md`.
    - I wrote `Coreset: 26 rows` from the check's row count.
5. `5` / Gate `G4`: `uv run python -m deeper_research.check model-collapse --gate G4`. Done when: passed ("note G4
    passed", `OK`). I added `G4 2026-12-02` to `Gates`, and the plain check printed `OK`, `next G5`.

## 2. Stalls, guesses, improvisations and tool failures

- `5 / After every dispatch (bib)`, `blocker`: `deeper_research/bib.py` crashed twice with an HTTP 403 from the arXiv
  API, a Python traceback. I recorded `H3` as pending and stopped.
    - I also ran it a third time by accident, to see the head of the traceback, which also failed. That third call is in
      section 6.
    - I did not run `preflight` to diagnose the 403.
    - Resolved by the user's decision and the script change. The cause, that arXiv's API refuses this host, comes from
      the user, not from my own check.
- `On a halt (decision)`, `guess`: the docs give the form `<id> — <what happened> — <the user's decision, YYYY-MM-DD>`,
  but not how much of the decision to write. I wrote "continue", the reason given (the API refuses the host, and the
  pages answer), the script changes, and "rerun the halted row and carry on", dated 2026-12-02.
- `5 / Replace uncheckable rows`, `guess`: the row says the new rows go "through the fetch and verification rows again".
  The Verification brief says to hand over "only those still `abstract`", but that would include the uncheckable
  `fringe` row. I scoped the dispatch to `2608.10715` alone, since `CorpusId:286833714` is still unfetchable.
- `5 / After every dispatch`, `guess`: the docs do not say where `Corrections to existing rows`, `Demotions` and
  `Coreset` go in the log entry. I followed the order of the `docs/formats.md` template, just before `Tokens`:
  `Coreset`, then `Demotions`, then `Corrections`. The check accepted it.
- `5 / After every dispatch`, `guess`: Open work's `Rows needing verification` still listed all 26 rows as "not yet
  verified" from step 4. I replaced the whole list with what the agents returned, rather than editing it entry by entry.
  It now holds only `CorpusId:286833714`.
- `5 / Characterise and verify`, `guess`: I took the agents' judgement calls as written and did not re-judge them. The
  docs give the main session no rule for acting on these at step 5, so they are left for the user.
    - Two weak dissents: `2605.29267` and `2510.07226`.
    - Two `fringe` rows that retrain models which are not generative: `2002.05715` and `2509.25135`. Their scope is
      questionable.
    - Modality and regime changes. One agent's rule that toy theory plus image or text experiments counts as `multiple`
      differs from how another agent might code it.
- `5 / Replace uncheckable rows`, `guess`: I accepted `2608.10715`, 3 citations in total, as the frontier, rather than
  `2603.18161` (4.4 per month). The agent preferred an `Orientation` frontier candidate over citation rate. Another agent
  might have read the rule differently for a replacement.
    - Verification later found that `2608.10715` attributes the 57% figure to "Siler, 2026". It linked that to the
      demoted `CorpusId:288823387` through Asta's `get_paper`, not the cut bibliography.
    - It also matched "Yakura et al. 2024" to `2409.01754` by author and year only. That match is `UNVERIFIED`.
- `5 / Fetch the full texts`, `minor`: confirming the exit status took three tries.
    - `$?` in a command was refused by the permission check ("A variable in this command can't be checked").
    - A redirect into `graphs/model-collapse/` was refused by the guard.
    - A `set -o pipefail` form needed approval, so I did not use it.
    - I confirmed exit 0 with `>/dev/null 2>&1 && echo`, which reran the fetch; existing files were kept. I did the same
      after the decision.
- `5 / Fetch the full texts`, `minor`: the output had about 150 KB of `fontTools` warnings from PDF parsing. I filtered
  them out with `grep -v` to read the script's own lines.
- `5 / Replace uncheckable rows`, `minor`: the Selection brief lists the cluster's alignment. An `awk` to extract it from
  the Clusters table was refused by the guard, so I took `high` from the `--status` printout ("high 4").
- `5 / Characterise and verify`, `minor`: a `sed` to read two log lines was refused by the guard, which pointed me to the
  Read tool. I used Read with an offset.
- Setup, `minor`: the working branch is `master`, not `pass/model-collapse`, as `CLAUDE.md` asks for a pass. I made no
  commits, so nothing turned on it.
- Context, `minor`: after the first agent's notification, a harness note listed `Edit, Write` as tools used before a
  context summary. I have no record of any edit or write before that point in this run. My first edits to the survey came
  after both agents returned.

## 3. Halts and waivers

- `H3`, met in this run: `deeper_research/bib.py` failed twice with "HTTP Error 403: Forbidden" from the arXiv API.
    - Recorded as `pending`, then decided by the user on 2026-12-02: continue.
    - The decision is now in the `Halts` line. The halted row was rerun, and it passed.
- Earlier halts (`H3` twice, `H5`, `H7`) were already decided before this run. They are unchanged.
- `H10` is not met. Before the replacement, 2 of 26 rows (8%) were `abstract`; at `G4`, 1 of 26 (4%) is, the
  uncheckable `fringe` row `CorpusId:286833714`.
- Waivers: none.

## 4. Dispatches

| brief | scope | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| Verification | recursive-training-theory + image-self-consuming | 256553 | 132 | 642610 ms (about 10.7 min) |
| Verification | llm-self-consuming + ai-text-prevalence | 317820 | 130 | 654775 ms (about 10.9 min) |
| Selection, step 5 replacement | ai-text-prevalence, row CorpusId:288823387 | 59562 | 22 | 188920 ms (about 3.1 min) |
| Verification, replacement row | ai-text-prevalence, row 2608.10715 | 73985 | 19 | 89340 ms (about 1.5 min) |

Each brief followed the template in `docs/dispatch.md`:

- The two block Verification briefs handed over the papers the fetch missed, the PDF bibliography status and the
  `Dimensions` line.
- The Selection brief handed over the uncheckable row, the cluster's check lines, the `Orientation` frontier candidates
  and the `Dimensions` line.
- The replacement Verification brief handed over the fetch line for `2608.10715`, "no PDF", the `Dimensions` line, and
  the Selection agent's note that two cells and one claim were drafted from Asta snippets.

All four entries are in `Tokens`.

## 5. Reading

- `docs/process.md` lines 1–200, which cover more than step 5's rows: the overview, the full order of operations and
  "When a pass ends". I needed the halt definitions. Also "Step 5" (lines 769–788).
- `docs/dispatch.md` in full: it is required before any dispatch.
- `docs/tooling.md`, "Full text" and "Bibliography". After the decision, I reread "Preflight" and "Bibliography", as the
  user asked.
- `docs/verification.md`, "Outcomes".
- `docs/gates.md`, lines 41–120. That includes "Running a gate", "What has been done" and "Halts and waivers", beyond the
  `G4` row, for the halt-recording form.
- `docs/formats.md`, the "Pass YYYY-MM-DD" template and its notes (lines 192–316), for the log line forms.
- `docs/external_services.md`, "arXiv": read after the decision, as the user asked. I had not read
  `docs/external_services.md` before then. I made no direct outside calls; only the scripts called services.
- Heading lists of several docs, found by grep.
- The fetched text of `2405.13977`, lines 500–560, for the bibliography check the row requires.
- The survey, by `check --print` and Read: lines 20–24, 37–45, 71–76 and 376, to spot-check the agents' rows and write
  the log.
- No git history was read, and `.git/` was not listed. Nothing outside this directory was read, apart from the harness's
  own saved tool-output file for the first fetch printout.

## 6. Outside calls

- Asta: 0. WebSearch: 0. WebFetch: 0.
- Through scripts, not counted above:
    - `deeper_research.fulltext`: 5 runs, the 2nd, 3rd and 5th only cached. The 4th fetched `2608.10715`.
    - `deeper_research.bib`: 7 runs.
        - The 1st, at the first "After every dispatch", succeeded with nothing to fetch.
        - The next 3 failed with the 403.
        - After the decision, the first run read 1 entry from an arXiv abstract page. The other 2 fetched nothing new: one
          at the replacement Verification's "After every dispatch", one at `Bibliography, checks and sheets`.
