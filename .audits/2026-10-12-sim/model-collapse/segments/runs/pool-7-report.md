# Runner report: `model-collapse`, pass of 2026-11-12, runs of 2026-11-24 and 2026-11-25

This report covers the whole run, across four sessions. Gate `G1` passed on 2026-11-25, and the run stopped there.

1. The first session ran step 1, then halted at `H3` in "Collect expansion candidates".
2. The user decided to rerun the collection. The second session reran it and dispatched the screening, but every
    screening agent stopped on the account's usage limit.
3. The third session finished the screening and the expansion rows, then halted at a second `H3`, in "Collect fringe
    candidates".
4. The user decided to rerun that collection. The fourth session ran the fringe rows and Gate `G1`.

## Rows run

1. `Orient` (step 1), as `survey-pass` "Orient". `done when`: met.
    - Both seeds are in the pool, `2305.17493` and `2404.01413`, along with 33 frontier candidates.
    - `Errored queries: none`. The agent reports that it stopped by its rule.
2. `After every dispatch`, for Orient. `pool.py` exited 0 with `Pool` 71 papers. I appended `Orient` to `Tokens`, and the
    check printed `OK`. `done when`: met.
3. `Collect expansion candidates`. `done when`: met, on the third run.
    - Session 1: two runs failed with HTTP 429. That is `H3`, recorded `pending`.
    - Session 2: I recorded the user's decision and reran it. It resumed from 80 sources and exited 0, putting 1458
        candidates on `expand-screen.md`. Semantic Scholar knew every seed and frontier candidate ("not found" 0).
4. `On a halt`, for the first `H3`. Recorded `pending` in session 1. The user's decision of 2026-11-24 replaced `pending`
    in session 2.
5. `Screen expansion candidates`, as `survey-screen` "Screening". `done when`: met.
    - Session 2: 15 agents in parallel. All 15 stopped on the usage limit.
    - Session 3: `verdicts` showed 225 rows unjudged, in 8 unfinished blocks. I dispatched a new agent for each block,
        scoped to its unjudged rows. The sheet then showed 0 unjudged, and the check printed `OK`.
6. `Reconcile expansion verdicts`, one agent over rows 1–1458. `done when`: met.
    - It found 6 split groups and changed 12 rows. One group was decided `undecided (in)`.
    - I compared the changed rows on the sheet with its report: they match. The sheet showed 192 `yes`, 1266 `no` and 0
        unjudged.
    - I wrote `Reconciliation` and appended to `Tokens`. The check printed `OK`.
7. `Add expansion candidates`: `add-expand`. `done when`: met.
    - The first run failed with HTTP 429, and the one allowed rerun exited 0.
    - It added 192 papers and recorded 1266 rejections. It flagged no `no` for a pool paper and listed no candidate
        lacking an ID or an embedding.
    - I pasted the `Expansion` line as printed.
8. `Fetch pool data`: `pool.py`, exit 0. `Pool`: 263 papers, 217 with an arXiv ID. The check printed `OK`, with no
    unfetched paper. `done when`: met.
9. `Collect fringe candidates`. `done when`: met, on the third run.
    - Session 3: two runs failed with HTTP 429. That is the second `H3`, recorded `pending`.
    - Session 4: I recorded the user's decision of 2026-11-25 in its place. The rerun exited 0: hidden 56, new 59, 115
        unique on `fringe-screen.md`.
10. `On a halt`, for the second `H3`. Recorded `pending` in session 3, decided in session 4.
11. `Screen fringe candidates`, two blind `survey-screen` agents, rows 1–58 and 59–115. `done when`: met. `verdicts`
    showed 18 `yes`, 97 `no` and 0 unjudged, and the check printed `OK`.
12. `Reconcile fringe verdicts`, one blind agent over rows 1–115, comparing against the expansion sheet. `done when`: met.
    - It decided 2 groups and changed row 91 to `no`. I confirmed that on the sheet, which showed 17 `yes`, 98 `no` and 0
        unjudged.
    - I appended its entry to `Reconciliation` and appended to `Tokens`. The check printed `OK`.
13. `Add fringe candidates`: `add-fringe`, exit 0. It added 17, of which 7 have no arXiv ID; "no ID, not added" was 0. I
    pasted the `Fringe` line. `done when`: met.
14. `Fetch again`: `pool.py`, exit 0, with 0 unresolved and 0 without an embedding. `Pool`: 280 papers, 227 with an arXiv
    ID, fetched 2026-11-24 to 2026-11-25. I replaced the `Pool` line. `done when`: met.
15. `Gate G1`: `check --gate G1` printed "G1 passed" and `OK`. I added `G1 2026-11-25` to `Gates`, and the plain check
    then printed `OK`. `done when`: met.

