# Runner report: `model-collapse`, pass of 2026-10-12, step 1 through Gate `G1`

Gate `G1` passed on 2026-11-12. I added it to the `Gates` line, which now reads `G0 2026-10-12, G1 2026-11-12`, and the
run stopped there. The pool holds 222 papers, 182 of them with an arXiv ID.

The run met three halts on the way. All three were recorded as `H3`, and the user decided each one on 2026-11-12, with
`continue`. No halt is pending.

1. Five abstract-less rows on the expansion sheet, and refused multi-line `judge` calls.
2. A sixth abstract-less row, row 730.
3. A network outage that crashed `fringe collect`.

## 1. Rows run

### Before the first halt

1. `Status`. Before step 1 I ran `uv run python -m deeper_research.check model-collapse --status`. It showed `G0`
   passed and `G1` with 9 open requirements.
2. `Step 1, Orient`, by `survey-pass` "Orient". `Done when` met:
   - Both seeds are in the pool: `2305.17493` and `2404.01413`. I checked their Pool rows.
   - Every frontier candidate is in the pool. The `g1.orientation` requirement cleared under `--status`.
   - `Errored queries: none`.
   - Orientation stopped by its rule: two consecutive queries added no new frontier candidate.
   - The agent wrote `Orientation`, `Errored queries` and `Recency window` (2026-05-12 to 2026-11-12). It added 67 Pool
     rows and 10 rejections to `rejected.md`. It wrote no Open work.
3. `After every dispatch`, for Orient. `Done when` met:
   - `uv run python -m deeper_research.pool model-collapse` fetched 67 papers, with 0 unresolved and 0 without an
     embedding. I pasted its `Pool` line.
   - I appended `Orient: 163619` to `Tokens`.
   - The plain check exited 0.
4. `Step 2, Collect expansion candidates`: `uv run python -m deeper_research.expand collect model-collapse`. `Done when`
   met: exit 0, with no `not found` start paper.
   - The sheet `expand-screen.md` got 1,172 rows.
   - Not put on the sheet: 58 already in the pool, 6 rejected earlier, 12 another record and 305 with no abstract.
   - The Graph API answered with many 429s, which the script's own retries absorbed.
5. `Step 2, Screen expansion candidates`, first round: 12 `survey-screen` "Screening" agents in parallel, over rows
   1–100, 101–200, …, 1001–1100 and 1101–1172. `Done when` not met: 777 of 1,172 rows were left unjudged.
   - 4 ranges finished: 101–200, 401–500, 801–900 (all but 5 rows) and 901–1000.
   - 8 ranges stopped with `STOP:` and wrote nothing, because the permission system refused their multi-line `judge`
     call.
   - Rows 801–900 left 5 rows unjudged, whose abstract was only `,`. This was the first halt.
6. `After every dispatch`, for that round: I appended 12 `Tokens` entries, and the plain check exited 0. No screening
   agent touches the pool, so no fetch was needed.
7. `On a halt`: I recorded `H3` with `pending` in `Halts`, wrote the first report and stopped.

### After the first decision

1. `On a halt`, completed. I re-read the changed spec sections: `docs/process.md`, "Screening for scope";
   `docs/tooling.md`, "Screening sheets"; and `.claude/agents/survey-screen.md`. I confirmed the sheet was as the user
   described:
   - 1,167 rows, with 772 unjudged in exactly 1–100, 201–400, 501–800 and 996–1167.
   - The row boundaries are in place.

   I replaced `pending` with the decision, in the form `docs/gates.md` gives. The plain check exited 0.
2. `Step 2, Screen expansion candidates`, second round: 8 `survey-screen` "Screening" agents in parallel, over rows
   1–100, 201–300, 301–400, 501–600, 601–700, 701–800, 996–1095 and 1096–1167. `Done when` met on its face: every row was
   `yes` or `no` with a reason.
   - The catch was row 730: judged `yes` from its title alone, against the spec.
3. `After every dispatch`, for that round: I appended 8 `Tokens` entries, and the plain check exited 0.
4. `On a halt`: before Reconciling, I searched the sheet for any other row whose abstract cell has no letter. Row 730 was
   the only one. I recorded a second `H3` with `pending` and stopped.

### After the second decision

1. `On a halt`, completed. I confirmed the sheet: 1,166 rows, with 134 `yes`, 1,032 `no` and 0 unjudged. No abstract
   cell lacks a letter. I replaced `pending` with the decision, and the plain check exited 0.
