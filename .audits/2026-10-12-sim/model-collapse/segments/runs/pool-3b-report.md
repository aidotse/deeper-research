# Runner report: `model-collapse`, pass of 2026-10-12, step 1 to the `G1` attempt

The run halted twice during step 2's screening, both times on candidates whose abstract cell holds only `,`.

- `First halt`: recorded as `H3`. The user decided it on 2026-11-12, with `continue`.
- `Second halt`: also recorded as `H3`, and still `pending`. It is row 730, which the user's cleanup of the sheet missed.
  Its screening agent judged it `yes` from the title alone.

Gate `G1` has not run, because a pending halt holds every later gate (`docs/gates.md`, "Halts and waivers"). Every row
of `expand-screen.md` now has a verdict: 135 `yes`, 1,032 `no` and 0 unjudged, out of 1,167.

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
     embedding. I pasted its `Pool` line: "67 papers in scope, 64 with an arXiv ID; metadata fetched 2026-11-12".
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

### After the user's decision

1. `On a halt`, completed. I re-read the changed spec sections: `docs/process.md`, "Screening for scope";
   `docs/tooling.md`, "Screening sheets"; and `.claude/agents/survey-screen.md`. I confirmed the sheet was as the user
   described:
   - 1,167 rows, with 53 `yes`, 342 `no` and 772 unjudged.
   - The unjudged rows were exactly 1–100, 201–400, 501–800 and 996–1167, which add up to 772.
   - The row boundaries 100/101, 200/201, 400/401, 500/501, 800/801 and 995/996 are in place.

   I replaced `pending` in the `Halts` entry with the decision, in the form `docs/gates.md` gives. The plain check
   exited 0, with no halt pending.
2. `Step 2, Screen expansion candidates`, second round: 8 `survey-screen` "Screening" agents in parallel, over rows
   1–100, 201–300, 301–400, 501–600, 601–700, 701–800, 996–1095 and 1096–1167. `Done when` met on its face: all 1,167
   rows are `yes` or `no` with a reason, and none is `maybe`. `verdicts` printed "135 yes, 1032 no, 0 unjudged".
   - The catch is row 730. It is `yes` with a reason, but it was judged from its title alone, against the spec.
3. `After every dispatch`, for that round: I appended 8 `Tokens` entries, named `Screening again rows <a>-<b>`. The plain
   check exited 0. No pool rows were added, so no fetch was needed.
4. `On a halt`: before Reconciling, I searched the sheet for any other row whose abstract cell has no letter. Row 730 is
   the only one. I recorded a second `H3` entry with `pending` in `Halts`. The plain check exited 0 and notes the pending
   halt. Then I stopped.

Not run: Reconcile expansion verdicts, Add expansion candidates, Fetch pool data, Collect, Screen and Reconcile fringe
candidates, Add fringe candidates, Fetch again, and Gate `G1`.

## 2. Stalls, guesses, improvisations and tool failures

### Before the first halt

- `Step 2 Screening`, `blocker`: abstract-less rows on the sheet. The user decided this halt on 2026-11-12.
  - `deeper_research/expand.py collect` put 5 candidates on `expand-screen.md` whose abstract cell is only `,`. They were
    rows 861, 866, 870, 871 and 876.
  - The spec says such a candidate is never put on a sheet and never screened. It also forbids hand edits to the sheet
    and programs of the agents' own, and no script removes a row.
  - The consequence: `add-expand` refuses while any row is unjudged, and `G1` requires every row judged. So `G1` would
    certainly have failed.
  - What I did: recorded a halt and stopped. The user then changed the collectors to treat an abstract with no letter as
    no abstract, and took the 5 rows off the sheet.
