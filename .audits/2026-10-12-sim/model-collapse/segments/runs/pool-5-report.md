# Runner report: `model-collapse`, steps 1–2 through Gate `G1`

The run covers two sessions. The first stopped on the account's usage limit during the fringe Reconcile. The second
resumed from the sheets' `verdicts` printouts and the log, and went on through `G1`. `G1` passed on 2026-11-14.

## 1. Rows run

In the order of operations, with each row's `done when` result:

1. `1 Orient` — `survey-pass` "Orient". Done: both seeds and all 11 frontier candidates are pool rows (checked with Grep
    on the survey's links). One frontier-grade paper (Bhat, FoGen workshop) is in Open work, since Semantic Scholar does
    not know it. `Errored queries: none`. The agent says orientation stopped by its rule after query 16; see section 2.
    - `After every dispatch`: `deeper_research.pool` fetched 60 papers; the `Pool` line and tokens written; the check
        exited OK.
2. `2 Collect expansion candidates` — `deeper_research.expand collect`. Exit 0, no `STOP: H14`. It wrote 1163 rows.
    Every seed and frontier candidate was found (checked in `expand.json` with `jq`), so there is no Open work entry.
3. `2 Screen expansion candidates` — 12 `survey-screen` "Screening" agents in parallel, blocks 1–100 … 1001–1100 and
    1101–1163. Done: `expand verdicts` printed `1163 row(s): 168 yes, 995 no, 0 unjudged`. Tokens were recorded per
    dispatch, and the check exited OK.
4. `2 Reconcile expansion verdicts` — one `survey-screen` "Reconciling" agent, rows 1–1163. Done: four split groups,
    each decided once, and six rows changed (98, 99 to in; 465, 631, 673, 912 to out). The sheet stood at 166 yes, 997
    no. The `Reconciliation` line was written.
5. `2 Add expansion candidates` — `deeper_research.assign add-expand`. Exit 0. It added 166 papers and recorded 997
    rejections. It reported no `no` for a pool paper, so there was no `H12` re-judging. The `Expansion` line was pasted
    as printed.
6. `2 Fetch pool data` — `deeper_research.pool`. Exit 0: 226 papers, no unresolved paper, no paper without an embedding.
    The `Pool` line was replaced, and the check noted no unfetched paper.
7. `2 Collect fringe candidates` — `deeper_research.fringe collect`. Exit 0: hidden 57, new 60, 117 unique.
8. `2 Screen fringe candidates` — two blind `survey-screen` "Screening" agents in parallel, rows 1–59 and 60–117. Done:
    `117 row(s): 21 yes, 96 no, 0 unjudged`.
9. `2 Reconcile fringe verdicts`, first attempt (before the usage limit) — the blind "Reconciling" agent was stopped by
    the account's usage limit after 16 tool uses. It had changed no verdict: the counts were unchanged after the resume.
10. `2 Reconcile fringe verdicts`, rerun (after the resume) — a fresh agent. Done: one cross-sheet group (iterated
    learning) was decided as the expansion sheet's precedent had decided it, `undecided (in)`. Rows 23, 58, 59 and 113
    changed to yes, leaving 25 yes and 92 no.
11. `2 Add fringe candidates` — `deeper_research.assign add-fringe`. Exit 0: 25 added, 11 of them without an arXiv ID,
    and `no ID, not added 0`. The `Fringe` line was pasted.
12. `2 Fetch again` — `deeper_research.pool`. Exit 0: 251 papers, 200 with an arXiv ID, none unresolved or without an
    embedding. The `Pool` line was replaced.
13. `2 Gate G1` — first run FAIL, on `g1.reconciliation` (see section 2). After a format fix to the line, the second run
    passed. `G1 2026-11-14` was added to `Gates`, and the plain check exits OK.

## 2. Stalls, guesses, improvisations and tool failures

- `2 Gate G1` — `guess`. The first `--gate G1` failed `g1.reconciliation`. The fringe Reconcile agent had returned its
    entry as `-> undecided (in), as decided on the expansion sheet, rows changed: …`. I pasted it as returned, and the
    extra phrase breaks the parser. I deleted the phrase myself, since the main session writes that line. The decision
    and the rows changed are untouched. I did not treat this as `H9`, because the line's writer (me) could fix it. The
    `Reconciling` brief could say that a decision is followed directly by `rows changed:`.
- `2 Reconcile fringe verdicts` — `blocker`, then resumed. The agent died on the account's 5-hour usage limit, and the
    run stopped there. On resume, I confirmed from `fringe verdicts` that nothing had changed, and re-dispatched the same
    brief to a fresh agent.
- `Tokens` for that stopped agent — `guess`. `docs/formats.md` says a dispatch that ended without a count, "such as one
    stopped by a usage limit", is `<brief>: unreported`. This one did return a count (38142), so I recorded the count,
    as `Reconciling fringe stopped by usage limit: 38142`. Another agent might have written `unreported`, or chosen a
    different label.
- `1 Orient` stopping rule — `guess`, the agent's improvisation. It met "two consecutive queries add no new frontier
    candidate" at queries 8–9, but kept going on purpose, to cover parts of the `Topic` it had not yet searched. That
    found two more frontier candidates, and it stopped after query 16. I accepted it.
    - The upshot is that, on this topic, the rule as written would have stopped orientation too early.
    - The agent also noted that WebSearch has no date filter. Its "recency" queries were limited by wording only, and
        it checked window membership afterwards against arXiv's first-version dates.
- `1 Orient` / `2 Collect fringe candidates` — `guess`, not acted on. Orient left out `CorpusId:271448069` (the Nature
    version, "AI models collapse when trained on recursively generated data") as a second record of seed `2305.17493`,
    neither added nor rejected. It nevertheless entered the pool through expansion screening: it appears among the
    fringe route's top-cited pool seeds.
    - `deeper_research/check.py` does not flag it, because the titles differ.
    - Whether to merge it into `2305.17493` (`docs/formats.md`, "Paper IDs") is not a decision of these rows, so I left
        it. It needs a look before step 3, since two records of one paper would distort in-degree and clustering.
- `2 Reconcile expansion verdicts` — `guess`. The agent returned Open work items asking the user to settle two scope
    questions in the input. No Open work heading fits "questions for the input" (`docs/formats.md`, "5. Open work"), so I
    did not write them. The `undecided (in)` marker in `Reconciliation` is the spec's trace for one of them.
    - The other question, inference-only loops and corpus loops, was decided `out` for the inference-only chains.
        Rows 437 and 669, LLM text accumulating in retrieval corpora with no model retrained, stay `in`. The user may
        see that as inconsistent with the `out` decision.
- `2 Screen fringe candidates` — `guess`, minor. I split the 117 rows into two near-equal blocks (1–59, 60–117) rather
    than 1–100 and 101–117. Both satisfy "at most 100 rows".
- `2 Screen expansion candidates` — `minor`. The blocks' own reports sum to 170 `yes`, but the sheet says 168: at least
    one report misstated its count, and block 1–100's report corrected itself mid-text. I took the sheet's count.
- `2 Collect expansion candidates` — `minor`. I kept only the tail of the printout, so I confirmed in `expand.json`
    with `jq` that no start paper was `not found`. Frontier candidates `2609.09572` and `2610.36631` returned 0
    references and 0 citers. The docs prescribe no action for this, and the gate passes.
- Bash — `minor`, tool failure. Two commands were refused with "A variable in this command can't be checked before it
    runs": one used `echo EXIT $?`, the other a `for` loop. I reran the check without `$?`, and did the seed and
    frontier lookup with Grep.
- `minor`: `CLAUDE.md` names `tests/gates/`, but this directory has none. It did not affect any row.
- `minor`: the repository is on branch `master`, and `CLAUDE.md` asks for commits on a `pass/<topic>` branch. I made no
    commit, since none was asked for, so the history check compares against the scratch commit.
- `minor`: the resume prompt read "wait for the 12 expansion screening agents, then reconcile". That was stale, because
    those agents and the expansion Reconcile had already finished. I followed its instruction to read the state from
    the sheets and the log.

## 3. Halts and waivers

- Halts: none. `Halts` stays `none`.
- Waivers: none.
- Not a halt, but for the user: the scope question "iterated-learning transmission chains of human or Bayesian
    learners" is `undecided (in)` on both sheets. Its rows are in the pool by "Borderline is in" until the user settles
    it in the input's `Clustering` section.

## 4. Dispatches

Brief, as named in `Tokens`: tokens reported, tool uses, duration.

- `Orient`: 147432 tokens, 71 tool uses, 1512 s.
- `Screening expand 1-100`: 74715, 20, 107 s.
- `Screening expand 101-200`: 74002, 20, 132 s.
- `Screening expand 201-300`: 79371, 20, 119 s.
- `Screening expand 301-400`: 89188, 22, 157 s.
- `Screening expand 401-500`: 88887, 22, 160 s.
- `Screening expand 501-600`: 84616, 23, 159 s.
- `Screening expand 601-700`: 85162, 22, 147 s.
- `Screening expand 701-800`: 81840, 20, 142 s.
- `Screening expand 801-900`: 87683, 21, 148 s.
- `Screening expand 901-1000`: 86803, 23, 125 s.
- `Screening expand 1001-1100`: 80400, 22, 133 s.
- `Screening expand 1101-1163`: 62799, 21, 90 s.
- `Reconciling expand` (rows 1–1163): 159303, 68, 326 s.
- `Screening fringe 1-59` (blind): 62018, 17, 95 s.
- `Screening fringe 60-117` (blind): 60837, 20, 101 s.
- `Reconciling fringe`, stopped by the usage limit: 38142, 16, 28 s.
- `Reconciling fringe`, rerun: 70681, 35, 149 s.

That is 18 dispatches, about 1.55M tokens. The `Preflight` dispatch (40755) belongs to step 0, before this run.

## 5. Reading

- `docs/gates.md`, whole, and `docs/dispatch.md`, whole. The index tells the main session to read both before planning
    a pass; the later briefs in `dispatch.md` were more than these rows needed.
- `docs/process.md`, lines 1–400. That is the overview, the order of operations, "When a pass ends", steps 1 and 2, and
    the opening of step 3. The step 3 part was beyond what these rows needed; it came in the same read.
- `docs/formats.md`, lines 146–403. I needed "Paper IDs", "1. Retrieval log" and "5. Open work". The Clusters, Coreset
    and Pool format sections in that range were beyond need.
- `docs/tooling.md`, lines 1–304. I needed "Consistency check", "Pool table", "Expansion candidates", "Screening sheets",
    "Pool metadata" and "Fringe candidates". "Preflight", "Input" and "Guards" were beyond need. I read "Guards" to know
    what the screening agents may run.
- `.claude/agents/`, a directory listing only, to confirm the agent definitions exist. I did not read the files.
- I made no read of git history and did not list `.git/`. The session's start-up context included a git-status snapshot
    with one recent commit line; I did not request it. I read no file outside this directory.

## 6. Outside calls

None. I made no Asta, WebSearch or WebFetch call myself: 0 of each. Every retrieval ran either in subagents or in the
repo's scripts, which call the Semantic Scholar Graph API. My only data reads were `jq` on `graphs/model-collapse/expand.json`
and the scripts' printouts.
