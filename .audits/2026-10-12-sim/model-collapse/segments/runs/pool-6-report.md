# Runner report: `model-collapse`, steps 1–2 through Gate `G1`

The run went from step 1, Orient, through Gate `G1`, which passed on 2026-11-24. It stopped there, before step 3.

It happened in three sessions:

- `Session 1`: Orient, and step 2's expansion rows up to the Reconcile. It ended in the Reconcile, when the account hit
    its usage limit.
- `Session 2` (2026-11-18): it finished the expansion rows, then halted at `H3` on the row "Collect fringe candidates".
- `Session 3` (2026-11-24): it recorded the user's decision on `H3`, which was to continue. Then it reran the fringe
    collection and ran the fringe rows and Gate `G1`.

Nothing was committed: the brief did not ask for a commit, and the working tree is on `master` as the run found it.

## 1. Rows run

- `1 Orient`: `survey-pass` "Orient", followed by "After every dispatch": `deeper_research.pool` (73 papers, 63 with an
    arXiv ID), the `Pool` line and `Tokens`, then `check`. Done when, met:
    - every frontier candidate is in the pool, which the check confirms;
    - both seeds (`2305.17493`, `2404.01413`) are in the pool;
    - `Errored queries` is `none`;
    - orientation stopped by its rule: two empty recency queries in a row, after every part of the `Topic` had had a
        query of its own;
    - Open work holds two papers with no abstract.
- `2 Collect expansion candidates`: `expand collect` exited 0. It appended 1448 rows to `expand-screen.md`. It reported
    `not found 0`, so no start paper went to Open work. Done.
- `2 Screen expansion candidates`: 15 `survey-screen` "Screening" agents ran in parallel, on rows 1–100, 101–200, …,
    1401–1448. Done: `expand verdicts` printed 1448 rows, 170 yes, 1278 no, 0 unjudged. The check passed.
- `2 Reconcile expansion verdicts`: one `survey-screen` "Reconciling" agent, which stopped on the usage limit, then a
    second one to finish its job (see section 2).
    - The final sheet has 182 yes, 1266 no, 0 unjudged.
    - The `Reconciliation` line is written, with 7 groups: 6 `undecided (in)` and 1 `out`. Every group lists the rows it
        changed.
    - The check passed. Done.
- `2 Add expansion candidates`: `assign add-expand` exited 0.
    - It added 182 papers to the pool and recorded 1266 rejections in `rejected.md`.
    - It listed no in-scope candidate without an ID or an embedding, so nothing went to Open work.
    - I pasted the `Expansion` line as printed. The check passed. Done.
- `2 Fetch pool data`: `deeper_research.pool` exited 0, with 255 papers, 0 unresolved and 0 without an embedding. I
    replaced the `Pool` line. The check passed, with no unfetched-paper note. Done.
- `2 Collect fringe candidates`, first attempt (2026-11-18): `fringe collect` failed with a Python traceback,
    `urllib.error.HTTPError: HTTP Error 429`, while fetching the `hidden` route's 1008 out-of-pool references. I ran it
    once more, as `H3` allows for a network failure, and it failed the same way. Result: halt `H3`, recorded as
    `pending`.
- `any On a halt` (2026-11-24): I recorded the user's decision, to continue, in place of `pending` in the `Halts` line.
- `2 Collect fringe candidates`, rerun (2026-11-24): exit 0. It found 114 unique candidates: `hidden` 55 and `new` 59.
    - It did not collect 241 already rejected, 4 already in the pool under another record, and 2 with no abstract.
    - It wrote `fringe.json` and `fringe-screen.md`. Done.
- `2 Screen fringe candidates`: 2 blind `survey-screen` "Screening" agents, on rows 1–100 and 101–114. Done:
    `fringe verdicts` printed 114 rows, 20 yes, 94 no, 0 unjudged. The check passed.
- `2 Reconcile fringe verdicts`: one blind `survey-screen` "Reconciling" agent.
    - It found one split group, measurements of narrowing in LLM output with no model retrained on it. The expansion
        sheet's earlier `undecided (in)` decision on that group was precedent, so it re-judged row 14 to `yes`.
    - The sheet now has 21 yes, 93 no.
    - I appended its entry to the `Reconciliation` line. The check passed. Done.
- `2 Add fringe candidates`: `assign add-fringe` exited 0. It added 21 papers to the pool; `no ID, not added 0`, so
    nothing went to Open work. I pasted the `Fringe` line as printed. Done.
- `2 Fetch again`: `deeper_research.pool` exited 0, with 276 papers, 223 with an arXiv ID, 0 unresolved and 0 without an
    embedding. I replaced the `Pool` line. The check passed. Done.
- `2 Gate G1`: `check --gate G1` passed. I added `G1 2026-11-24` to `Gates`, and the plain check then passed. Done.

## 2. Stalls, guesses, improvisations and tool failures