## Stalls, guesses, improvisations and tool failures

- `Collect expansion candidates`, session 1 — `blocker`. HTTP 429 on two runs, so `H3`. The user's decision unblocked it.
- `Collect fringe candidates`, session 3 — `blocker`. HTTP 429 on two runs, so `H3`. The user's decision unblocked it.
    - The rerun refetched from the start; it printed no resume line. `UNVERIFIED` whether `fringe.py` keeps partial
        progress.
- `Screen expansion candidates`, session 2 — `blocker`, since resolved. All 15 agents stopped on the usage limit.
    - The harness suggested resuming them with SendMessage. I followed the brief instead and dispatched new agents for
        the unjudged rows.
    - `Tokens` lists the 15 as `stopped: unreported`, so the line understates the pass's spend.
- `Add expansion candidates` — `minor`. The first run failed with HTTP 429, and the rerun succeeded, so this is not `H3`.
- My own slips — `minor`.
    - In session 1, I piped `expand.py collect` through `tail`, which lost its exit code. The guard refused a redirect into
        `graphs/`, and the permission check refused `$PIPESTATUS` and `set -o pipefail`.
    - In session 3, I filtered `fringe.py collect` with `grep -v "HTTP 429"`, which also hid its failure message. I caught
        the failure because `fringe.json` was missing.
    - From then on I ran the network scripts bare.
- `Screen expansion candidates` — `guess`. Each replacement agent got its row range, plus one sentence saying it replaced
    a stopped agent. The brief's dispatch form has no place for that sentence.
- `Screen fringe candidates` — `guess`. I split the 115 rows into two near-equal blocks, 1–58 and 59–115, rather than
    1–100 and 101–115. The brief sets only a maximum block size.
- `Reconcile fringe verdicts` — `guess`. Besides the scope, I told the agent that the expansion sheet's verdicts, already
    reconciled this pass, are the earlier rows to compare against. The spec says this ("Reconciling the verdicts"), but
    the brief's handover does not.
- `Reconcile expansion verdicts` — `guess`. The agent returned an `Open work:` item: an input gap for the user.
    - The question is whether loops of generated content fed back into generation, with no model retrained, are in
        scope. It names rows 677, 742, 768, 862, 935, 971 and 1145.
    - No Open work heading in `docs/formats.md` fits an input gap, and the `undecided (in)` mark on `Reconciliation` is
        how the user is told. So I did not write it to Open work; it is reported here.
    - `2608.22118` ("RAG Collapse"), from Orient, is the same case.
- `Reconcile fringe verdicts` — `guess`. The agent returned an `Open work:` item too: expansion row 670 (DataSpinner) is
    `out`, but belongs to a group this round decided `in`.
    - That group is "one-round curation of synthetic training data, degradation cited as motivation". Its siblings 166,
        787 and 1131 are `in`.
    - The spec says earlier rows serve as precedent and are not changed. Row 670 is already in `rejected.md`, and
        re-judging it is not a step of this pass. So I left it, and did not write an Open work item, since no heading
        fits.
    - The user may want to settle the group in the input, and decide whether to recover row 670.
- `Reconcile expansion verdicts` — `guess`, the agent's. Rows 141 ("AI and the problem of knowledge collapse") and 1105
    went out, as human knowledge collapse with no model trained on generated data. The agent flagged 141 as the decision
    most worth a second look.
- `Screen expansion candidates` — `minor`. The theme `"model autophagy"` matched cell-biology papers about autophagy in
    disease models. The screeners rejected them correctly, so the cost was screening time only.
- `Orient` — `guess`. The agent rejected about 25 diffusion-application papers, some detectors and the cell-biology hits
    from their titles alone, without fetching their abstracts.
    - Why this matters: "Screening for scope" judges from title and abstract, and does not say whether an agent may skip
        reading an abstract that exists.
    - I spot-checked the biology rows in `rejected.md`: they are plainly out.
- `Orient` — `guess`, the agent's. `2608.21366` is a frontier candidate by its arXiv ID, from August 2026, while Semantic
    Scholar's venue date is 2026-03-20. `UNVERIFIED`: I did not check the arXiv record.
- `Orient` — `minor`. The `Orientation` line adds a "resolution lookups" group, which the line's format has no place for.
- `On a halt` — `minor`. Each `Halts` entry is one long sentence, because it also lists the rows the halt left undone.
- Dates — `minor`.
    - The log entry is dated 2026-11-12, and I kept that date.
    - The work ran on 2026-11-24 and 2026-11-25, so `Pool` spans both days, `Fringe` is dated 2026-11-25, and `G1` is
        2026-11-25.
    - The recency window ends 2026-11-24, the day its queries ran.