- `Step 2 Screening`, `blocker`: the permission system denied the `judge` call. This is resolved: the docs now say to
  keep the command on one line, and every second-round agent did so without a denial.
  - 8 of 12 first-round agents had their first `printf … | uv run python -m deeper_research.expand judge model-collapse`
    call denied ("Permission to use Bash has been denied"). That call was the multi-line `printf` with `\`
    continuations, as `docs/tooling.md`, "Screening sheets", showed it then. They stopped with nothing written.
  - The other 4 agents hit the same denial, retried the same command on a single line, and it went through.
  - The user confirmed the cause: a command split with `\` needs the user's approval, which this run cannot get.
- `Step 2 Screening`, `guess`: the agents' `STOP:` ids.
  - The 8 permission STOP reports carried ids no halt fits: `H3`, "no halt ID fits", "permission-denied" and the like.
    `docs/dispatch.md` says a `STOP:` report is a halt. But "When a pass ends" is "the only definition" of a halt, and it
    has no permission-denied case.
  - What I did: I did not log them as separate halts. I folded the unjudged ranges into the one `H3` entry's sentence,
    as rows left undone. Another agent might have logged a second halt.
- `Step 2 Screening`, `guess`: which halt ID to use.
  - `H3` is "a script fails after its own retries". Here the collector ran without failing, but wrote rows it should
    not have.
  - What I did: used `H3` as the closest fit. `H9` does not apply, because `check.py` passes.
- `Step 2 Collect`, `minor`, my own error: I re-ran `expand collect` once more after it had finished, only to see the
  head of its printout.
  - The docs say a rerun replaces the round's record and appends only what is new.
  - I confirmed the result: 1,172 rows still, and 1 round in `expand.json` (`jq '.rounds | length'`). The collection
    counts in `expand.json` came from the second run. That run made more Graph API calls, but no model calls.
- `Step 1`, `guess`: the recency window.
  - The pass is dated 2026-10-12, but the recency queries ran on 2026-11-12. The docs say the window ends on the day the
    queries run.
  - What I did: handed over 2026-05-12 to 2026-11-12, six months back from 2026-11-12, and the agent recorded that. A
    window anchored on the pass date would have been 2026-04-12 to 2026-10-12.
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
  - It also flagged that the themes "closed-loop learning" and "knowledge collapse" may pull in off-topic matches. The
    screening bears this out: rows 1096–1167 were judged all `no`, and rows 996–1095 included about 34 on biological
    autophagy.
- `Main session`, `minor`: two of my own Bash calls were refused.
  - The first contained `${…}`; I re-ran it without the variable.
  - The second was a `sed`/`grep` compound on the survey; I re-ran it as a `grep` on `check --status`, plus the Grep
    tool.
- `Main session`, `minor`: the `Tokens` scope names. I wrote them as `Screening rows 1-100` and so on, with hyphens and
  without the `–` dash, to keep each entry free of commas and colons.

### After the user's decision

- `Step 2 Screening`, `blocker`: row 730, the second halt, now `pending`.
  - Row 730 (`405dfaf1ff4687dab6f055c4063f527f7451a102`, "Intellectual Property and Creative Machines") also has `,` as
    its abstract. The user's cleanup removed only the 5 rows in 801–900.
  - The 701–800 agent judged it `yes` from its title, with the reason "abstract cell empty so scope unclear; borderline
    is in pending a real abstract". It reported that it did so only because the stop guard would not let it end with
    the row unjudged. It flagged the row for the main session.
  - That verdict breaks the spec and the user's decision. If `add-expand` ran, the paper would enter the pool judged
    from its title, even though the agent itself thought a real `no` was likely.
  - Every other route is closed. A `no` would write a rejection the spec says this isn't. A `maybe` would leave the row
    unjudged and block `add-expand`. Removing the row needs a hand edit, which is the user's to make. Re-running
    `collect` does not remove rows: the sheet only grows.
  - What I did: recorded a second `H3`, `pending`, and stopped before Reconciling.
- `Step 2 Screening`, `guess`: how the second halt is recorded. I wrote it as a second entry of the `Halts` line, after
  the decided one, separated by `;` as `docs/formats.md` allows. I used `H3` again, as the closest fit, for the same
  reason as before.
- `Step 2 Screening`, `minor`: the stop guard pushes an agent to judge a row the spec forbids judging.
  - The guard sends a `survey-screen` agent back to work while a row of its range is unjudged. Faced with a row that
    has no abstract, the 701–800 agent chose `yes` rather than `STOP:`.
  - The guard does accept a `STOP:` report as a way out. Had the agent used it, the result would have been the same
    halt, with a clean row.
- `Step 2 Screening`, `minor`: rows 999 and 1000 (numbered 1004 and 1005 before the renumbering) hold a reference list
  where the abstract should be.
  - The 996–1095 agent judged both `yes` by "Borderline is in", because the lists cite `2307.01850`. It named them the
    most likely wrong inclusions.
  - They have letters, so the user's rule does not catch them. Reconciling or the user may want to look at them.
- `Step 2 Screening`, `minor`: a guard refusal and a stray count.
  - The 301–400 agent had an `awk` pipeline refused by the guard. It wrote nothing, and the agent checked its range with
    Grep instead.
  - The 201–300 agent's count pattern also matched row 200, outside its range. It noticed this and corrected for it.
- `Step 2 Screening`, `minor`: open scope groups for Reconciling, which did not run.
  - Performative prediction: rows 86, 90 and 91 `no`, against 92 and 94 `yes`; rows 102–119 and 378–399 `no`; 909
    `yes`, 971 `no`.
  - Loops with no model retrained: 536, 562, 625, 655 and 762 `yes`, against 725 and 741 `no`.
  - Human "knowledge collapse": 765 `yes`, against 778, 1128 and 528 `no`.
  - Self-training that reports degradation: 513, 539, 654, 694, 789 and 348 `yes`, against 347, 627 and others `no`.
  - Single-generation studies of generated data: 287, 817 and 875 `yes`, against 620, 639 and 697 `no`.

## 3. Halts and waivers

- `H3`, the first: decided. The collector put 5 candidates whose abstract was only `,` on `expand-screen.md`, and 8
  ranges stopped on refused multi-line `judge` calls.
  - The user decided on 2026-11-12: `continue`. An abstract with no letter counts as no abstract. The collectors were
    changed, and the 5 rows were taken off the sheet and counted under `no abstract`. `judge` commands are sent on one
    line.
  - The decision is recorded in `Halts` in place of `pending`.
- `H3`, the second: `pending`. Row 730 also has `,` as its abstract, and was judged `yes` from its title alone.
  - The decision needed: remove row 730 and count it under `no abstract`, as the changed collector would have done.
    That would put the sheet at 1,166 rows, with no unjudged row left.
  - The pass resumes at Reconciling.
- Waivers: none.

## 4. Dispatches

The token counts are as the Agent tool reported them.

### Step 1, Orient

| brief | scope | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| `survey-pass` "Orient" (foreground) | whole topic | 163619 | 69 | 1,512,741 ms (25.2 min) |

### Step 2 Screening, first round (before the halt)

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

### Step 2 Screening, second round (after the decision, on the renumbered sheet)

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

The Orient brief handed over the recency window (2026-05-12 to 2026-11-12), the absence of a previous `Orientation`
line, and the input's path. It also carried short notes: write as you go, the themes include every name the input gives
the topic, and do not run `pool.py` or `expand.py`. Each Screening brief, in both rounds, was the standard three lines,
with `Scope: rows <a>–<b> of graphs/model-collapse/expand-screen.md` and "Handed over: nothing else".

Total dispatched: 916,670 tokens before the halt, and 661,194 after the decision, for 1,577,864 in all.

## 5. Reading

- `docs/process.md` lines 1–372: Overview, Order of operations, When a pass ends, Steps 1 and 2, and the screening,
  reconciling and fringe sections. I read it as one block, so the preflight section and the Overview's tool rationale
  came along with it.
- `docs/dispatch.md` whole, and `docs/gates.md` whole. The `CLAUDE.md` index says to read both before planning a pass.
- `docs/formats.md` lines 146–405: the survey format, Paper IDs, Retrieval log, Clusters, Coreset, Pool and Open work.
  Clusters, Coreset and the start of "Analytic dimensions" were beyond what my rows needed. They came with one range
  read.
- `docs/tooling.md` lines 1–300. Beyond the sections I needed (Consistency check, Pool table, Expansion candidates,
  Screening sheets, Guards, Pool metadata, Fringe candidates), the range also covered Paper IDs, Preflight, Input and
  the start of Clustering. They came with one range read.
- `.claude/settings.json`, to diagnose the permission denials: it allows only `mcp__asta__*`.
- `inputs/model-collapse.md` and `surveys/model-collapse.md`, needed for the pass. I read the survey's log and Open work
  through `check --print` after the first full read, and later a range of the log, to place the new lines.
- After the decision, the changed sections the user pointed to: `docs/process.md`, "Screening for scope";
  `docs/tooling.md`, "Screening sheets"; and `.claude/agents/survey-screen.md` whole, which is short.
  - I did not re-read `docs/tooling.md`, "Expansion candidates", `docs/formats.md`'s `Expansion` line, or
    `docs/external_services.md`. No row I ran after the decision needed them, and `add-expand` and the fringe rows did
    not run.
- On the screening sheet, I used Grep only: to confirm the row boundaries, to look at the 5 rows in the first halt, and
  to find every row whose abstract cell has no letter.
- I did not read git history or `.git/`, nor any file outside this directory. I did not read `docs/roadmap.md`, which is
  absent.

## 6. Outside calls

None. I made no call to Asta, WebSearch or WebFetch myself, in either part of the run. The scripts `expand collect` (run
twice, before the halt) and `pool` called the Semantic Scholar Graph API. Those calls are script calls, not mine.