- `blocker` — `2 Collect fringe candidates`, 2026-11-18. `deeper_research/fringe.py collect` hit HTTP 429 twice, and
    both times `net.py`'s retries ran out and the script ended in an uncaught traceback. Earlier the same day,
    `add-expand` and `pool.py` had also needed long 429 backoff, with one call reaching retry 7 of 7. What I did instead:
    recorded `H3` with `pending` and stopped. The user decided on 2026-11-24 to continue. The rerun then succeeded on its
    first attempt.
- `guess` — `2 Reconcile expansion verdicts`. The Reconciling agent stopped on the account's usage limit before
    returning. Its re-judgements were on the sheet, but its `Reconciliation` line was lost. `docs/dispatch.md` says how
    to restart a stopped Screening agent but not a stopped Reconcile. What I did instead:
    - I found its 9 re-judged rows from their "reconciled" reasons. Those reasons account exactly for the move from 170
        to 177 `yes`.
    - I dispatched a fresh Reconciling agent over the same range. I handed it those rows, told it to keep the first
        agent's decisions unless one contradicted the input, to check for groups still split, and to return the whole
        line.
    - It kept all six of the first agent's decisions. It re-judged 5 more rows, 4 into existing groups and 1 as a new
        group, and returned the line.
    - The catch: any group the first agent decided without changing a row cannot be recovered. The second agent says so
        too.
- `guess` — `Tokens`, for the stopped Reconcile. I wrote it as `Reconciling expand stopped: 174733`, since the harness
    did return a count. I named each entry's scope by its sheet: `Screening expand <a>-<b>`, `Reconciling expand`,
    `Screening fringe <a>-<b>`, `Reconciling fringe`. The format asks for the brief's name and scope without commas or
    colons, but gives no form for a sheet's row range.
