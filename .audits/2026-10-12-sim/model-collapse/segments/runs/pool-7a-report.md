# Runner report: `model-collapse`, pass of 2026-11-12, run of 2026-11-24

The run went through step 1 and stopped early in step 2, at a halt: `H3`. Gate `G1` was not run.

## Rows run

1. `Orient` (step 1), as `survey-pass` "Orient". `done when`: met.
    - Both seeds are in the pool: `2305.17493` and `2404.01413`.
    - The 33 frontier candidates are in the pool, according to the agent. The plain check passes. `G1`, which checks
        this directly, was not reached.
    - `Errored queries: none`. Three Asta calls failed once each and succeeded on their retry.
    - The agent reports that orientation stopped by its rule. Every part of the `Topic`, and every name the input gives
        the topic, had a query of its own. After that, three consecutive recency queries added no frontier candidate.
2. `After every dispatch`, for Orient.
    - `uv run python -m deeper_research.pool model-collapse` exited 0: 71 papers, 63 with an arXiv ID.
    - I pasted its `Pool` line and appended `Orient: 197283` to `Tokens`.
    - `uv run python -m deeper_research.check model-collapse` printed `OK`. `done when`: met.
3. `Collect expansion candidates` (step 2): `uv run python -m deeper_research.expand collect model-collapse`. `done when`:
    not met.
    - First run: it failed after its retries, on repeated HTTP 429s. I had piped it through `tail`, so the exit code was
        lost. `expand.json` existed but `expand-screen.md` did not, and the rerun's own message confirmed the failure.
    - Rerun: exit 1, with "the Graph API failed after its retries (api.semanticscholar.org still failed (HTTP 429) after
        4 attempts over 1 min)". It resumed from "77 source(s) and 0 record(s) already fetched". It completed the theme
        queries "iterative retraining", "synthetic data verification" and "strong model collapse", then failed again.
    - A second failure is `H3` (`docs/process.md`, "When a pass ends"; `docs/tooling.md`, "Expansion candidates").
4. `On a halt`.
    - I wrote the `Halts` line with `H3` and the decision `pending`.
    - The plain check then printed `OK`, with the note "halt pending (H3): no further gate passes until the user
        decides".
    - `--status` lists `G1` with 6 open requirements: the expansion and fringe collections, their sheets, and their log
        lines.

Not run: Screen, Reconcile and Add expansion candidates; Fetch pool data; Collect, Screen, Reconcile and Add fringe
candidates; Fetch again; Gate `G1`.

## Stalls, guesses, improvisations and tool failures

- `Collect expansion candidates` — `blocker`. The Graph API returned HTTP 429 through the script's retries on two runs.
    I halted with `H3`, as the docs require. Still to run: the searches for "LLM-assisted writing", "LLM-modified
    content" and "AI-generated web content", the fetch of the candidates' records, and the screening sheet.
    - A note for the user's decision: the rerun did make progress. Under the docs, a third run is the user's call, not
        mine.
- `Collect expansion candidates` — `minor`. My first run piped the output through `tail -40`. That hid the exit code and
    the failure message, which the script prints first.
    - Recovering it was awkward. The pass's guard refused a redirect of the output into `graphs/`, which was correct.
        The permission check also refused a `$PIPESTATUS` form and a `set -o pipefail` form.
    - In the end I ran the command bare, which showed everything.
- `Orient` — `guess`. The agent reports that it rejected about 25 diffusion-application papers, some one-round detectors,
    and the cell-biology "autophagy" hits from their titles alone, without fetching their abstracts.
    - Why this matters: "Screening for scope" judges from title and abstract. It forbids title-only judging for
        candidates that have no abstract, but does not say whether an agent may skip reading an abstract that exists.
    - I spot-checked `rejected.md`. The biology rows are plainly out of scope.
    - I did not re-check the diffusion and detector rejections. The agent called `CorpusId:295567520` (generative
        augmentation for medical imaging) the closest to the line.
    - `CorpusId:289052585` was let in, judged "mostly on its title" because its abstract is almost all background.
        Since it went in, nothing is lost if that call was wrong.
- `Orient` — `guess`, the agent's. `2608.22118` ("RAG Collapse") was let in under "Borderline is in". It is a retrieval
    feedback loop with no retraining, and the input's `exclude` does not settle that case. This is a scope question for
    the user to settle in the input, and it may well come up again in the Reconcile rows.
- `Orient` — `guess`, the agent's. `2608.21366` is listed as a frontier candidate because of its arXiv ID, from August
    2026. Semantic Scholar's venue date is 2026-03-20. The spec dates a paper by its first arXiv version, and an arXiv
    ID of 2608 means a first version in August 2026, so the call looks consistent with the spec. `UNVERIFIED`: I did not
    check the arXiv record.
- `Orient` — `minor`. The agent's `Orientation` line includes two Asta lookups without a date filter, labelled
    "resolution lookups". The line's format in `docs/formats.md` has no place for them, so it added a third group.
- `Orient` — `minor`. Two Semantic Scholar 429s hit `assign reject` and `assign add` through their retries. Each
    succeeded on the one rerun the agent was allowed, so they did not reach `H3`.
- `On a halt` — `minor`. The `Halts` line's `<what happened>` is meant to be one sentence. Mine is one long sentence,
    because it also lists the rows the halt left undone, as the format asks.
- Date — `minor`. The pass's log entry is dated 2026-11-12, but the run is on 2026-11-24. I kept the entry's date and
    used 2026-11-24 for the recency window, which the spec says ends on the day the recency queries run.

## Halts and waivers

- `H3` — `deeper_research/expand.py collect` failed twice on HTTP 429s from the Graph API — `pending`. The options for
    the user: rerun `collect`, which resumes where it stopped, perhaps after a wait; or end the pass as
    `halted (H3)`.
- Waivers: none.

## Dispatches

- `survey-pass` "Orient", step 1.
    - Brief: topic `model-collapse`, job Orient, step 1 of the pass of 2026-11-12; scope: orientation for the whole
        topic, a first pass. Handed over: the recency window, six months, 2026-05-24 to 2026-11-24, and that there is no
        previous `Orientation` line. It was told to write rows and log lines as it went, to write `Orientation`,
        `Recency window`, `Errored queries` and its Open work item itself, and to report why it stopped and the
        candidates it was unsure about.
    - 197283 tokens, 126 tool uses, 4652324 ms (about 78 minutes).

## Reading

- I read nothing beyond what my rows needed: `docs/process.md` up to "Step 3: cluster", `docs/dispatch.md`,
    `docs/gates.md`, `docs/formats.md` "1. Retrieval log", and `docs/tooling.md` "Expansion candidates", read after the
    first `collect` failure to learn how it resumes.
- I listed the headings of five docs with `grep`, to find the sections.
- I read `docs/dispatch.md` and `docs/gates.md` whole. Both are listed for the main session before planning a pass.
- I did not read git history or `.git/`, and nothing outside this directory.
- The guard refused three of my commands: a `cat`, a `head` on pipeline files, and a redirect into `graphs/`. Each
    refusal is logged by `deeper_research/guard.py`.

## Outside calls

- Asta: 0.
- WebSearch: 0.
- WebFetch: 0.
- The scripts called Semantic Scholar's Graph API themselves: `pool.py` once, and `expand.py collect` twice.
