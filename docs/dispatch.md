# Dispatch: the execution model and main-session rules

## Execution model

The two halves of the pipeline run in different contexts. (The three stages of a pass — pool, coreset, output — are
defined in `docs/process.md`.)

**`inputs/` → `surveys/` runs in subagents.** The main session reads the input, plans, runs the scripts, and dispatches.
It writes to the survey only the new survey's empty sections, the empty coreset blocks of step 4, the log lines and Open
work items its rows in the order of operations list, and the lines parallel agents return. Retrieval results stay in the
subagents' contexts and never enter the main session.

- `survey-pass` runs on a capable model and does work whose mistakes leave no trace: orientation, naming the computed
    clusters, selecting roles, dissent searches, verification, checking the output, the coverage-test judgements, and
    probes.
- `survey-screen` runs on the same model and does the screening sheets' judgements for scope. It is `survey-pass`
    without the outside services: no Asta, WebSearch or WebFetch, so that it judges each row from the sheet alone, and
    every agent in parallel ranges from the same evidence.
- `survey-edit` runs on a cheaper model and does mechanical work that `deeper_research/check.py` can catch:
    restructuring tables, moving rows between blocks to match the computed cluster assignment, regenerating the bib.
    Pool metadata is filled by `deeper_research/pool.py`, not by an agent.

**`surveys/` → `outputs/` runs in the main session.** Reading a finished survey and writing the analysis is not
delegated; only the Output check, a second reader, is. The main session also owns cluster review. When step 3 halts for
review, or when the output is presented, it shows the user the `Clusters` table and the viewer, and records their review
in the log. A change the user asks for is dispatched as an incremental pass (`docs/process.md`, "Changing the clusters
after a pass").

## Rules for the main session

- Do not call outside services for a pass, but rather dispatch a subagent. A single call to check connectivity, or to
    verify one row as a subagent's report makes you doubt, is fine. Scripts in deeper_research/ are exempt: their
    results go to files, not into your context.
- Run a pass down the order of operations in `docs/process.md`: it is the checklist. Confirm each row's `done when`
    before starting the next. At each gate row, run `uv run python -m deeper_research.check <topic> --gate G<n>`, and do
    not start the next step until it passes (`docs/gates.md`). To resume a pass in a new session, start from
    `uv run python -m deeper_research.check <topic> --status`.
- Use the repo's scripts and nothing else. Neither you nor a subagent writes programs of its own, saved or inline, or
    files beyond those the order of operations names. A missing tool is a gap to report to the user, not to work around
    (`.claude/agents/survey-pass.md`, "Tools and files").
- Run the scripts of the order of operations yourself, between dispatches, and hand the next subagent the printout it
    needs. A subagent runs only the scripts its own job needs, such as `deeper_research/fulltext.py show` during
    verification. A script that fails after its own retries halts the pass (`H3`), after one rerun if the network
    failed.
- Write the log lines that the `writes` column of the order of operations gives to `main`. That column is the only
    authority on who writes what. `Clustering` is printed by `deeper_research/cluster.py` but written by the naming
    agent, which replaces the computed cluster ids with names. A pass's log entry is written as the pass goes; a line
    may be updated until the pass ends, never after. The one exception is `Gates`, which takes `G5` after `Ended`, since
    `G5` checks `Ended`.
- After every dispatch, follow the "After every dispatch" row. Append the dispatch's tokens to `Tokens`, as the harness
    returns them with the result (`docs/formats.md`, "1. Retrieval log"), so that a halt or a lost session does not lose
    them. If it added pool rows, fetch them first: `uv run python -m deeper_research.pool <topic>` until step 3 is done,
    `uv run python -m deeper_research.assign late <topic>` after it. Paste the `Pool` line the fetch prints. Only then
    run `uv run python -m deeper_research.check <topic>`, while you still know which agent caused any damage. After an
    agent that changed the coreset, run `uv run python -m deeper_research.bib <topic>` first, since the check compares
    the two. Agents dispatched in parallel write the same survey, so run the check once all of them have returned: a
    check run while one is still writing may catch its rows half-written. A failure the agent cannot fix halts the pass
    (`H9`).
- Subagents may run in parallel **only on disjoint sections of the survey**. Cluster blocks partition the Coreset table
    naturally, so parallel verification or selection work splits by cluster. Give each agent at most two clusters,
    paired in the Clusters table's order (the user's decision, 2026-11-25). The pool is a single table, so only one
    agent writes to it at a time. Screening agents may run in parallel on disjoint row ranges of one screening sheet:
    they write only their rows' verdicts, through the sheet's `judge`, which locks the sheet while it writes, and never
    the pool. The log and Open work are shared too: agents running in parallel do not write them, but end their reports
    with the lines meant for them, under `Log:` and `Open work:`, and you write those once all have returned.
