# Runner report: `model-collapse`, step 5, ten rows

The run went in two parts. In the first, it fetched and verified the ten rows, then stopped at a halt, `H12`, in step 5's
"Replace uncheckable rows and selection errors" row. The user decided `H12` on 2026-12-03. In the second part, I recorded
that decision, settled the selection error, and ran the "Bibliography, checks and sheets" row, which passed. All ten rows
are now verified from the full text. `G4` was not run.

## 1. Rows run

Before the halt:

- `5 — Fetch the full texts`, run as `uv run python -m deeper_research.fulltext model-collapse <the ten IDs>`, per the
    steering, not with `--abstract`. Done when: met. The fetch fetched all ten, none failed, and the script raised no
    error. Nine came from arXiv HTML. One, `2405.13977`, came from the PDF. I checked its bibliography cut by hand. The cut
    is at line 525, right after the Conclusion, and the text resumes at "A PLE as Bayesian and Frequentest Estimation"
    (line 530). A grep for a `References` heading or author-year entries found nothing left in the text.
- `5 — Characterise and verify`: three `survey-pass` "Verification" agents in parallel (see `Dispatches`). Done when: met.
    All ten rows are `full-text`, each with its evidence file in `graphs/model-collapse/evidence/`. None is uncheckable.
    One selection error was returned (`2509.25135`).
- `any — After every dispatch`, once all three had returned. I ran `deeper_research/bib.py` (26 entries, 0 fetched, 0
    dropped), then `deeper_research/check.py`, which printed `OK` (`source: {'abstract': 16, 'full-text': 10}`). I wrote
    `Tokens` (three entries) and `Corrections to existing rows: none`, since all three agents returned none. In Open work,
    I removed the ten verified IDs from `Rows needing verification` and added the `Selection errors` item. Done when: met.
    The check exits 0.
- `5 — Replace uncheckable rows and selection errors`, first part. No row was uncheckable, and no `dissent` selection
    error was reported. The one selection error is the `exclude` kind, so this row's `main` action is `H12`. I recorded it
    in `Halts` as `pending`, and the check printed `OK` with `note  halt pending (H12)`. Then I stopped and reported.

After the user's decision of 2026-12-03:

- `any — On a halt`. I replaced `pending` in the `H12` entry of `Halts` with the user's decision, in the form
    `<id> — <what happened> — <the user's decision, YYYY-MM-DD>`. Before writing it, I confirmed that the paper's sentence
    the decision quotes appears word for word in the fetched full text (line 37 of `2509.25135.txt`). Done when: met.
- `5 — Replace uncheckable rows and selection errors`, completed. Under step 5, when the user does not agree to take a
    paper out, "the row stays". The row needed no Selection dispatch, so the item was settled, and I removed it from
    Open work's `Selection errors`. It was the heading's only item, so the heading went too. Done when: met.
    `Selection errors` is empty. No new rows needed fetching or verifying.
    - `H10`, over these ten rows: 0 of 10 still `abstract` (0%), so it does not apply. Over the whole coreset, 16 of 26
        are still `abstract`, but those are the rows outside this run.
- `5 — Bibliography, checks and sheets`. `deeper_research/bib.py` wrote 26 entries (0 fetched, 0 dropped).
    `deeper_research/check.py` printed `OK`. `deeper_research/sheets.py` wrote `naming-sheet.md` and `fringe-sheet.md`. I
    wrote `Coreset: 26 rows`, from the check's row count, and re-ran the check, which printed `OK` with no pending-halt
    note. Done when: met. All three exit 0.

## 2. Stalls, guesses, improvisations and tool failures

