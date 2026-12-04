# Runner report: model-collapse, step 7 through Gate G5

The pass of 2026-11-12 ran from step 7's first row through Gate `G5`. The run was cut by the account's usage limit
partway through the judgement audits, then resumed. `G5` passed on 2026-12-04, and the pass `finished (F1)`.

## 1. Rows run

Before the stop:

1. `7 Draw the coverage sample`: `uv run python -m deeper_research.coverage draw model-collapse 1`. It exited 0 and
    wrote `coverage-1.md` with 10 candidates, seed 1, drawn from the 65 worst-covered of 258 eligible papers. The radius
    is max 0.476, p90 0.179 and mean 0.085.
2. `7 Coverage test`: one `survey-pass` "Coverage test" dispatch. `coverage.py line` prints
    `round 1: 1 of 14 sampled candidates changed the output (2606.05168: Gaps: ...); new clusters: none`, with a bound of
    39%. The line in the log matches the printout. The agent added four recency papers to the pool and rejected 52.
    It recorded 100 results for the recency query.
3. `any After every dispatch` / `7 Late papers`: `assign late` exited 0. It assigned all 4 late papers, with no
    `RECLUSTER:`. I wrote the `Pool` and `Late papers` lines and the `Tokens` entry. The plain check then failed only on
    `g4.counted-rows`, which is Revise's open work.
4. `7 Revise`, with K = 1 and no new cluster, so the round converged:
    - `Selection`, for `recursive-training-theory`: it added 2606.05168 as `bridge:ai-text-prevalence`, with source
        `abstract`. After the dispatch I ran `bib` (27 entries), put the row in Open work's
        `Rows needing verification`, set `Coreset` to 27 rows and appended `Tokens`. The check failed only on
        `g4.counted-rows`, which is expected.
    - Step 5's `Fetch the full texts`: `fulltext --abstract` exited 0. It fetched 2606.05168 from HTML, so there was no
        bibliography cut to check by hand. `CorpusId:286833714` is still missing.
    - Step 5's `Characterise and verify`: one Verification agent. The row is now `full-text`, and the check is OK.
    - Step 5's `Check conditions`: one Condition check agent. It added 4 conditions and fixed no contradictions. It
        returned 6 `Unbacked phrases`, which I wrote to Open work.
    - Step 5's replacements: none needed. No row was uncheckable and there were no selection errors.
    - Step 5's `Bibliography, checks and sheets`: all exited 0. The gate rows were skipped, as Revise says.
    - Step 6's `Write the output`: I revised the legend, the bridge sentence in `Landscape`, the `Gaps` item
        `Prevalence and theory` and Question 1's prior art. The check is OK.
    - Step 6's `Check the output`: the Output check returned 7 problems. I fixed all 7 and rejected none, then wrote
        `Output check ...; round 1: 7 problems returned, 7 fixed, 0 rejected`. The check is OK.
5. `7 Draw the judgement audits`: `audit reverify` drew 5 rows (2307.01850, 2311.12202, 2606.05168, 2611.01059 and
    2611.08892). `audit trace` drew 15 of 69 sentences. Both exited 0.
6. `7 Re-verify the sample`: a fresh agent filled every cell, and `fill` reported 0 empty. The check is OK.
7. `7 Judge the audits`: `audit compare` wrote 40 cells. The Judgement audit dispatch was then cut off by the usage
    limit.

After the stop:

8. `7 Judge the audits`, resumed. The new agent judged both sheets in full. `audit line` prints
    `re-verification: 19 of 40 cells agree, 18 partly, 3 differ, over 5 rows (seed 1); faithfulness: 12 of 15 sentences supported, 3 partly, 0 unsupported (seed 1)`.
    The line in the log matches it, and the check is OK.
9. `7 End the round`: `F1`, since there was no new cluster and one output change. The user has not reviewed the
    clusters, and the pass does not wait for that review. I wrote
    `Ended: finished (F1); round 1: 1 of 14, bound 39%; radius 0.476, p90 0.179; 1 round; 27 rows`.
10. `7 Gate G5`: `check --gate G5` passed. I added `G5 2026-12-04` to `Gates`, and the plain check is OK.

## 2. Stalls, guesses, improvisations and tool failures

- `Coverage test` (`minor`): the `Bash` hook refused `cat` on `coverage-1.md`. I read the file with Read instead.
- `Coverage test` (`guess`): the agent ran the same recency query at limits of 25, 50 and 100, and recorded it as "100
    results". Only four results entered the pool, so the sheet has 14 candidates rather than 15. I accepted this.
- `Coverage test` (`minor`): the agent wrote into Open work's `Papers that could not enter the pool` several plainly
    out-of-scope results that had no abstract, such as one on lithium batteries and one on bile-duct stones. The spec
    says a result with no abstract "is not a candidate: note it", so I left them.
- `Coverage test` (`guess`): counting 2606.05168 as `changes Gaps` is weak, as the agent itself flagged. A stricter
    reading would give K = 0. Both readings converge, so `F1` does not turn on it.
- `Coverage test` (`minor`): one `get_paper_batch` call returned ConnectionRefused and succeeded on retry. The agent
    did not log it under `Errored queries`, since the retry succeeded.