- `guess` — `Halts`, the decision's wording. The form is `<id> — <what happened> — <the user's decision, YYYY-MM-DD>`. I
    wrote the decision as "continue: the failure was passing load on the Graph API, which refused with HTTP 429; rerun
    Collect fringe candidates and carry on, 2026-11-24". The words paraphrase the user's message.
- `guess` — `2 Screen fringe candidates`, the block split. I split the 114 rows into 1–100 and 101–114, the fewest
    agents the rule of "at most 100 rows" allows. An even split of 57 and 57 would have met the rule too.
- `guess` — `2 Reconcile fringe verdicts`, its brief. I told the agent that the expansion sheet's verdicts are earlier
    rows, to be treated as precedent and not changed, as "Reconciling the verdicts" says.
- `guess` — Orient, the themes. The agent's themes include "linguistic diversity", which matched 10689 papers. Its 50
    most-cited matches were almost all linguistics and education. "machine-generated text detection" brought mostly
    detector papers, which the input's `exclude` rules out. That was about 100 rows of screening that probably added
    nothing. No row of the order of operations has the main session review the themes, so I let them stand.
- `guess` — Orient, the recency queries. The agent ran them through Asta `search_papers_by_relevance` with a date
    filter, not WebSearch. Step 1 says "Run WebSearch …; In addition, run a set of recency queries", which does not name
    a tool for the recency set. I accepted it, since its `done when` was met. Another agent might have used WebSearch.
- `guess` — Two agents returned items with no Open work heading to put them in. I wrote neither:
    - Screening rows 901–1000 reported that row 982's title does not match its abstract, which may mean a bad record.
        The row is judged `no` either way.
    - The fringe Reconcile asked that the user rule in the input on two undecided kinds of paper. Those groups are
        already recorded as `undecided (in)` in the `Reconciliation` line, which is where the docs put them.
- `minor` — Screening rows 1101–1200 returned a `Log:` line that is not a log line of the format. I ignored it.
- `minor` — Orient. Three WebSearch queries in `Orientation` contain nested double quotes. The check accepts them; the
    agent noted that step 2 does not parse that part of the line.
- `minor` — The `Expansion`, `Reconciliation`, `Fringe` and `Halts` lines are written as single long lines, as printed or
    returned. mdformat skips `surveys/`, so they were left unwrapped.
- `minor` — Reconcile. The `undecided (in)` groups are gaps in the input that the user may settle in
    `inputs/model-collapse.md` (`Clustering`). Six come from the expansion Reconcile; the fringe one adds rows to one of
    them. The two the fringe Reconcile flagged most strongly are measured narrowing of LLM output with no retraining,
    and non-generative learners degrading on their own outputs. The docs record such groups in the `Reconciliation`
    line only, not as a halt, so nothing else was written.
- `minor`, tool failure — In the first session, I made one stray `Agent` call with an invalid agent type. It errored and
    did nothing.
- `minor`, findability — The `Tokens` format says how to record a stopped dispatch, but `docs/dispatch.md` names a
    restart procedure only for Screening.

## 3. Halts and waivers

- `H3` — `deeper_research/fringe.py collect` failed twice with HTTP 429 tracebacks after its retries, on 2026-11-18. It
    left undone the rows Collect fringe candidates through Gate `G1`. The user decided on 2026-11-24 to continue, since
    the failure was passing load on the Graph API. The decision now stands in the `Halts` line in place of `pending`. The
    rows it had left undone then ran, and `G1` passed. Status: decided.
- Waivers: none.

## 4. Dispatches

| brief | scope | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| `survey-pass` Orient | whole topic | 192358 | 68 | 1664486 ms |
| `survey-screen` Screening | expand rows 1–100 | 74936 | 21 | 120216 ms |
| `survey-screen` Screening | expand rows 101–200 | 76645 | 25 | 134486 ms |
| `survey-screen` Screening | expand rows 201–300 | 77148 | 23 | 115440 ms |
| `survey-screen` Screening | expand rows 301–400 | 78802 | 21 | 123688 ms |
| `survey-screen` Screening | expand rows 401–500 | 78740 | 20 | 121724 ms |
| `survey-screen` Screening | expand rows 501–600 | 81564 | 24 | 145614 ms |
| `survey-screen` Screening | expand rows 601–700 | 83337 | 23 | 154939 ms |
| `survey-screen` Screening | expand rows 701–800 | 85720 | 22 | 155973 ms |
| `survey-screen` Screening | expand rows 801–900 | 84701 | 23 | 147578 ms |
| `survey-screen` Screening | expand rows 901–1000 | 80577 | 24 | 146834 ms |
| `survey-screen` Screening | expand rows 1001–1100 | 84552 | 22 | 162232 ms |
| `survey-screen` Screening | expand rows 1101–1200 | 85365 | 21 | 126355 ms |
| `survey-screen` Screening | expand rows 1201–1300 | 79792 | 21 | 124256 ms |
| `survey-screen` Screening | expand rows 1301–1400 | 81777 | 25 | 127322 ms |
| `survey-screen` Screening | expand rows 1401–1448 | 47921 | 18 | 78032 ms |
| `survey-screen` Reconciling, stopped on usage limit | expand rows 1–1448 | 174733 | 81 | 6524548 ms |
| `survey-screen` Reconciling, finishing the stopped one | expand rows 1–1448 | 195255 | 79 | 335109 ms |
| `survey-screen` Screening, blind | fringe rows 1–100 | 81346 | 20 | 130693 ms |
| `survey-screen` Screening, blind | fringe rows 101–114 | 34986 | 17 | 53401 ms |
| `survey-screen` Reconciling, blind | fringe rows 1–114 | 57027 | 29 | 83666 ms |

The briefs:

- Orient: the standard header, with the scope "the whole topic, first pass". It handed over the recency window,
    2026-05-15 to 2026-11-15. It asked the agent to write rows and log lines as it went, and to run the check before
    finishing.
- Screening, on both sheets: the standard header, `Scope: rows <a>–<b> of graphs/model-collapse/<sheet>`, "Handed over:
    nothing else", and a reminder to judge in batches. On the fringe sheet, it also said to screen blind.
- First expansion Reconciling: the standard header, the scope rows 1–1448, a note that the fringe sheet does not exist
    yet, and a request to return the line under `Log:`.
- Second expansion Reconciling: as the first. It also handed over that the first agent had stopped, its last words, its
    9 re-judged rows, and the instruction to keep its decisions unless one plainly contradicts the input.
- Fringe Reconciling: the standard header, the scope rows 1–114, the note that the expansion sheet's verdicts are
    precedent and not to be changed, the instruction to reconcile blind, and a request to return the line under `Log:`.

The first Reconcile's duration of about 109 minutes most likely includes time spent waiting on the usage limit.
`UNVERIFIED`: the harness does not say.

## 5. Reading

- `docs/process.md`, lines 1–390: the overview, the order of operations, "When a pass ends", and steps 1 and 2 with their
    subsections. The order of operations requires all of it. Step 1's and step 2's sections were also read so that I
    could check the agents' work against them.
- `docs/dispatch.md`, whole: the index says to read it before any dispatch, and the briefs were needed.
- `docs/gates.md`, whole: the index says to read it before planning a pass. It also gives the form of the `Halts`
    decision.
- `docs/formats.md`, lines 205–314: the retrieval-log lines, for the `Tokens`, `Expansion`, `Reconciliation`, `Fringe`,
    `Pool` and `Halts` forms. Plus a grep of its headings and log-line names. Lines 309–314 are the start of "2.
    Clusters", read only because they fell in the window.
- `docs/tooling.md`, lines 152–301: "Expansion candidates", "Screening sheets", "Guards", "Pool metadata" and "Fringe
    candidates". "Guards" and "Pool metadata" go beyond what my rows strictly needed. I read them to know what the
    screening agents could run, and what `pool.py` prints.
- Survey sections, through `check --print` and Grep on the log lines, and the input. Nothing new was read in the third
    session.
- I did not read git history or `.git/`, and read no file outside this directory. The fringe traceback printed paths
    under `/home/mauricio/miniconda3`, but that was script output, not a read.

## 6. Outside calls

None. I made 0 calls myself to Asta, WebSearch or WebFetch, in any of the three sessions. All retrieval went through the
agents and the `deeper_research` scripts.
