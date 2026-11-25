# Runner report: `model-collapse`, pass of 2026-11-12, runs of 2026-11-24

This report covers the whole run, across three sessions.

1. The first session ran step 1 and stopped at an `H3` halt in "Collect expansion candidates".
2. The user decided to rerun the collection. That run screened the sheet, but every screening agent stopped on the
    account's usage limit.
3. The third session redispatched the unfinished screening blocks. It reconciled the verdicts, added the expansion
    candidates and fetched the pool.

The run then halted at `H3` a second time, in "Collect fringe candidates". Gate `G1` was not run.

## Rows run

1. `Orient` (step 1), as `survey-pass` "Orient". `done when`: met.
    - Both seeds are in the pool: `2305.17493` and `2404.01413`.
    - The agent added 33 frontier candidates. `G1`'s frontier requirement no longer appears among its open items in
        `--status`.
    - `Errored queries: none`. The agent reports that it stopped by its rule.
2. `After every dispatch`, for Orient. `pool.py` exited 0 with `Pool` 71 papers, 63 with an arXiv ID. I appended `Orient`
    to `Tokens`, and the check printed `OK`. `done when`: met.
3. `Collect expansion candidates`. `done when`: met, on the third run.
    - Session 1: two runs, both failing with HTTP 429 after the script's retries. That is `H3`, recorded `pending`.
    - Session 2: I wrote the user's decision into `Halts` and ran it again. It resumed from 80 sources and exited 0.
        1458 candidates went onto `expand-screen.md`, and it warned of no unknown seed or frontier candidate. "not found"
        was 0, so no Open work item was needed.
4. `On a halt`, for the first `H3`. Recorded `pending` in session 1. The user's decision replaced `pending` in session 2.
5. `Screen expansion candidates`, as `survey-screen` "Screening". `done when`: met.
    - Session 2: 15 agents in parallel, in blocks of 100 rows. All 15 stopped on the account's 5-hour usage limit.
    - Session 3: `expand.py verdicts` showed 225 rows unjudged, in 8 unfinished blocks. As the brief says, I dispatched a
        new agent for each block, its `Scope:` narrowed to the rows still unjudged. The rows already judged stood.
    - All 8 returned. The sheet then showed 198 `yes`, 1260 `no` and 0 unjudged, and the check printed `OK`.
6. `Reconcile expansion verdicts`, as `survey-screen` "Reconciling", over rows 1–1458. `done when`: met.
    - It found 6 groups judged both ways and changed 12 rows: 3 to `yes`, 9 to `no`. One group was decided
        `undecided (in)`.
    - I compared the 12 changed rows on the sheet with its report: they match. The sheet then showed 192 `yes`, 1266
        `no` and 0 unjudged.
    - I wrote the `Reconciliation` line, appended to `Tokens`, and the check printed `OK`.
7. `Add expansion candidates`: `assign.py add-expand`. `done when`: met.
    - The first run failed with HTTP 429 after 6 attempts. The one allowed rerun exited 0.
    - It added 192 papers to the pool and recorded 1266 rejections. It listed no in-scope candidate lacking an ID or an
        embedding, so there is no Open work item.
    - It reported no `no` for a pool paper, so there was no re-judging and no `H12`. I pasted the `Expansion` line as
        printed.
8. `Fetch pool data`: `pool.py`, exit 0. `Pool`: 263 papers in scope, 217 with an arXiv ID, fetched 2026-11-24, with 0
    unresolved and 0 without an embedding. I replaced the `Pool` line. The check printed `OK`, with no unfetched-paper
    note. `done when`: met.
9. `Collect fringe candidates`: `fringe.py collect`. `done when`: not met.
    - First run: it failed on the network while fetching the `hidden` route's 1004 references. `fringe.json` was not
        written.
    - Rerun: exit 1, with "api.semanticscholar.org still failed (HTTP 429) after 5 attempts over 3 min". That is `H3`.
10. `On a halt`, for the second `H3`. I recorded it `pending` in `Halts`. The check printed `OK` with "halt pending (H3)".
    `--status` shows `G1` with 3 open requirements, all fringe: `g1.fringe-collected`, `g1.fringe-screened` and
    `g1.fringe-line`.

Not run: Screen, Reconcile and Add fringe candidates; Fetch again; Gate `G1`.

## Stalls, guesses, improvisations and tool failures

- `Collect expansion candidates`, session 1 — `blocker`. Two runs ended with HTTP 429 from the Graph API, so I halted
    with `H3`. The user's decision unblocked it, and the third run exited 0.