- `Revise` (`guess`): I gave the role as `bridge:ai-text-prevalence`, by step 7's rule for a change that "is a
    connection between clusters".
- `Revise Selection` (`guess`): the Selection brief's handover list ("in step 5, ... instead; in step 7's Revise,
    each paper the coverage round counted") does not say whether the frontier candidates and seeds are still handed
    over in Revise. I handed over only the cluster's check lines, the counted paper, the `Dimensions` line and a
    pointer to the `exclude` lines.
- `Revise Selection` (`minor`): I pointed the agent to the input file's `exclude` lines rather than pasting them.
- `Revise Verification` (`guess`): the brief does not say how to name a one-row Revise dispatch in `Tokens`. I named
    the entries by block, the Revise round and the paper ID.
- `After Verification` (`minor`, my error): when I removed 2606.05168 from `Rows needing verification`, the newline
    before `Unbacked phrases` was lost, joining two Open work items on one line. The plain check did not catch it. I
    found it at the next edit and restored the line break.
- `Output check` (`guess`): three problems ask for fixes that lie in the evidence files, which only verifying agents
    write. I fixed the output's wording to match the recorded evidence instead: "data contamination rate", "the last
    point", "lower its own alignment", "non-IID" and "at the common-length budget". I did not re-dispatch verification.
- `Output check` (`guess`): for the `uncounted` 39% in the legend, I removed the number rather than rejecting the
    problem.
- `Judgement audit` (`blocker` at the time): the dispatch was cut off by the account's usage limit. It was handled as
    a stopped agent; see section 3.
- `Resume` (`minor`): the first resume note named Verification agents as stopped. No Verification agent was running;
    the one stopped was the Judgement audit. That note was later withdrawn.
- `Resume` (`guess`): after my single edit, the `Tokens` line held `Judgement audit stopped: 45559` twice. I do not
    know how the second copy got there; it may come from the withdrawn run. I reduced it to one entry.

## 3. Halts and waivers

- No halt was met in this run. The `Halts` line keeps its earlier entries (`H3` twice, `H5`, `H7`), all decided
    before this run.
- `Waivers` is still `none`.
- The usage-limit stop was not a halt. It was handled as a stopped agent (`docs/dispatch.md`).
- What I found on disk for the stopped Judgement audit agent:
    - `audit line` reported every row unjudged: 40 rows of `reverify-compare.md` and 15 of `faithfulness.md`.
    - There was no `Judgement audit` line in the log.
    - It had therefore left nothing to keep. I re-dispatched the full scope and told the new agent what the disk
        showed.
    - Its `Tokens` entry reads `Judgement audit stopped: 45559`, the count the harness returned.
- To report to the user, as step 7 asks for each `differ` and `unsupported`:
    - There are three `differ` cells, all `method name`, each one side `n/a` against a name: 2307.01850, 2311.12202 and
        2611.01059.
    - There is no `unsupported` sentence.
    - The audit agent also flagged that 2611.01059's `result` may lack a "single seed" condition. This is `UNVERIFIED`.

## 4. Dispatches

| brief | subagent tokens | tool uses | duration |
| -- | -- | -- | -- |
| `Coverage test` round 1, the 10 drawn candidates plus recency | 225408 | 75 | 1792534 ms |
| `Selection` recursive-training-theory, Revise round 1, the counted paper 2606.05168 | 73092 | 21 | 246550 ms |
| `Verification` recursive-training-theory+image-self-consuming, row 2606.05168 | 104832 | 29 | 234809 ms |
| `Condition check` recursive-training-theory+image-self-consuming, row 2606.05168 | 59110 | 18 | 76783 ms |
| `Output check` round 1 | 159588 | 54 | 231971 ms |
| `Re-verification`, the 5 rows of `reverify.md` | 117286 | 35 | 162587 ms |
| `Judgement audit`, stopped by the usage limit | 45559 | 12 | 55424 ms |
| `Judgement audit`, re-dispatched over both sheets in full | 112902 | 27 | 133698 ms |

## 5. Reading

- I read `docs/dispatch.md` whole, since it is the main session's file. Its "Briefs" covers dispatches I did not make,
    such as Screening, Naming and Probe.
- I read `docs/process.md` lines 1–205, the overview, order of operations and "When a pass ends", and "Step 7" with
    "Auditing the judgements".
- I read `docs/gates.md` whole.
- In `docs/formats.md` I read "1. Retrieval log", the whole `graphs/<topic>/` section and "The coverage sheet". The
    `graphs/<topic>/` section covers more files than the coverage sheet.
- In `docs/tooling.md` I read "Coverage" and "Judgement audits".
- I read parts of `inputs/model-collapse.md`: `Clustering`, for the `exclude` lines, and `Dimensions`, to judge the
    Selection agent's dimension values.
- I read parts of `outputs/model-collapse.md`, for the revision, and the evidence file of 2606.05168. I also grepped
    the evidence of 2605.29267, to fix Output check problems.
- I read no git history and nothing outside this directory, and I did not list `.git/`.

## 6. Outside calls

- I made none myself: 0 Asta, 0 WebSearch and 0 WebFetch calls. Every outside call went through the dispatched agents
    or the `deeper_research` scripts.