2. `Step 2, Reconcile expansion verdicts`, by one `survey-screen` "Reconciling" agent, over rows 1–1166. `Done when`
   met:
   - It found 7 split groups, decided each once, and re-judged 14 rows: 7 to `yes` and 7 to `no`.
   - Two groups are `undecided (in)`.
   - I checked the 15 rows it named against the `verdicts` printout, and they match its report.
3. `After every dispatch`, for Reconciling: I wrote its `Reconciliation` line and appended its `Tokens`. The plain check
   exited 0.
4. `Step 2, Add expansion candidates`: `uv run python -m deeper_research.assign add-expand model-collapse`. `Done when`
   met:
   - Exit 0. It added 134 papers and recorded 1,031 rejections.
   - It reported no `no` for a pool paper, and listed nothing for Open work.
   - I pasted its `Expansion` line.
5. `Step 2, Fetch pool data`: `uv run python -m deeper_research.pool model-collapse`. `Done when` met:
   - Exit 0, with 0 unresolved and 0 without an embedding.
   - `Pool`: 201 papers in scope, 168 with an arXiv ID.
   - The check notes no unfetched paper.
6. `Step 2, Collect fringe candidates`: `uv run python -m deeper_research.fringe collect model-collapse`. `Done when` not
   met:
   - The script crashed with a Python traceback after its own retries.
   - The error was `urllib.error.URLError: <urlopen error [Errno -3] Temporary failure in name resolution>`.
   - It wrote nothing.
7. `On a halt`: I recorded a third `H3` with `pending` and stopped.

### After the third decision

1. `On a halt`, completed. I replaced `pending` with the decision: a passing network outage, so `fringe collect` is
   rerun.
2. `Step 2, Collect fringe candidates`, rerun. `Done when` met: exit 0.
   - `hidden`: 57 candidates, from 811 out-of-pool references cited by at least two pool papers.
   - `new`: 60 candidates. It was seeded from the 20 frontier candidates and the 10 pool papers most cited within the
     pool.
   - Not collected: 184 + 4 already rejected, 1 another record of a pool paper, and 2 with no abstract.
   - The sheet `fringe-screen.md` has 117 rows. My Grep for an abstract cell with no letter found none.
3. `Step 2, Screen fringe candidates`: 2 `survey-screen` "Screening" agents, blind, in parallel, over rows 1–100 and
   101–117. `Done when` met:
   - `fringe verdicts` printed "117 row(s): 17 yes, 100 no, 0 unjudged".
   - Neither agent stopped. One row, 102, was judged from Semantic Scholar's labelled `tldr`, as the changed spec allows.
4. `After every dispatch`, for that round: I appended 2 `Tokens` entries, and the plain check exited 0.
5. `Step 2, Reconcile fringe verdicts`: one `survey-screen` "Reconciling" agent, blind, over rows 1–117. `Done when`
   met:
   - It found 2 split groups. The input decides neither, so both are `undecided (in)`.
   - It re-judged rows 3, 14, 19 and 38 from `no` to `yes`.
   - I checked those 4 rows on the `verdicts` printout. The totals are 21 `yes`, 96 `no` and 0 unjudged.
6. `After every dispatch`, for Reconciling: I added its part to the `Reconciliation` line, after the expansion part, and
   appended its `Tokens`. The plain check exited 0.
7. `Step 2, Add fringe candidates`: `uv run python -m deeper_research.assign add-fringe model-collapse`. `Done when` met:
   exit 0, with 21 added.
   - I pasted its `Fringe` line: "collected 2026-11-12: hidden 57, new 60 candidates (117 unique); in scope 21; added to
     the pool 21, of which 7 without an arXiv ID; no ID, not added 0".
   - Nothing went to Open work.
8. `Step 2, Fetch again`: `uv run python -m deeper_research.pool model-collapse`. `Done when` met:
   - Exit 0, with 0 unresolved and 0 without an embedding.
   - I replaced the `Pool` line: "222 papers in scope, 182 with an arXiv ID; metadata fetched 2026-11-12".
   - The plain check exited 0.
9. `Gate G1`: `uv run python -m deeper_research.check model-collapse --gate G1`. It passed: "G1 passed: add
   `G1 <today>` to the log's `Gates` line". I added `G1 2026-11-12`, and the plain check exited 0.

I did not start step 3.

## 2. Stalls, guesses, improvisations and tool failures

### Before the first halt

