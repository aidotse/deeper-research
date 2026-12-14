# Runner report: pass of 2026-12-08, `model-collapse`, pause 5 (after Gate `G4`)

This segment began from your `H12` decisions of 2026-12-10, finished step 5, and ran Gate `G4`, which passed.

## Rows run

1. `any On a halt` (`H12`, your decisions). In `Halts`, I replaced `pending` with your three decisions:
   - `2609.40295` stays, with its row and role;
   - `2501.10476` leaves the pool and the coreset;
   - `2002.05715` stays, with its row and role.
2. `5 Replace uncheckable rows and selection errors`, carrying out `H12` as step 5 says. "If the user agrees, the paper leaves the pool"; a `fringe` row is not offered to Selection.
   - One `survey-edit` dispatch deleted `2501.10476`'s `fringe` row from the `ai-text-prevalence` block, and its Pool row. It confirmed both tables were intact.
   - `bib.py` dropped its entry, leaving 23.
   - `assign.py reject` recorded the paper in `rejected.md`, with your decision as the reason, so it is not collected again.
   - `assign.py late` refetched the pool: `Pool: 295 papers in scope, 236 with an arXiv ID`, which I pasted. It had no late papers to assign.
   - The check still failed `g1.expansion-added`: the expansion sheet's row 313, `2501.10476`, was a `yes` no longer in the pool. I re-judged that row `no` with `expand.py judge`, giving your decision as the reason.
   - The `Expansion` counts then changed, and `g1.expansion-line` failed. I ran `add-expand`, which was idempotent (added 0, recorded 0), and changed the first collection's `screened 1323: in scope 182, rejected 1141` to `in scope 181, rejected 1142`.
   - I wrote a `Demotions` entry (`not replaced`) and removed the three settled `Selection errors` items. I appended the survey-edit dispatch's `Tokens` entry.

   Done when: met. `Selection errors` is empty, with no new row to verify. Rows still uncheckable: 0%, below the 20% of `H10`. The check printed `OK`: 23 rows, 8 `fringe`.
3. `5 Bibliography, checks and sheets`. `bib.py` (23 entries), `check.py` (`OK`, 23 rows) and `sheets.py` all exited 0. I wrote `Coreset: 23 rows`. Done when: met.
4. `5 Gate G4`. `check --gate G4` printed `G4 passed`. I wrote `Gates: ... G4 2026-12-10`, and the plain check printed `OK` again. Done when: met.

## Stalls, guesses, improvisations and tool failures

- `5 Replace uncheckable rows and selection errors` — `guess`. How a paper leaves the pool. No script removes a pool row; `docs/tooling.md`'s "Pool table" covers adding, assigning and rejecting only. "Rules for re-runs" says only that removal needs your permission. The Pool table is "never written by hand", so I gave the deletion of the two rows to `survey-edit` as an exact, checkable change, which is its stated job. Another agent might have edited the tables itself.
- `5 Replace uncheckable rows and selection errors` — `guess`. The traces of the removed paper. I recorded it in `rejected.md` with `assign.py reject`, which accepts it once it is out of the pool. That stops the collectors from finding it again. The expansion sheet still said `yes` for it, which fails `G1`'s check that every `yes` is in the pool or in Open work. No Open work heading fits a paper you took out of scope, so I re-judged the sheet row `no` with your decision as the reason. `docs/tooling.md` lets a row be judged again.

  The spec does not say who records a scope verdict that you gave, at a halt, on a sheet row. Usually only `survey-screen` agents judge sheet rows, and "until the next step runs". I ran `judge` myself, to write your verdict, not a judgement of mine.
- `5 Replace uncheckable rows and selection errors` — `guess`. Which log line records the coreset row leaving. I used `Demotions` with `not replaced`, the form `docs/formats.md` gives for an unreplaced row. `Corrections to existing rows` would also fit a removal.
- `5 Replace uncheckable rows and selection errors` — `minor`. The evidence file `graphs/model-collapse/evidence/2501.10476.md` stays on disk. Only the scripts and the verifying agents write in `graphs/`, and no row deletes an evidence file. The check does not flag it.
- `5 Gate G4` — `minor`. `2501.10476` still appears in another pool row's `cites` cell, where `pool.py` lists it. The check does not flag this.

## Halts and waivers

- `H5`, `H7` — as you decided on 2026-12-09.
- `H12` — decided by you on 2026-12-10, paper by paper: `2609.40295` stays; `2501.10476` leaves the pool and its `fringe` row leaves the coreset; `2002.05715` stays. Carried out as above.
- No halt is pending, and there are no waivers.

## Dispatches

- `survey-edit`, the `H12` removal of `2501.10476`. The brief: the exact change, deleting its Coreset row in `ai-text-prevalence` and its Pool row, quoted with line numbers. It was told to touch no other line and to confirm with Grep. 23913 tokens, 10 tool uses, 23942 ms.

## Reading

- `docs/tooling.md`, "Pool table" and "Screening sheets": to find whether a script removes a pool paper, and `judge`'s input form.
- `docs/process.md`, "Rules for re-runs": the deletion rule for `H12`.
- `grep` of the survey and the expansion sheet for `2501.10476`: to find its rows, and the sheet row's `s2` ID.
- The 3 `Selection errors` lines of the survey, with the Read tool, to remove them exactly.
- I did not read git history or list `.git/`, and I read nothing outside this directory.

## Outside calls

None. I made no direct calls to Asta, WebSearch or WebFetch in this segment.