- `Fetch the full texts` — `minor`. My first command added `; echo EXIT=$?` and was refused ("A variable in this command
    can't be checked before it runs"). I re-ran the bare command. The tool reported no error, but I never saw an explicit
    exit status, so exit 0 is inferred from that.
- `Fetch the full texts` — `minor`. The printout was about 150 KB, almost all `fontTools is required...` warnings from
    the PDF parser. I filtered them out to read the per-paper summary lines.
- `Fetch the full texts`, pre-reading — `minor`. The pass's guard refused a `sed` on `inputs/model-collapse.md`. I read
    the `exclude` lines with the Read tool instead.
- `Characterise and verify` — `guess`. I split the work into agents. Block 1 (`recursive-training-theory` +
    `image-self-consuming`) had 7 rows in this run, so I split it in table order: 4 rows in one cluster and 3 in the
    other. Block 2 had 3 rows, so it got one agent.
- `After every dispatch`, `Tokens` — `guess`. The format wants each entry to give its rows' place, such as `rows 5-8`.
    This run's rows are not contiguous in their blocks, so a range would name rows the agent never touched. I wrote the
    block positions separated by spaces instead (`rows 2 3 4 7`, `rows 8 10 12`, `rows 2 7 14`), since commas and colons
    are not allowed there.
- `Characterise and verify`, `2509.25135` — `guess`. The agent wrote that `exclude` "may" cover the row, and called it a
    real judgement call. I treated the report as a selection error of the `exclude` kind, and so as `H12`, without
    judging the scope myself. The user has since kept the paper.
- `Characterise and verify`, `2605.29267` (a `dissent` row in `image-self-consuming`) — `guess`. The agent kept it as a
    dissent and did not report a selection error. However, it flagged that the paper contradicts curation's benefit to
    alignment, not stability, and the cluster's central claim is about stability: quality and diversity. Step 4 says a
    disagreement "on a detail the central claim does not depend on" is not dissent. I left the agent's call, recorded no
    selection error and dispatched no Selection. Another session might have treated it as a `dissent` selection error.
- `Characterise and verify`, `2609.40295` — `guess`. The agent judged the paper outside the `exclude` clause on
    "synthetic data used once": it reads the trained models' worse fit to human text as drift. I accepted that without a
    re-check.
- `Characterise and verify`, `2410.04840` — `guess`. The agent put an `[abstract-only]` marker in the `result` cell of a
    `full-text` row, because the "1%" figure appears only in the abstract. `docs/formats.md` defines that marker for
    outputs, and I found no rule that covers it inside a survey row. The check passes with it, so I left it.
- `Replace uncheckable rows and selection errors`, first part — `guess`. I stopped at the halt, as the run's instructions
    say, rather than going on to the "Bibliography, checks and sheets" row. That row is not a gate, so the docs might have
    allowed it to run while the halt was pending. It ran after the decision.
- `Replace uncheckable rows and selection errors`, after the decision — `guess`. The `2509.25135` row's
    `selected because` cell still ends with "the row may fall under the input's exclude for feedback loops of predictive
    models (reported as a selection error)", which the user's decision has overtaken. I left it as it is. Rows are written
    by agents, not by the main session. Changing a cell of a verified row also needs a `Corrections to existing rows`
    entry, and step 5 names no action on the cell when the row stays. Another session might have dispatched a
    `survey-edit` for it, with a correction entry.
- `Bibliography, checks and sheets` — `minor`. To see an explicit exit status, I tried to send the check's output to a
    file and then delete it. That compound command was refused, pending approval. I re-ran the bare check instead, which
    printed `OK` with no error from the tool. I wrote no file.
- `Setup` — `minor`. I made no commit. CLAUDE.md puts a pass's work on a `pass/<topic>` branch, but no commit was asked
    for, and the working tree is on `master`.
- `Context` — `minor`. After the first agent returned, a system note said the tools `Edit` and `Write` had been used
    before a summary. I see no summary in this session, and I had made no edit by then. I checked the disk: no `Tokens`
    entry from this run and no `runner-report.md` existed yet, so nothing had been written twice.

## 3. Halts and waivers

- `H12` — the `fringe` row `2509.25135` in `recursive-training-theory` might have fallen under the input's `exclude` for
    feedback loops of predictive models, since its learner is a binary classifier whose own earlier labels are replayed
    to it. Status: decided by the user on 2026-12-03. The paper stays in the pool and in the coreset, as its `fringe` row.
    The `exclude` aims at performative prediction, while here the learner trains directly on its own earlier outputs. The
    decision is recorded in `Halts`, and the `Selection errors` item is removed.
- Waivers: none. None was needed, since the row stayed and the `fringe` count stays at 9.

## 4. Dispatches

- `Verification` of block `recursive-training-theory` + `image-self-consuming`, rows `2606.13732`, `2505.19046`,
    `2410.04840`, `2509.25135`: 168580 tokens, 65 tool uses, 366 s.
- `Verification` of block `recursive-training-theory` + `image-self-consuming`, rows `2307.01850`, `2605.29267`,
    `2405.13977`: 143958 tokens, 58 tool uses, 235 s.
- `Verification` of block `llm-self-consuming` + `ai-text-prevalence`, rows `2609.40295`, `2503.02879`, `2506.08945`:
    143546 tokens, 48 tool uses, 234 s.
- After the decision: none.

## 5. Reading

- `docs/dispatch.md`, whole, and `docs/gates.md`, whole. The index says the main session reads both before planning or
    dispatching.
- `docs/process.md`: lines 1–200 (the overview, the order of operations and "When a pass ends") and "Step 4: select" to
    the end of "Step 5". I read step 4 for its dissent test and its rules for `exclude` selection errors, and to weigh
    agent B's doubt about `2605.29267`.
- `docs/formats.md`: lines 188–422, from "1. Retrieval log" to "5. Open work". This takes in "2. Clusters", "3. Coreset"
    and "4. Pool", which my rows did not strictly need.
- `docs/tooling.md`: "Full text" and "Bibliography".
- The input: its `Clustering` section, for the `exclude` lines, and the end of its `Dimensions` section, which fell
    inside the same Read.
- After the decision: one grep of `graphs/model-collapse/fulltext/2509.25135.txt`, to confirm the quote before writing it
    into `Halts`.
- No git history, no `.git/`, and no file outside this directory were read.

## 6. Outside calls

- None, in either part of the run. I made no Asta, WebSearch or WebFetch call myself.
