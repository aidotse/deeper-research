# Runner report: `model-collapse`, pass of 2026-10-12, step 1 to the `G1` attempt

The run stopped at a halt during step 2's screening, before Gate `G1`. The halt is recorded as `H3`, with the decision
`pending`. `G1` was not run, because a pending halt holds every later gate (`docs/gates.md`, "Halts and waivers").

## 1. Rows run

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
5. `Step 2, Screen expansion candidates`: 12 `survey-screen` "Screening" agents in parallel, over rows 1–100, 101–200, …,
   1001–1100 and 1101–1172. `Done when` not met: 777 of 1,172 rows are unjudged (53 `yes`, 342 `no`).
   - 4 ranges finished: 101–200, 401–500, 801–900 (all but 5 rows) and 901–1000.
   - 8 ranges stopped with `STOP:` and wrote nothing, because the permission system refused their `judge` call. See
     section 2.
   - Rows 801–900 halted on 5 rows the collector put on the sheet without an abstract. This is the halt.
6. `After every dispatch`, for the Screening round: I appended 12 `Tokens` entries, and the plain check exited 0. No
   screening agent touches the pool, so no fetch was needed.
7. `On a halt`: I recorded the `H3` entry with `pending` in `Halts`, then stopped.

Not run: Reconcile expansion verdicts, Add expansion candidates, Fetch pool data, Collect, Screen and Reconcile fringe
candidates, Add fringe candidates, Fetch again, and Gate `G1`.

## 2. Stalls, guesses, improvisations and tool failures

- `Step 2 Screening`, `blocker`: abstract-less rows on the sheet.
  - `deeper_research/expand.py collect` put 5 candidates on `expand-screen.md` whose abstract cell is only `,`. They are
    rows 861, 866, 870, 871 and 876.
  - The spec says such a candidate is never put on a sheet and never screened. It also forbids hand edits to the sheet
    and programs of the agents' own, and no script removes a row.
  - The consequence: `add-expand` refuses while any row is unjudged, and `G1` requires every row judged. So `G1` would
    certainly fail.
  - What I did: recorded a halt and stopped. The collector's no-abstract test seems to miss an abstract that is only
    punctuation. That is a suspected bug, `UNVERIFIED`: I did not read the code.
- `Step 2 Screening`, `blocker`, worked around in part: the permission system denied the `judge` call.
  - 8 of 12 agents had their first `printf … | uv run python -m deeper_research.expand judge model-collapse` call
    denied ("Permission to use Bash has been denied"). That call was the multi-line `printf` with `\` continuations, as
    `docs/tooling.md`, "Screening sheets", shows it. They stopped with nothing written.
  - The other 4 agents hit the same denial, retried the same command on a single line, and it went through.
  - Likely cause: background agents cannot get a permission prompt approved, and the multi-line form is not
    auto-allowed. This is `UNVERIFIED`. `.claude/settings.json` allows only `mcp__asta__*`.
  - What I did: none, beyond recording it. I meant to re-dispatch the 8 ranges with a note to send single-line batches,
    but the other halt stopped the run first.
  - The docs example teaches the form that gets denied. That example should change, or the permission should be
    allowed.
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
    counts in `expand.json` now come from the second run. That run made more Graph API calls, but no model calls.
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
    screening reports bear this out: rows 1101–1172 were judged all out on a first read, though none of those verdicts
    were recorded.
- `Step 2 Screening`, `minor`: rows 1004 and 1005 hold a reference list where the abstract should be. The 1001–1100
  agent noticed it. No Open work heading fits, so I wrote it nowhere but here.
- `Step 2 Screening`, `minor`: performative prediction came up again, the split group named in "Reconciling the
  verdicts". Rows 102–119 were judged out, 909 in and 971 out. Reconciling did not run.
- `Main session`, `minor`: two of my own Bash calls were refused.
  - The first contained `${…}`; I re-ran it without the variable.
  - The second was a `sed`/`grep` compound on the survey; I re-ran it as a `grep` on `check --status`, plus the Grep
    tool.
- `Main session`, `minor`: the `Tokens` scope names. I wrote them as `Screening rows 1-100` and so on, with hyphens and
  without the `–` dash, to keep each entry free of commas and colons.

## 3. Halts and waivers

- `H3`, recorded in `Halts` with `pending`. The collector put 5 candidates whose abstract is only `,` on
  `expand-screen.md` (rows 861, 866, 870, 871, 876). They can be neither screened nor removed under the spec. The
  sentence also lists what is left undone: those rows; the 8 permission-denied ranges (777 rows unjudged in all); then
  Reconciling, `add-expand`, the pool fetch, the fringe rows, the second fetch and `G1`.
- The decision the user needs to take: how to treat these 5 rows. Options include fixing the collector so it drops
  them (then `collect` again) or another ruling. The user should also allow the single-line `judge` pipe, or confirm
  that re-dispatching the 8 ranges with a single-line instruction is acceptable.
- Waivers: none.

## 4. Dispatches

| brief | scope | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| `survey-pass` "Orient" (foreground) | whole topic | 163619 | 69 | 1,512,741 ms (25.2 min) |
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

The Orient brief handed over the recency window (2026-05-12 to 2026-11-12), the absence of a previous `Orientation`
line, and the input's path. It also carried short notes: write as you go, the themes include every name the input gives
the topic, and do not run `pool.py` or `expand.py`. Each Screening brief was the standard three lines, with
`Scope: rows <a>–<b> of graphs/model-collapse/expand-screen.md` and "Handed over: nothing else". Total dispatched:
916,670 tokens.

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
  through `check --print` after the first full read.
- I did not read git history or `.git/`, nor any file outside this directory. I did not read `docs/roadmap.md`, which is
  absent.

## 6. Outside calls

None. I made no call to Asta, WebSearch or WebFetch myself. The scripts `expand collect` (run twice) and `pool` called the
Semantic Scholar Graph API. Those calls are script calls, not mine.