- `Collect fringe candidates`, session 3 — `blocker`. Two runs ended with HTTP 429, so I halted with `H3`, `pending`.
    - Unlike `expand.py`, I have not confirmed that `fringe.py collect` saves partial progress. I did not read "Fringe
        candidates" in `docs/tooling.md`.
    - Its error says a rerun is safe. `UNVERIFIED` whether it resumes or starts over.
- `Collect fringe candidates` — `minor`, my own slip. I ran the first attempt through `grep -v "HTTP 429"` to cut the
    retry noise. The script's failure message also contains "HTTP 429", so the filter hid it.
    - I spotted the failure because `fringe.json` was missing. I am treating that as the first failure.
    - The same piping in session 1, through `tail`, hid the exit code of the first expansion run.
- `Collect expansion candidates`, session 1 — `minor`. Recovering the hidden exit code was awkward. The guard refused a
    redirect into `graphs/`, and the permission check refused `$PIPESTATUS` and `set -o pipefail`. In the end I ran the
    command bare.
- `Add expansion candidates` — `minor`. The first run failed with HTTP 429, and the rerun succeeded, so this is not
    `H3`.
- `Screen expansion candidates`, session 2 — `blocker`, since resolved. All 15 agents stopped on the account's usage
    limit.
    - The harness suggested resuming each one with SendMessage. I followed the brief instead and dispatched new agents
        for the rows still unjudged.
    - No token counts came back, so `Tokens` lists all 15 as `stopped: unreported`. This is why the line understates the
        pass's spend.
- `Screen expansion candidates` — `guess`. I scoped each replacement agent by row range alone, with nothing else handed
    over, as the brief gives it.
    - I added one sentence to each prompt, saying it replaced a stopped agent and that the rows already judged stand.
        The brief's dispatch form has no place for that sentence.
- `Screen expansion candidates` — `minor`. The theme `"model autophagy"` matched cell-biology papers about autophagy in
    disease models, because the search is for an exact, stemmed phrase.
    - One block (1276–1300) was all such papers, and the Orient agent saw the same kind of result.
    - The screeners rejected them correctly, so the cost was screening time only. Choosing the themes is the Orient
        agent's call, not mine, and I did not change it.
- `Reconcile expansion verdicts` — `guess`. The agent returned an `Open work:` item: an input gap for the user.
    - The question is whether loops that feed generated content back into generation are in scope when no model is
        retrained. It names rows 677, 742, 768, 862, 935, 971 and 1145.
    - No heading in `docs/formats.md`, "5. Open work", fits an input gap. The process says the `undecided` mark on the
        `Reconciliation` line is how the user is told.
    - So I did not write the item to Open work. It is reported here, and the user should settle it in
        `inputs/model-collapse.md`.
- `Reconcile expansion verdicts` — `guess`, the agent's. Rows 141 ("AI and the problem of knowledge collapse") and 1105
    went out, as human knowledge collapse with no model trained on generated data. The agent flagged 141 as the decision
    most worth a second look.
    - Rows 653, 1050, 1079 and 1201 went out too. Each measures how diverse LLM text is, without training on it.
- `Reconcile expansion verdicts` — `minor`. I handed over only the scope and a note that the fringe sheet does not exist
    yet. I did not pass on the screeners' lists of rows they were unsure about. The brief does not ask for them, and the
    agent finds the splits itself.
- `Orient` — `guess`. The agent rejected about 25 diffusion-application papers, some one-round detectors and the
    cell-biology "autophagy" hits from their titles alone, without fetching their abstracts.
    - Why this matters: "Screening for scope" judges from title and abstract. It forbids title-only judging for
        candidates that have no abstract, but does not say whether an agent may skip reading an abstract that exists.
    - I spot-checked the biology rows in `rejected.md`: they are plainly out. I did not check the others.
- `Orient` — `guess`, the agent's. `2608.22118` ("RAG Collapse") was let in under "Borderline is in". It belongs to the
    same undecided question as the Reconcile group above.
- `Orient` — `guess`, the agent's. `2608.21366` is a frontier candidate by its arXiv ID, from August 2026, while Semantic
    Scholar's venue date is 2026-03-20. That follows the dating rule in the spec. `UNVERIFIED`: I did not check the arXiv
    record.
- `Orient` — `minor`. The `Orientation` line adds a "resolution lookups" group, two Asta queries without a date filter.
    The line's format has no place for them.