- Asta — `minor`. The Asta MCP server failed to connect in session 3, with a 429, and was back in session 4. None of my
    rows needed it.

## Halts and waivers

- `H3`, first: `expand.py collect` failed twice on HTTP 429. The user decided, on 2026-11-24, to rerun it to resume and
    continue the pass. That is recorded in `Halts`, and the rerun succeeded.
- `H3`, second: `fringe.py collect` failed twice on HTTP 429. The user decided, on 2026-11-25, to rerun it. That is
    recorded in `Halts`, and the rerun succeeded.
- None is pending. Waivers: none.

## Dispatches

The token counts are the Agent tool's `subagent_tokens`.

- `survey-pass` "Orient" (session 1).
    - Brief: topic, job, step and pass date; scope: the whole topic, a first pass. Handed over: the recency window,
        2026-05-24 to 2026-11-24, and that there is no previous `Orientation` line.
    - 197283 tokens, 126 tool uses, 4652324 ms.
- `survey-screen` "Screening", expansion, 15 agents in parallel (session 2).
    - Brief: `Scope: rows <a>–<b> of graphs/model-collapse/expand-screen.md`, in blocks of 100, the last 1401–1458.
        Handed over: nothing else.
    - All stopped on the usage limit. Tokens, tool uses and durations were not reported.
- `survey-screen` "Screening", expansion, 8 replacement agents (session 3).
    - Brief: as above, scoped to the unjudged rows, plus one sentence that the rows already judged stand.
    - Rows 676–700: 42186 tokens, 15 tool uses, 65507 ms.
    - Rows 776–800: 44160 tokens, 15 tool uses, 57458 ms.
    - Rows 876–900: 42771 tokens, 13 tool uses, 52909 ms.
    - Rows 976–1000: 39720 tokens, 15 tool uses, 56754 ms.
    - Rows 1076–1100: 45087 tokens, 18 tool uses, 69686 ms.
    - Rows 1151–1200: 57271 tokens, 19 tool uses, 88442 ms.
    - Rows 1276–1300: 42465 tokens, 17 tool uses, 61627 ms.
    - Rows 1376–1400: 39802 tokens, 16 tool uses, 47594 ms.
- `survey-screen` "Reconciling", expansion, rows 1–1458 (session 3).
    - Brief: scope only, a note that the fringe sheet does not exist yet, and to return `Reconciliation` under `Log:`.
    - 188580 tokens, 76 tool uses, 355746 ms.
- `survey-screen` "Screening", fringe, blind, 2 agents in parallel (session 4).
    - Brief: `Scope: rows <a>–<b> of graphs/model-collapse/fringe-screen.md`. Handed over: nothing else.
    - Rows 1–58: 61187 tokens, 22 tool uses, 97160 ms.
    - Rows 59–115: 58681 tokens, 20 tool uses, 100911 ms.
- `survey-screen` "Reconciling", fringe, blind, rows 1–115 (session 4).
    - Brief: scope; the expansion sheet's verdicts as the earlier rows; return `Reconciliation` under `Log:`.
    - 89553 tokens, 40 tool uses, 135150 ms.

## Reading

- I read nothing beyond the sections my rows needed: `docs/process.md` up to "Step 3: cluster", `docs/dispatch.md` and
    `docs/gates.md`.
- In `docs/formats.md`, I read "1. Retrieval log" and "5. Open work". I read "5. Open work" to decide where the Reconcile
    agents' Open work items belonged.
- In `docs/tooling.md`, I read "Expansion candidates", to learn how `collect` resumes, and "Screening sheets", to find
    unjudged rows. I also read the help text `expand.py` prints.
- I read `docs/dispatch.md` and `docs/gates.md` whole. Both are listed for the main session before planning a pass.
- I did not read "Fringe candidates" in `docs/tooling.md`, so whether `fringe.py` resumes stays `UNVERIFIED`.
- I did not read git history or `.git/`, nor any file outside this directory.
- The guard refused three commands in session 1: a `cat`, a `head` on pipeline files, and a redirect into `graphs/`.
    Each refusal is logged by `deeper_research/guard.py`.

## Outside calls

- Asta: 0.
- WebSearch: 0.
- WebFetch: 0.
- The scripts called the Semantic Scholar Graph API themselves. In order:
    - session 1: `pool.py` once, `expand.py collect` twice;
    - session 2: `expand.py collect` once;
    - session 3: `add-expand` twice, `pool.py` once, `fringe.py collect` twice;
    - session 4: `fringe.py collect` once, `add-fringe` once, `pool.py` once.