- Some work spans clusters and cannot be split: fringe selection, which is judged against the whole coreset; bridges,
    which join two clusters; and the coverage test, which reads the whole output. Run each once, by one agent, after the
    per-cluster work is done.
- Instruct subagents to write each row as they finish it, not to batch all writes to the end. Subagents die — on spend
    limits, on timeouts — and partial work on disk beats complete work lost.
- Any agent may stop before it returns, such as on a usage limit. Give its brief to a new agent, and tell it what the
    stopped one left on disk. That work stands, but a row left incomplete does not: the new agent finishes it. The new
    agent's report covers the whole scope. For work already on disk it reports what the disk shows, and it redoes any
    part that was only to be reported, such as a dissent search. Mark the stopped agent's `Tokens` entry `stopped`
    (`docs/formats.md`, `Tokens`). This holds for every brief (the user's decision, 2026-11-26); Screening and
    Reconciling add what is particular to a sheet.
- Dispatch only the pipeline's agents, `survey-pass`, `survey-screen` and `survey-edit`, for the briefs below and
    `survey-edit`'s jobs. In a pass the runner starts, the guard refuses any other (`docs/tooling.md`, "Guards").
    Waiting on an agent needs no dispatch: its notification arrives by itself.
- A subagent's report that starts with `STOP:` is a halt (`docs/process.md`, "When a pass ends"). Tell the user what
    halted and why, wait for their decision, and record it in the log's `Halts` line.
- Do not take a subagent's report at face value. Check that what it wrote on disk matches what it reports, and run the
    plain check ("After every dispatch"). Where it reports on a paper, check the row against the report: reports have
    overstated what a paper showed. When writing the output, check each claim against the rows it cites and their
    evidence files (`docs/process.md`, step 6).

## Briefs

A brief is what you hand a `survey-pass` agent, or for "Screening" and "Reconciling" a `survey-screen` agent, for one
job, and what it hands back. Each dispatch prompt gives:

```text
Topic: <topic>. Job: <brief name> (docs/dispatch.md, "Briefs"), step <n> of the pass of YYYY-MM-DD.
Scope: <the clusters, rows or candidates this agent owns>.
Handed over: <the printouts listed below, verbatim>.
```

A brief does not restate the method. Hand over printouts and file paths, never the contents of a file in
`graphs/<topic>/` (`docs/formats.md`, its last section). Every report follows the agent's own definition in
`.claude/agents/`: what was done, what was added or changed, the judgement calls, and `STOP: <id> — <the reason>` as its
first line if the job halted.

### What each agent reads

The agent reads its own brief below, and then only the spec sections the brief lists under `Read`, by their headings.
Every agent also reads `docs/process.md`, "When a pass ends", for the halts. `CLAUDE.md` and the agent's own
instructions are loaded for it. The rest of the spec is rationale or main-session procedure, and costs reading without
changing what the agent does. If a listed section points elsewhere for something the job needs, follow that pointer.
Read the survey itself one section at a time, with `uv run python -m deeper_research.check <topic> --print <section>`,
or `--print Coreset:<cluster id>` for one block, never whole: it is mostly its Pool table.

### The briefs

- **Preflight** (step 0). Hand over: the printout of `deeper_research/preflight.py`. The agent makes one cheap call each
    to `snippet_search`, `search_papers_by_relevance`, `get_paper`, `get_citations` and WebSearch, and writes the whole
    `Preflight` line: its own five checks, then the script's half as printed. Returns: ok, or `STOP: H1`.
    - Read: `docs/external_services.md`, "Preflight"; `docs/formats.md`, "1. Retrieval log".
- **Orient** (step 1). Hand over: the recency window, which is the time since the last pass, or six months on a first
    pass; on a later pass, the previous `Orientation` line. The agent runs WebSearch, and the recency queries through
    Asta with its date filter, screens each candidate for scope, resolves the in-scope ones to their IDs, asking Asta
    for `externalIds`, adds them with `deeper_research/assign.py add`, and records the rest with
    `deeper_research/assign.py reject`. It adds the seed papers the input names. Its themes are step 2's search queries,
    each searched as an exact phrase, so they are written as papers write them, and include every other name the input
    gives the topic. Writes: Pool rows; rejections; `Orientation`, with the themes, the seeds and the frontier
    candidates; `Recency window`; `Errored queries`, `none` if none; Open work: papers that could not enter the pool.
    Returns: why it stopped, and the candidates it was unsure about.
    - Read: `docs/process.md`, "Step 1: orient" and "Screening for scope"; `docs/external_services.md`, "WebSearch and
        WebFetch", "Tools, and when to use each" and "Rate limits and errors"; `docs/formats.md`, "Paper IDs", "1.
        Retrieval log" and "5. Open work"; `docs/tooling.md`, "Pool table".
- **Screening** (step 2, and every targeted expansion), by `survey-screen`. One agent per block of at most 100 rows, run
    in parallel; the blocks partition the rows to screen, so that no row has two owners. Give the scope as
    `Scope: rows <a>–<b> of graphs/<topic>/expand-screen.md` (or `fringe-screen.md`): the range of row numbers (`#`)
    this agent owns, and its sheet. A guard reads that line, and sends the agent back to work if it tries to stop with a
    row of its range unjudged (`docs/tooling.md`, "Guards"). Hand over: nothing else. The agent reads the input's
    `Topic` and `Clustering` sections, which it screens against, then judges each row in its range in or out of scope
    from its title and abstract on the sheet, and nothing else: its tools allow no lookup. It records the verdicts with
    the sheet's own `judge`, `deeper_research/expand.py judge` or `deeper_research/fringe.py judge`, in batches as it
    goes. It resolves every `maybe` before it finishes, and touches no row outside its range. On the fringe sheet it
    screens blind: it does not look up a paper's route, year or citations, which would unblind it. Writes: the
    `in scope` and `reason` cells of its rows. Returns: the rows it was unsure about, and that every row in its range is
    judged, which it confirms by reading them again: `judge`'s count of unjudged rows covers the whole sheet.
    - Read: `docs/process.md`, "Screening for scope"; `docs/tooling.md`, "Screening sheets".
    - A block whose agent stopped (see "Rules for the main session"): the new agent's `Scope:` is the rows of the block
        still unjudged, from the sheet's `verdicts` printout. The Reconcile sees the rows already judged with the rest.
    - Re-judging a pool paper's `no` (the `add-expand` row): the same brief, for the one row, its scope that row alone.
        Hand over: the pool row the candidate is a record of, by ID and title. If the agent keeps the `no`, the pass halts
        (`H12`).
- **Reconciling** (step 2, and every targeted expansion), by `survey-screen`, once per sheet and round, after every
    Screening agent of the round has returned. Give the scope as for Screening: the rows of this round. The agent prints
    the sheet's verdicts with `deeper_research/expand.py verdicts` or `deeper_research/fringe.py verdicts`, and the
    other sheet's too once both exist, groups the rows that turn on the same scope question, decides each group judged
    both ways once, on either sheet, and re-judges the rows of its range that disagree with the decision, through the
    sheet's `judge`. On the fringe sheet it is blind, as Screening is. Writes: the verdicts it changes. Returns: the
    `Reconciliation` line, under `Log:`.
    - Read: `docs/process.md`, "Screening for scope" and "Reconciling the verdicts"; `docs/tooling.md`, "Screening
        sheets"; `docs/formats.md`, "1. Retrieval log", the `Reconciliation` line.
    - A Reconcile that stopped (see "Rules for the main session"): the rows it re-judged show by their reasons, which
        state the group's question. The new agent counts those groups and rows in its `Reconciliation` line.
- **Naming** (step 3). Hand over: the printout of `deeper_research/cluster.py`, which has the diagnostics, the notes and
    the `Clustering` line; the regions a targeted expansion covered, by paper ID or theme, and whether each is still
    thin; on a later pass, or after a rerun, the printout of `deeper_research/assign.py remap`. The agent reads
    `naming-sheet.md` and the input, and names, defines and rates every computed cluster that has no name; for each
    `high` cluster, the definition's second sentence states its central claim. After a recluster, it also settles every
    cluster `remap` did not match: renamed or retired (`docs/process.md`, "Late papers"). Writes: Clusters rows, with
    `computed` ids; `Clustering`, with the Clusters table's ids; `Clustering rationale`; `Clusters`. Returns: the
    ratings it was unsure about, and any `expect` theme with no cluster, for a targeted expansion. Halts: `H6`; `H7`
    only if a targeted expansion for that theme has already run.
    - Read: `docs/process.md`, "Step 3: cluster", "Recording it" and "When stability fails", on a later pass "Matching
        clusters across passes", and after a recluster "Late papers"; `docs/formats.md`, "2. Clusters" and "1. Retrieval
        log".
- **Selection** (step 4), one agent per block of at most two clusters, in parallel; and in step 5, for a cluster with an
    uncheckable row other than `fringe`, a `dissent` selection error, a wrong clause, or a row the user took out of
    scope (`H12`). Hand over: the block's cluster ids and their alignment, and the lines of the
    `deeper_research/check.py` printout for those clusters (pool size, roles filled, in-degree leaders); the frontier
    candidates of the `Orientation` line, pasted; the input's seeds in the block's clusters, from the `Orientation`
    line, which each join the coreset, in a role only where its test picks them, else as an extra `frontier` ("Sizing");
    the log's `Dimensions` line; the input's `exclude` lines; in step 5, the rows whose roles it is to fill, with why,
    or the wrong clause and its quote, instead; in step 7's Revise, each paper the coverage round counted, with what it
    changed and its proposed role, together with all of the above but the frontier candidates and the seeds, which step
    4 has placed. Its `Tokens` entry in step 5, 6 or 7 names the step and the paper, such as
    `Selection <cluster id> Revise 1 <id>`. The agent fills anchor, frontier and dissent per "Sizing"
    (`docs/process.md`, step 4), one anchor per cluster, and the extra frontier or bridge for a `high` cluster whose
    `Sub-clusters at the next finer level` line on `naming-sheet.md` ends `(internally divided)`; without that mark, the
    cluster is not divided. A dissent row's `selected because` quotes the claim that contradicts the cluster's central
    claim; for a partial dissent, it also says which part it contradicts and what it leaves standing. The agent drafts
    every cell, dimensions included, from the abstract. Where the abstract does not settle a cell, it may draft from
    Asta snippets of the paper. Every draft row has `source` `abstract`, and verification re-derives its cells from the
    full text. A dimension value applies only where its definition fits; otherwise the cell is `n/a`. On a later pass,
    it keeps every verified row that still fills a role, and demotes the rest. In step 5, it looks for another paper to
    take the uncheckable row's or the selection error's role, preferring one with an arXiv ID (its ID is one, or
    `jq '.papers["<id>"].arxiv' graphs/<topic>/pool.json` gives one), since those are the papers whose full text can
    most surely be fetched; the main session's next batch fetch settles it. It demotes the old row if it finds one. A
    `dissent` selection error marked `(unsure: ...)` it first judges by the dissent test, and keeps the row if it
    passes, saying so in its `Dissent searches` entry (`docs/process.md`, step 5). A confirmed `dissent` selection
    error's row it demotes either way, and if it finds no paper, no other `dissent` row is left in the cluster and its
    alignment requires one, it returns the role under `Empty roles`. In Revise, it never demotes a paper the coverage
    round counted: one found not to dissent takes the role step 7's list would give it other than `dissent`, `frontier`
    at the least. For a wrong clause, it rewrites that clause of the row's `selected because` in one line, to agree with
    the quote, and demotes nothing (`docs/process.md`, step 5). At any step, it passes over a paper the input's
    `exclude` covers. Writes: Coreset rows, in its blocks only. Returns, under `Log:`, its parts of `Dissent searches`
    and `Demotions`, and a corrected clause as a `Corrections to existing rows` entry, and under `Open work:`, its empty
    roles and its new rows, for `Rows needing verification`; and, under `For the pool:`, dissent papers it found outside
    the pool, which the main session adds and assigns before dispatching Selection again for their cluster, or, for one
    with no abstract, records under Open work's `Papers that could not enter the pool`, and under `Empty roles` if the
    search found no other dissent.
    - Read: `docs/process.md`, "Step 4: select" and "Sizing", on a later pass "Rules for re-runs", and in Revise "Step 7:
        the coverage test"; `docs/formats.md`, "3. Coreset", "1. Retrieval log" and "5. Open work";
        `docs/external_services.md`, "Tools, and when to use each" and "Rate limits and errors".
- **Bridges** (step 4), once, after selection, and only if `deeper_research/check.py` notes a pair of clusters that
    trade papers without a bridge. Hand over: those pairs; the log's `Dimensions` line. Writes: `bridge:` rows; Open
    work: their `Rows needing verification`, and an `Empty roles` entry for a pair left without a bridge. Returns: pairs
    left without a bridge, and why.
    - Read: `docs/process.md`, "Step 4: select" and "Sizing"; `docs/formats.md`, "3. Coreset" and "5. Open work";
        `docs/external_services.md`, "Tools, and when to use each".
- **Fringe selection** (step 4), once, last. Hand over: the path of `fringe-sheet.md`, rewritten after selection; the
    log's `Dimensions` line. The agent reads the abstracts through Asta (`get_paper_batch`) and the coreset rows, and
    keeps five to ten papers that each carry an idea no other row has. Writes: `fringe` rows, in the block of each
    paper's computed cluster; Open work: their `Rows needing verification`. Returns: the near misses.
    - Read: `docs/process.md`, "Step 4: select" and "The fringe score"; `docs/formats.md`, "3. Coreset" and "5. Open
        work"; `docs/external_services.md`, "Tools, and when to use each".
- **Verification** (step 5), one agent per at most four rows, in parallel: the rows of a block of at most two clusters,
    split into as many agents as it needs, each taking whole rows of one block, in table order. Why four: agents
    verifying twelve rows each spent half the tokens per row of agents verifying three or four, and dropped the
    conditions papers' claims hold under (the user's decision, 2026-12-02, after the audit's finding `E124`). Its
    `Tokens` entry names its block and its rows' place, such as `Verification c1+c2 rows 5-8`. Hand over: the block's
    cluster ids, and which rows: the four or fewer it takes of all, or of only those still `abstract` (at step 5's
    replacements, the new rows only; in step 7's Revise, the new rows and any row still `abstract` whose full text the
    fetch now finds); the papers the batch fetch could not fetch; for a PDF-sourced paper whose reference list the fetch
    left in the text, the list's line range, from which the agent quotes nothing (`docs/tooling.md`, "Full text"); the
    log's `Dimensions` line; the input's `exclude` lines. The agent follows `docs/verification.md`, reading the fetched
    full texts through `deeper_research/fulltext.py show`, and listing each paper's tables with `--tables` before
    writing its `datasets / models`; it does not fetch. Before writing each cell, it rereads the quotes recorded for it,
    and carries every condition they put on a claim into the cell (`docs/verification.md`, "A condition in the evidence
    travels into the cell"). Writes: the rows' cells and `source`, and each row's evidence file. Returns, under `Log:`,
    its `Corrections to existing rows`, and under `Open work:`, its rows still needing verification, with why, and its
    `Selection errors`. The main session offers the uncheckable rows' roles to Selection and settles the selection
    errors (`docs/process.md`, step 5).
    - Read: `docs/verification.md`, "Verification"; `docs/tooling.md`, "Full text"; `docs/formats.md`, "3. Coreset", "1.
        Retrieval log" and "5. Open work"; `docs/external_services.md`, "Tools, and when to use each".
- **Condition check** (step 5), once all the Verification agents of the step have returned, one agent per block of at
    most two clusters, in parallel. Its `Tokens` entry names its block, such as `Condition check c1+c2`. Hand over: the
    block's cluster ids; the rows the Verification agents just verified or corrected, not the uncheckable ones; and, of
    those, the rows whose `source` was already `full-text` before (corrected rows, or rows re-verified on a later pass).
    For each row, the agent reads the row's cells and its evidence file, `graphs/<topic>/evidence/<id>.md`, and not the
    full text. It checks four cells, `method summary`, `datasets / models`, `metric` and `result`, and
    `selected because` outside any quoted claim, which is never edited; never a dimension or `method name`. For each, it
    finds every condition the full-text quotes recorded for that cell put on a claim the cell states: a regime or
    assumption, a threshold, a probability, a "can" or "may", a restriction to some data. Where the cell states the
    claim without it, or more strongly than the quote, it adds the condition, in the quote's words without quotation
    marks, and changes nothing else; never a literal `|`, which would split the table row. It adds no claim, and no
    condition that only an `abstract`-sourced quote carries. It also reads `method summary`, `datasets / models`,
    `metric` and `result`, not `selected because`, against all the row's full-text quotes, whichever cells they are
    recorded for. Where a quote says the opposite of what the cell states about the same setting, such as which data a
    run was trained on, a model's size or a number, it rewrites that part of the cell to agree with the quote, without
    quotation marks, and changes nothing else; it adds that cell to the quote's evidence bullet. A quote about another
    setting, an ablation or a subset is not a contradiction, and a setup section naming fewer models or datasets than
    the cell lists is not one either (`docs/verification.md`, `datasets / models`). The user's decision, 2026-12-03,
    after the audit's finding `E133`, a cell that said what its own evidence denied. It reads `selected because`,
    outside its quoted claim, against the same quotes. A clause there that a quote contradicts, on a row that still
    fills its role, it does not rewrite: it returns it as a `Selection errors` item marked `(wrong clause: <the clause>)`,
    with the quote, for Selection to correct (the user's decision, 2026-12-11, after the audit's finding `E163`). On a
    row verified for the first time, its edits are part of the verification. On a row already `full-text` before, each
    edit is a correction (`docs/verification.md`, "Outcomes"). Writes: the cells it changes, and the evidence bullets it
    adds a cell to. Returns: per row, each condition added and each contradiction fixed, with its cell and the evidence
    bullet it rests on, by its cells and section, or `none`; under `Open work:`, its `Unbacked phrases`: a number, a
    named setting, model or dataset, or a comparison, in `method summary`, `datasets / models`, `metric` or `result`,
    that no full-text quote of the row supports, nor an `abstract` one for a number marked `[abstract-only]`, which it
    leaves in place, and none already listed, and its wrong clauses, under `Selection errors`; and under `Log:`, its
    `Corrections to   existing rows`.
    - Read: `docs/verification.md`, "Recording the evidence", "Outcomes" and its `datasets / models` bullet;
        `docs/formats.md`, "3. Coreset" and "5. Open work".
- **Output check** (step 6), once for each writing of the output: after step 6, and after each Revise. Its `Tokens`
    entry is `Output check`, or `Output check round <R>` after Revise. Hand over: the output's path, and Open work's
    `Unbacked phrases`, if any. The agent reads `outputs/<topic>.md`, the coreset and the log
    (`deeper_research/check.py <topic> --print Coreset` and `--print "Retrieval log"`), the plain check's printout, for
    the counts the legend may take from it, and the evidence files of the rows each sentence cites,
    `graphs/<topic>/evidence/<id>.md`, reading a full text only where a row and its evidence leave a sentence undecided.
    It edits nothing. It returns each problem with one verdict:
    - `overstated` or `contradicted` — a sentence stronger than its cited rows, or against them; `contradicted` also for a
        sentence that places a cited row in a cluster other than the one whose `Coreset` section holds it (a `bridge:<id>`
        row belongs to both);
    - `unbacked` — a sentence the row's cell says, but no evidence quote of the row bears out, or that rests on an
        `Unbacked phrases` item;
    - `uncited` — a sentence about a specific paper or its result that cites no ID; a synthesis across a cluster that
        names no paper is not one;
    - `unmarked` — a claim resting on an `abstract` row without the `[abstract-only]` marker;
    - `uncounted` — a count in the legend that neither a log line nor the check's printout holds;
    - `absence` — a claim that work does not exist; "not represented in the coreset" is allowed. Returns: per problem, the
        clause at issue and the row's words that show it, a few words each, with the ID and its cell or evidence line,
        quoted so the main session can find them, an exception to `survey-pass`'s rule against returning content; or
        `none`.
    - Read: `docs/formats.md`, "`outputs/<topic>.md`" and "1. Retrieval log"; `docs/verification.md`, "Recording the
        evidence"; `docs/process.md`, "Step 6: write the output".
- **Coverage test** (step 7), once per round. Hand over: the round's number; the path of `coverage-<R>.md`, which
    `deeper_research/coverage.py draw` has written; the pass's `Recency window`, which the fresh query extends to today.
    The agent runs the recency query through Asta, with its date filter, asking for `externalIds` so that each result
    resolves to its canonical ID (`docs/formats.md`, "Paper IDs"), and records it with
    `deeper_research/coverage.py   query`, whatever it found. Taking the results in rank order until five candidates are
    on the sheet, it skips one already a coreset row, a pool paper, on an earlier sheet or in `rejected.md`; records one
    out of scope with `deeper_research/assign.py reject`; adds one in scope to the pool with
    `deeper_research/assign.py add`; and notes one that cannot enter the pool under Open work's
    `Papers that could not enter the pool` (`docs/process.md`, step 7). It adds the five or fewer pool-entered candidates
    to the sheet with `deeper_research/coverage.py judge --recency`, each with its title, and judges every candidate
    against the output with `deeper_research/coverage.py judge` (drawn candidates are pool papers already). Writes: the
    sheet's verdicts, recency rows and query; Pool rows; rejections, in `rejected.md`; Open work:
    `Papers that could not enter the pool`; `Coverage test`, pasted as `deeper_research/coverage.py line` prints it.
    Returns: each proposed new cluster, with its region, for a targeted expansion; the bound the line's printout gives.
    - Read: `docs/process.md`, "Step 7: the coverage test", "Screening for scope" and "Late papers"; `docs/formats.md`,
        "`Coreset Spec`", "Paper IDs", "1. Retrieval log", "5. Open work" and "The coverage sheet";
        `docs/external_services.md`, "Tools, and when to use each" and "Rate limits and errors"; `docs/tooling.md`, "Pool
        table" and "Coverage".
- **Re-verification** (step 7), once, by a fresh agent. Hand over: the path of `reverify.md`, which
    `deeper_research/audit.py reverify` has written; the log's `Dimensions` line. Nothing else: not the survey, the rows
    or their evidence, which would unblind it. The agent reads each sampled paper's full text through
    `deeper_research/fulltext.py show`, as verification does, and fills every cell from it with
    `deeper_research/audit.py fill`, writing `n/a` where the column's definition allows. It never opens `surveys/`,
    `outputs/` or `graphs/<topic>/evidence/`. Writes: the cells of `reverify.md`. Returns: the cells it was unsure
    about.
    - Read: `docs/process.md`, "Auditing the judgements"; `docs/formats.md`, "3. Coreset"; `docs/verification.md`,
        `What "verify" means`; `docs/tooling.md`, "Full text" and "Judgement audits".
- **Judgement audit** (step 7), once, by an agent that wrote neither the rows nor the output. Hand over: the paths of
    `reverify-compare.md` and `faithfulness.md`. The agent judges every row of both sheets by the rubric, from the
    sheets alone, and records the verdicts with `deeper_research/audit.py judge`. Writes: the verdicts;
    `Judgement audit`, as `deeper_research/audit.py line` prints it. Returns: each `differ` and `unsupported`, for the
    main session to report to the user.
    - Read: `docs/process.md`, "Auditing the judgements"; `docs/formats.md`, "1. Retrieval log"; `docs/tooling.md`,
        "Judgement audits".
- **Probe** (on request). Hand over: the question, and the coreset rows closest to it. The agent follows
    `docs/verification.md` ("Probes") and adds each paper it finds with `deeper_research/assign.py add`; they are late
    papers. Writes: `Probes`. Returns: found, with IDs, or survived a refutation attempt.
    - Read: `docs/verification.md`, "Probes"; `docs/external_services.md`, "Asta" and "WebSearch and WebFetch";
        `docs/formats.md`, "1. Retrieval log"; `docs/tooling.md`, "Pool table".

A `survey-edit` job gets the exact change to make, and the `deeper_research/check.py` failure it is to fix, if any.