- `On a halt` — `minor`. Each `Halts` entry is one long sentence, because it also lists the rows the halt left undone, as
    the format asks.
- Date — `minor`. The log entry is dated 2026-11-12, but the runs are on 2026-11-24. I kept the entry's date. The recency
    window ends 2026-11-24, the day the queries ran.
- Asta — `minor`. The Asta MCP server failed to connect in session 3, with a 429. None of my rows there needed it, but
    any later dispatch that does would be affected.

## Halts and waivers

- `H3`, first: `expand.py collect` failed twice on HTTP 429. Decided by the user on 2026-11-24: rerun to resume, and
    continue the pass. That decision is recorded in `Halts`, and the rerun succeeded.
- `H3`, second: `fringe.py collect` failed twice on HTTP 429, before writing `fringe.json`. `pending`.
    - The options for the user: rerun `uv run python -m deeper_research.fringe collect model-collapse` once the Graph API
        is quiet; or end the pass as `halted (H3)`.
- Waivers: none.

## Dispatches

The token counts are the Agent tool's `subagent_tokens`.

- `survey-pass` "Orient", step 1 (session 1).
    - Brief: topic, job, step and pass date; scope: orientation for the whole topic, a first pass. Handed over: the
        recency window, 2026-05-24 to 2026-11-24, and that there is no previous `Orientation` line. It was told to write
        as it goes, and to write `Orientation`, `Recency window`, `Errored queries` and its Open work item itself.
    - 197283 tokens, 126 tool uses, 4652324 ms.
- `survey-screen` "Screening", 15 agents in parallel (session 2).
    - Brief: topic, job, step and pass date; `Scope: rows <a>–<b> of graphs/model-collapse/expand-screen.md`, in blocks
        1–100, 101–200 and so on up to 1301–1400, then 1401–1458. Handed over: nothing else.
    - All 15 stopped on the usage limit. Tokens, tool uses and durations were not reported.
- `survey-screen` "Screening", 8 replacement agents in parallel (session 3).
    - Brief: as above, plus one sentence saying it replaces a stopped agent and the rows already judged stand. Handed
        over: nothing else.
    - Rows 676–700: 42186 tokens, 15 tool uses, 65507 ms.
    - Rows 776–800: 44160 tokens, 15 tool uses, 57458 ms.
    - Rows 876–900: 42771 tokens, 13 tool uses, 52909 ms.
    - Rows 976–1000: 39720 tokens, 15 tool uses, 56754 ms.
    - Rows 1076–1100: 45087 tokens, 18 tool uses, 69686 ms.
    - Rows 1151–1200: 57271 tokens, 19 tool uses, 88442 ms.
    - Rows 1276–1300: 42465 tokens, 17 tool uses, 61627 ms.
    - Rows 1376–1400: 39802 tokens, 16 tool uses, 47594 ms.
- `survey-screen` "Reconciling", once (session 3).
    - Brief: topic, job, step and pass date, the expansion sheet, first round; `Scope: rows 1–1458`. Handed over:
        nothing else, plus a note that the fringe sheet does not exist yet, and to return `Reconciliation` under `Log:`.
    - 188580 tokens, 76 tool uses, 355746 ms.

## Reading

- I read nothing beyond the sections my rows needed: `docs/process.md` up to "Step 3: cluster", `docs/dispatch.md` and
    `docs/gates.md`.
- In `docs/formats.md`, I read "1. Retrieval log" and "5. Open work". I read "5. Open work" to decide where the
    Reconcile agent's input-gap item belonged.
- In `docs/tooling.md`, I read "Expansion candidates" and "Screening sheets". I read the first after the first collect
    failure, to learn how it resumes. I read the second to find unjudged rows from the `verdicts` printout.
- I also read the help text `expand.py` prints, while looking for the `verdicts` usage.
- I read `docs/dispatch.md` and `docs/gates.md` whole. Both are listed for the main session before planning a pass.
- I did not read git history or `.git/`, nor any file outside this directory.
- The guard refused three of my commands in session 1: a `cat`, a `head` on pipeline files, and a redirect into
    `graphs/`. Each refusal is logged by `deeper_research/guard.py`.

## Outside calls

- Asta: 0.
- WebSearch: 0.
- WebFetch: 0.
- The scripts called the Semantic Scholar Graph API themselves. In order:
    - session 1: `pool.py` once, `expand.py collect` twice;
    - session 2: `expand.py collect` once;
    - session 3: `assign.py add-expand` twice, `pool.py` once, `fringe.py collect` twice.