- `Step 2 Screening`, `blocker`: abstract-less rows on the sheet. The user decided this halt.
  - `deeper_research/expand.py collect` put 5 candidates on `expand-screen.md` whose abstract cell was only `,`. They
    were rows 861, 866, 870, 871 and 876.
  - The spec forbids screening them, editing the sheet by hand, and programs of the agents' own. No script removes a
    row.
  - The consequence: `add-expand` and `G1` could not pass.
  - What I did: recorded a halt and stopped. The user changed the collectors and took the rows off the sheet.
- `Step 2 Screening`, `blocker`: the permission system denied the `judge` call. This is resolved: the docs now say to
  keep the command on one line, and no later agent was denied.
  - 8 of 12 first-round agents had their first `printf … | uv run python -m deeper_research.expand judge model-collapse`
    call denied ("Permission to use Bash has been denied"). That call was the multi-line form with `\` continuations,
    as `docs/tooling.md` showed it then. They stopped with nothing written.
  - The other 4 agents hit the same denial, retried the same command on a single line, and it went through.
- `Step 2 Screening`, `guess`: the agents' `STOP:` ids.
  - The 8 permission STOP reports carried ids no halt fits. `docs/dispatch.md` says a `STOP:` report is a halt. But
    "When a pass ends" is the only definition of a halt, and it has no permission-denied case.
  - What I did: I did not log them as separate halts. I folded the unjudged ranges into the one `H3` entry's sentence.
    Another agent might have logged a second halt.
- `Step 2 Screening`, `guess`: which halt ID to use. `H3` is "a script fails after its own retries". Here the collector
  ran without failing, but wrote rows it should not have. What I did: used `H3` as the closest fit. `H9` does not
  apply, because `check.py` passed.
- `Step 2 Collect`, `minor`, my own error: I re-ran `expand collect` once more after it had finished, only to see the
  head of its printout.
  - The docs say a rerun replaces the round's record and appends only what is new.
  - I confirmed the result: 1,172 rows still, and 1 round in `expand.json`. That run made more Graph API calls, but no
    model calls.
- `Step 1`, `guess`: the recency window.
  - The pass is dated 2026-10-12, but the recency queries ran on 2026-11-12. The docs say the window ends on the day the
    queries run.
  - What I did: handed over 2026-05-12 to 2026-11-12. A window anchored on the pass date would have been 2026-04-12 to
    2026-10-12.
- `Step 1`, `guess`, by the Orient agent: frontier dating.
  - It counted `2606.05168` and `2608.21366` as inside the window from their arXiv IDs, against Semantic Scholar dates
    in March and April 2026. It did not check the first-version dates (`UNVERIFIED`).
  - It also listed `CorpusId:286833714`, a PRL paper dated 2026-03-24, as a frontier candidate, because of May 2026
    press coverage.
  - Not acted on. These are for the user's review.
- `Step 1`, `guess`, by the Orient agent: borderline scope.
  - Papers kept in as borderline: `2607.17043`, `2502.08924`, `2506.15690`, `2609.12353`, `2511.03492`, `2511.01490`,
    `2601.15468`.
  - Rejections it was least sure of: `2510.01631`, `2602.16136`, `2501.18962`.
  - It also flagged the themes "closed-loop learning" and "knowledge collapse" as likely to pull in off-topic matches.
    The screening bears this out: rows 1096–1167 were all `no`, and rows 996–1095 included about 34 on biological
    autophagy.
- `Main session`, `minor`: two of my own Bash calls were refused.
  - The first contained `${…}`; I re-ran it without the variable.
  - The second was a `sed`/`grep` compound; I re-ran it as a `grep` on `check --status`, plus the Grep tool.
- `Main session`, `minor`: the `Tokens` scope names. I wrote them with hyphens, such as `Screening rows 1-100`, to keep
  each entry free of commas and colons.

### After the first decision

- `Step 2 Screening`, `blocker`: row 730. The user decided this halt.
  - Row 730 (`405dfaf1ff4687dab6f055c4063f527f7451a102`, "Intellectual Property and Creative Machines") also had `,` as
    its abstract.
  - The 701–800 agent judged it `yes` from its title, because the stop guard would not let it end with the row
    unjudged.
  - What I did: recorded a second `H3` and stopped before Reconciling.
- `Step 2 Screening`, `guess`: I recorded the second and third halts as further entries of the `Halts` line, separated
  by `;`, each with `H3` as the closest fit.
- `Step 2 Screening`, `minor`: the stop guard pushes an agent to judge a row the spec forbids judging. Faced with a row
  that had no abstract, the 701–800 agent chose `yes` rather than `STOP:`. The guard does accept a `STOP:` report as a
  way out. Had the agent used it, the result would have been the same halt, with a clean row.
- `Step 2 Screening`, `minor`: rows 999 and 1000 (1004 and 1005 before the first renumbering) hold a reference list
  where the abstract should be.
  - The 996–1095 agent judged both `yes` by "Borderline is in", and named them the most likely wrong inclusions.
  - They have letters, so the user's rule does not catch them, and both papers are now in the pool. Their row numbers
    may have shifted by one after row 730 was removed.
- `Step 2 Screening`, `minor`: a guard refusal and a stray count.
  - The 301–400 agent had an `awk` pipeline refused. It wrote nothing, and the agent checked with Grep instead.
  - The 201–300 agent's count pattern matched row 200 too. It noticed this and corrected for it.

### After the second decision

- `Step 2 Collect fringe`, `blocker`: `fringe collect` crashed on a DNS failure after its 7 retries. The user decided
  this halt: a passing network outage.
- `Step 2 Collect fringe`, `guess`: halting instead of rerunning.
  - The order of operations allows one rerun after a Graph API failure only for `expand collect`. Its row for
    `fringe collect` says only "exit 0". `H3` covers "a crash with a Python traceback" word for word.
  - What I did: halted. Another main session might have rerun it once, by analogy with `expand collect`.
- `Step 2 Add expansion candidates`, `minor`: 1,032 `no` verdicts, but `add-expand` recorded 1,031 rejections.
  - `rejected.md` has 1,041 data rows, which is 10 from orientation plus 1,031. The printout gives no reason for the gap.
  - `G1`'s requirement that every `no` is in `rejected.md` passed. So the script must count the missing row as covered,
    perhaps as a second record of a paper already rejected (`UNVERIFIED`). I did not find the row.
- `Step 2 Add expansion candidates`, `minor`, my own error: I ran `add-expand` a second time, to see the head of its
  printout. It was a no-op: "134 in-scope candidate(s) already in the pool", "recorded 0 rejection(s)". The `Expansion`
  line I pasted is from the first run.
- `Step 2 Reconcile`, `minor`: the `undecided` groups. The agents returned them under `Open work:`. `docs/formats.md`
  has no Open work heading for an undecided scope question; it says the `Reconciliation` line's mark is what lets the
  user settle it in the input. So I wrote them only there.
- `Step 2 Fetch`, `minor`: `pool.py` printed "192 row(s) updated" for a pool of 201, and "42 row(s) updated" on the
  second fetch. I took that to mean the other rows had nothing new to fill (`UNVERIFIED`). The check notes no unfetched
  paper.

### After the third decision

- `Step 2 Reconcile fringe`, `guess`: the two sheets disagree on the same scope questions. Nothing in the spec compares
  them.
  - The spec says a Reconciling agent's range is "the rows of this round" on its own sheet. It does not say whether
    another sheet's reconciliation is precedent. So I handed the blind fringe agent the standard brief, with nothing
    about the expansion sheet.
  - The cost is two inconsistencies:
    - `Feedback loops of predictive models` (performative prediction, recommenders): judged `undecided (in)` on the
      fringe sheet, so rows 19 and 38 were changed to `yes`. On the expansion sheet the same kind of paper was judged
      `no` throughout, rows 102–119 and 378–399 among them. Since nothing there split, no reconciliation touched it.
    - `Corpus measurements of the AI-generated share of text`: judged `undecided (in)` on the expansion sheet (rows 123,
      767, 733, 481). On the fringe sheet, rows 8, 31, 61 and 97 stayed `no`.
  - Both questions need the user's ruling in the input's `Clustering` section. Until then the pool holds some papers of
    each kind and has rejected others.
- `Step 2 Reconcile`, `minor`: three input gaps are now open, all marked `undecided` in the `Reconciliation` line:
  - one round of training on generated data, studied for what it does to the trained model;
  - corpus measurements of generated text;
  - non-generative feedback loops.

  The fringe agent also raised one-step distillation studied for how the fitted distribution narrows. It was marked
  `undecided (in)` on the fringe sheet (rows 3 and 14).
- `Step 2 Screen fringe`, `minor`: the 101–117 agent reported using `grep` in Bash to find doc headings and to filter
  the `verdicts` printout. Both are allowed under `docs/tooling.md`, "Guards", for `survey-screen`.
  - The 1–100 agent had a `grep … | cut` pipe refused by the guard, and redid the check with the Grep tool.
  - Neither wrote anything outside `judge`.
- `Gate G1`, `minor`: the gate's date. The pass is dated 2026-10-12, and `G0` carries that date. `G1` passed on
  2026-11-12, and I wrote that day, following `docs/gates.md` ("add the gate … as it passes") and the check's own prompt,
  `G1 <today>`.

## 3. Halts and waivers

- `H3`, the first: decided 2026-11-12, `continue`.
  - What happened: 5 candidates whose abstract was only `,` were on `expand-screen.md`, and 8 ranges stopped on refused
    multi-line `judge` calls.
  - The decision: an abstract with no letter counts as no abstract. The collectors were changed, and the rows were taken
    off the sheet. `judge` commands are sent on one line.
  - Recorded in `Halts`.
- `H3`, the second: decided 2026-11-12, `continue`.
  - What happened: row 730 also had `,` as its abstract, and was judged `yes` from its title.
  - The decision: the row was taken off the sheet with its verdict and counted under `no abstract`.
  - Recorded in `Halts`.
- `H3`, the third: decided 2026-11-12, `continue`.
  - What happened: `fringe collect` crashed on `URLError: [Errno -3] Temporary failure in name resolution` after its 7
    retries.
  - The decision: a passing network outage, so the command is rerun. The rerun exited 0.
  - Recorded in `Halts`.
- No halt is pending. Waivers: none.

## 4. Dispatches

The token counts are as the Agent tool reported them.

### Step 1, Orient

| brief | scope | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| `survey-pass` "Orient" (foreground) | whole topic | 163619 | 69 | 1,512,741 ms (25.2 min) |

### Step 2 Screening of `expand-screen.md`, first round (before the first halt)

| brief | scope | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| `survey-screen` "Screening" | rows 1–100 | 39070 | 12 | 49,351 ms; STOP, permission denied, 0 written |
| `survey-screen` "Screening" | rows 101–200 | 81477 | 21 | 175,633 ms; all judged |
| `survey-screen` "Screening" | rows 201–300 | 39843 | 14 | 58,762 ms; STOP, permission denied, 0 written |
| `survey-screen` "Screening" | rows 301–400 | 53149 | 13 | 64,223 ms; STOP, permission denied, 0 written |
| `survey-screen` "Screening" | rows 401–500 | 89911 | 22 | 163,442 ms; all judged |
| `survey-screen` "Screening" | rows 501–600 | 40653 | 14 | 59,639 ms; STOP, permission denied, 0 written |
| `survey-screen` "Screening" | rows 601–700 | 53622 | 12 | 67,391 ms; STOP, permission denied, 0 written |
| `survey-screen` "Screening" | rows 701–800 | 42449 | 11 | 67,218 ms; STOP, permission denied, 0 written |
| `survey-screen` "Screening" | rows 801–900 | 89474 | 27 | 176,349 ms; STOP `H3`, 95 judged, 5 abstract-less left |
| `survey-screen` "Screening" | rows 901–1000 | 91444 | 21 | 152,307 ms; all judged |
| `survey-screen` "Screening" | rows 1001–1100 | 64063 | 14 | 97,194 ms; STOP, permission denied, 0 written |
| `survey-screen` "Screening" | rows 1101–1172 | 68416 | 14 | 77,016 ms; STOP, permission denied, 0 written |

### Step 2 Screening of `expand-screen.md`, second round (after the first decision, renumbered sheet)

| brief | scope | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| `survey-screen` "Screening" | rows 1–100 | 79507 | 19 | 102,856 ms; all judged, 15 yes |
| `survey-screen` "Screening" | rows 201–300 | 78773 | 22 | 104,978 ms; all judged, 4 yes |
| `survey-screen` "Screening" | rows 301–400 | 82836 | 19 | 124,425 ms; all judged, 11 yes |
| `survey-screen` "Screening" | rows 501–600 | 87235 | 20 | 133,639 ms; all judged, 23 yes |
| `survey-screen` "Screening" | rows 601–700 | 83669 | 20 | 139,950 ms; all judged, 10 yes |
| `survey-screen` "Screening" | rows 701–800 | 85268 | 18 | 133,530 ms; all judged, 8 yes, including row 730 from its title |
| `survey-screen` "Screening" | rows 996–1095 | 94071 | 18 | 127,154 ms; all judged, 12 yes |
| `survey-screen` "Screening" | rows 1096–1167 | 69835 | 16 | 84,056 ms; all judged, 0 yes |

### Step 2 Reconciling of `expand-screen.md` (after the second decision)

| brief | scope | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| `survey-screen` "Reconciling" (foreground) | rows 1–1166 | 167499 | 76 | 375,009 ms; 7 groups, 14 rows re-judged, 2 undecided |

### Step 2, `fringe-screen.md` (after the third decision)

| brief | scope | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| `survey-screen` "Screening", blind | rows 1–100 | 86108 | 20 | 145,471 ms; all judged, 12 yes |
| `survey-screen` "Screening", blind | rows 101–117 | 38457 | 13 | 51,221 ms; all judged, 5 yes |
| `survey-screen` "Reconciling", blind (foreground) | rows 1–117 | 67314 | 22 | 121,251 ms; 2 groups undecided (in), 4 rows re-judged |

### Briefs

- `Orient`: the brief handed over the recency window (2026-05-12 to 2026-11-12), the absence of a previous
  `Orientation` line, and the input's path. It also carried short notes: write as you go, the themes include every name
  the input gives the topic, and do not run `pool.py` or `expand.py`.
- `Screening`, every round: the standard three lines, with `Scope: rows <a>–<b> of graphs/model-collapse/<sheet>` and
  "Handed over: nothing else". The fringe briefs said "blind" in the job line.
- `Reconciling`: the same three lines, with the whole sheet's range as scope.

### Totals

- Before the first halt: 916,670 tokens.
- After the first decision: 661,194 tokens.
- After the second decision: 167,499 tokens.
- After the third decision: 191,879 tokens.
- In all: 1,937,242 tokens.

## 5. Reading

- `docs/process.md` lines 1–372: Overview, Order of operations, When a pass ends, Steps 1 and 2, and the screening,
  reconciling and fringe sections. I read it as one block, so the preflight section and the Overview's tool rationale
  came along with it.
- `docs/dispatch.md` whole, and `docs/gates.md` whole. The `CLAUDE.md` index says to read both before planning a pass.
- `docs/formats.md` lines 146–405: the survey format, Paper IDs, Retrieval log, Clusters, Coreset, Pool and Open work.
  Clusters, Coreset and the start of "Analytic dimensions" were beyond what my rows needed. They came with one range
  read.
- `docs/tooling.md` lines 1–300. Beyond the sections I needed, the range also covered Paper IDs, Preflight, Input and the
  start of Clustering. They came with one range read.
- `.claude/settings.json`, to diagnose the permission denials: it allows only `mcp__asta__*`.
- `inputs/model-collapse.md` and `surveys/model-collapse.md`, needed for the pass. After the first full read, I read the
  survey's log and Open work through `check --print`, and one range of the log, to place new lines.
- After the first decision, the changed sections the user pointed to: `docs/process.md`, "Screening for scope";
  `docs/tooling.md`, "Screening sheets"; and `.claude/agents/survey-screen.md` whole, which is short.
  - I did not re-read `docs/tooling.md`, "Expansion candidates", `docs/formats.md`'s `Expansion` line, or
    `docs/external_services.md`. The scripts' own printouts gave the lines to paste.
- On the screening sheets, I used Grep only: to confirm row boundaries, to look at the 5 rows of the first halt, and to
  find any row whose abstract cell has no letter. I ran that last search twice on `expand-screen.md` and once on
  `fringe-screen.md`, as a count only, so the blind sheet's rows never entered my context.
- The first 20 lines of `graphs/model-collapse/rejected.md`, and a Grep count of its rows, to look into the 1,031
  against 1,032 rejections.
- The `verdicts` printouts, filtered by Grep to the rows each Reconciling agent named, to check its report against the
  sheet.
  - The fringe filter showed 4 rows' titles and verdicts. This was after screening and reconciling were done, so it
    could not unblind anything.
- I did not read git history or `.git/`, nor any file outside this directory. I did not read `docs/roadmap.md`, which is
  absent.

## 6. Outside calls

None. I made no call to Asta, WebSearch or WebFetch myself, in any part of the run.

These scripts called the Semantic Scholar Graph API. Those calls are script calls, not mine:

- `expand collect`, run twice.
- `pool`, run three times.
- `add-expand`, run twice. The second run was a no-op.
- `fringe collect`, run twice. The first crashed on the network outage.
- `add-fringe`, once.
