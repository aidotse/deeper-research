# Tooling

The scripts in `deeper_research/`. Each is a module of the `deeper_research` package and runs as
`uv run python -m deeper_research.<module>`; the docs name a module by its file, as `deeper_research/<module>.py`. The
outside services some of them call, and the rules for calling them, are in `docs/external_services.md`. They are listed
in the order a pass uses them, after two that apply throughout: the paper IDs every tool keys on, and the consistency
check. A script that takes arguments exits 2 on a usage error. A script that needs a file an earlier step writes, and
finds it missing, says which command to run first, rather than failing with a traceback.

The files they write in `graphs/<topic>/`, with who reads each, are listed in `docs/formats.md` ("`graphs/<topic>/`").
**Never Read a JSON file there, or `graph.html`, whole**: `pool.json` alone is about 400k tokens. Use the script's
printout, the sheets, or `jq` for one field.

## Paper IDs

Every tool keys on the canonical paper ID of `docs/formats.md` ("Paper IDs"): the arXiv ID, or `CorpusId:<n>` for a
paper without one. The patterns are defined once, in `deeper_research/check.py` (`ARXIV_ID`, `PAPER_ID`, `LINK`), and
imported everywhere.

## Consistency check

`uv run python -m deeper_research.check <topic> [--gate G<n>] [--status]` checks a topic's artifacts. Run it after every
dispatch, after every script that writes to the survey, and at each gate row of the checklist. It exits 1 on failure and
2 on a usage error; a failure the responsible agent cannot fix halts the pass (`H9` in `docs/process.md`, "When a pass
ends"). It runs two kinds of check.

**Integrity**: whatever exists must be well formed, at every moment.

- the input's format, as `deeper_research/inputs.py` reads it, including the `Coreset Spec` targets;
- the survey's five sections, in order;
- Clusters: ids unique and kebab-case, alignments valid, and every row with a `computed` id; and, if it has rows, a
    `graphs/<topic>/clusters.json` to name;
- Pool: the required columns, a paper link per row, unique IDs, and only known clusters; no paper listed twice, under
    two IDs or as two records with the same title; and no `CorpusId` row for a paper that has an arXiv ID;
- once `clusters.json` and the Clusters table exist: every computed cluster named exactly once, and every pool paper's
    `cluster` equal to its computed cluster. An empty cell is a late paper awaiting assignment, or, if `clusters.json`
    already assigns the paper, a cell `deeper_research/assign.py clusters` has yet to write. A new clustering not yet
    remapped fails until `deeper_research/assign.py remap` runs; this applies only once the Clusters table has names, so
    never to the first clustering of a first pass;
- once the Coreset has rows: one row per unique paper ID, the required columns, `source` last and either `full-text` or
    `abstract` (`snippet` only in a legacy survey), and one column count throughout; dimension values within the sets
    the input declares; blocks headed by known cluster ids, in the Clusters table's order; valid roles, and every
    `bridge:` target a known cluster other than the row's own; at most one `anchor` row per cluster; every coreset paper
    in the pool, and in the block of the cluster it was computed into; coreset and bib holding the same IDs;
- once the output exists: every paper ID it cites in the coreset; every citation of an `abstract`-sourced paper followed
    directly by `[abstract-only]`, with only whitespace, bold markers and punctuation between them, and no other ID,
    and, if the output cites any such paper, a legend before its first `##` section; in the coreset layout, no marker
    after the legend that follows no cited ID; a section per target, then `Questions` and `Reading` (`docs/formats.md`).

**Gates**: what each step must have left behind, from `G0` (ready) to `G5` (pass ended). They are described in
`docs/gates.md`, and coded in `deeper_research/gates.py`, one function per requirement. The check works out which gates
the pass has reached from the log's `Gates` line and from evidence in the files; `--gate G<n>` also requires every gate
up to `G<n>`, and says the gate passed only when nothing at all fails. `--status` prints every gate with its open
requirements, and both run on a survey whose pass has no log entry yet. When the input declares no dimensions, the check
reads the proposed ones from the current entry's `Dimensions` line, and checks against them as if declared. Against the
last commit, it also checks that earlier log entries are intact, that no pool paper, coreset row or `source` level was
lost without a record, and that no verified row was edited without a logged correction. Gates apply to surveys in the
coreset layout only.

It also prints, without failing:

- the number of coreset rows, and per cluster: pool size, coreset rows by role, missing roles, and in-degree leaders
    within the pool;
- where a cluster's anchor is not its in-degree leader within the pool. That can be deliberate, but it should be;
- pool papers that may be one work twice under different titles: a `CorpusId` record without an arXiv ID that shares at
    least two authors (or the only one) with an arXiv pool paper, and whose SPECTER2 embedding is at least 0.95 similar
    to it, a first guess from the `model-collapse` pool; an author ID on more than 100 pool papers, such as an
    affiliation Semantic Scholar parsed as an author, does not count. The note comes with the `assign.py merge` command
    to run if the main session judges it a later version (`docs/formats.md`, "Paper IDs"); records fetched before author
    IDs were kept are counted in a note of their own, naming `pool.py`, which fetches them;
- coreset columns that are not declared dimensions;
- the `source` tally, the share of `abstract`-sourced rows against `H10`'s 20%, and which `abstract`-sourced papers the
    output cites;
- how many coreset papers, and how many pool papers, have an arXiv ID: the papers whose full text can most surely be
    fetched;
- phrases in the output that claim absence, which only a probe supports;
- requirements the user has waived, a halt still pending, and an input changed since the last commit;
- pool papers not yet fetched, and late papers awaiting assignment, with the command that processes them;
- clusters that trade papers without a bridge yet, as soon as there are Coreset rows, so that the Bridges row runs
    before fringe selection;
- full-text quotes it could not check because the full text is not fetched: a note in the plain check, a failure under
    `--gate G4` or later;
- papers both rejected and in the pool, since one of the two judgements is wrong.

Surveys written before the coreset structure (no Clusters section) get only the integrity checks that apply to them.

`uv run python -m deeper_research.check <topic> --print <section>` prints one section of the survey and checks nothing:
`Retrieval log`, `Clusters`, `Coreset`, `Pool` or `Open work`, in any case and with dashes for spaces, or one cluster's
block, as `--print Coreset:<cluster id>`. It heads the text with the line numbers it spans, so that an agent can Read on
or Edit from there. A survey is mostly its Pool table, so this is how to read the rest of it. An unknown section or
block is a usage error, and the message lists the ones there are.

## Preflight

`uv run python -m deeper_research.preflight` runs the preflight checks that need no agent: the Graph API, with the
Semantic Scholar key, which it requires, the arXiv HTML pages, `uv`, and the Asta key. It prints their part of the log's
`Preflight` line, and exits 1 on any failure, which halts the pass (`H1`). It also tries the arXiv API, and notes a
failure there without failing: only `deeper_research/bib.py` uses the API, and it falls back to the abstract pages. The
Asta tools and WebSearch are checked by the agent (`docs/external_services.md`, "Preflight").

## Input

`uv run python -m deeper_research.inputs <topic>` prints what the tools read from `inputs/<topic>.md`: the declared
dimensions with their allowed values, the `Clustering` steering, and the coreset's targets from `Coreset Spec`. It fails
on anything it cannot read, such as an unknown or repeated section, an empty `Topic` or an unknown `Clustering` value,
so a typo cannot silently drop a request; the full list is in `docs/formats.md` ("Rules the parser applies").
`deeper_research/check.py`, `deeper_research/graph.py` and `deeper_research/cluster.py` read the input through it. The
format is in `docs/formats.md`.

## Pool table

`deeper_research/assign.py` writes papers and their clusters into the Pool table, so that nothing in it is written by
hand:

- `uv run python -m deeper_research.assign add <topic> <paper-id> ...` adds papers by arXiv ID or `CorpusId`, each a
    title linked by its ID, with the other cells empty. It refuses a `CorpusId` whose paper has an arXiv ID, and lists
    for Open work a paper Semantic Scholar does not know or that has no SPECTER2 embedding, which clustering needs. It
    warns on a paper already in `rejected.md`, naming the rejection. Its last line names the next step:
    `deeper_research/pool.py` before step 3, or `deeper_research/assign.py late` after it, for the main session to run,
    pasting the `Pool` line it prints.
- `uv run python -m deeper_research.assign add-expand <topic>` acts on the expansion screening sheet, for this pass's
    candidates only: an earlier pass's verdicts were acted on then. It refuses while any of them has no row on the
    sheet, or no `yes` or `no` with a reason of at least two words, and while the sheet has a row `expand.json` does not
    know. Each `yes` goes through `add`, with its refusals; one already in the pool, by ID or by title, is skipped, and
    one with neither an arXiv ID nor a `CorpusId` is listed for Open work. Each `no` is recorded in `rejected.md` with
    its reason, as `reject` would. A `no` for a pool paper is not recorded but reported, since one of the two judgements
    is wrong: re-judge the row, or ask the user (`H12`). It counts every other `no` it does not record, by cause:
    already in `rejected.md`, another row of a paper it just recorded, or no ID. It ends by printing the log's
    `Expansion` line, to paste in place of any earlier one of the pass.
- `uv run python -m deeper_research.assign add-fringe <topic>` adds the candidates marked `yes` on the fringe screening
    sheet, and prints the log's `Fringe` line. It refuses while any candidate is unjudged: with no row on the sheet,
    marked neither `yes` nor `no` (a `maybe` included), or with a reason under two words. It uses the same test as `G1`.
    It also refuses a row `fringe.json` does not know.
- `uv run python -m deeper_research.assign clusters <topic>` writes each pool paper's computed cluster into the
    `cluster` column, under the name the Clusters table's `computed` column gives it.
- `uv run python -m deeper_research.assign late <topic>` processes the late papers as one batch: it runs
    `deeper_research/pool.py` in full, which fetches their data and prints its own `Pool` line, assigns each to the
    cluster its `k` nearest clustered papers favour, each voting with its similarity, records the assignment in
    `clusters.json` (`late`), writes the column, and prints the log's `Late papers` line. A paper removed since the
    clustering gives no vote. If late papers, with the papers removed since, would exceed 10% of the pool, it assigns
    nothing, prints `RECLUSTER:` with the count and the exact share, and exits 3: recluster instead.
- `uv run python -m deeper_research.assign reject <topic> <paper-id> <reason>` records a candidate judged out of scope
    in `graphs/<topic>/rejected.md`, with the date and the reason, so that the judgement can be reviewed
    (`docs/gates.md`). Without a paper ID, it reads one `<paper-id><TAB><reason>` per line from stdin, and records them
    all, or none if any line is wrong. It refuses a paper already in the pool: leaving the pool needs the user's
    permission (`H12`), and `remove` then does it. It also refuses another record of a pool paper, such as its venue
    version, found by a shared arXiv or corpus ID or by a near-identical title: that paper is in scope, and is left out
    instead (`docs/formats.md`, "Paper IDs"). For this it fetches each paper's record from Semantic Scholar, and names
    the paper in its row by the title it finds there.
- `uv run python -m deeper_research.assign remove <topic> <paper-id> <the user's reason>` takes a pool paper out once
    the user has agreed (`H12`). It deletes its Pool row and any Coreset row with its bib entry; records it in
    `rejected.md`, the reason beginning "removed from the pool by the user's decision (H12)"; re-judges `no` its `yes`
    rows on the screening sheets, matched by ID or title, and those of any record merged into it, printing the new
    `Expansion` line or the `Fringe` line's count; names any coverage sheet that lists it; records the removal in
    `clusters.json`, where it counts toward the recluster threshold as a late paper does, printing `RECLUSTER:` above
    10%; and runs `deeper_research/pool.py` offline, fetching and backfilling nothing, to refresh `cites` and print the
    `Pool` line. For each Coreset row it deletes, it prints a `Demotions` line. It reminds the main session to name the
    paper in the `Halts` entry, which the history check reads. The evidence file stays, as the record.
- `uv run python -m deeper_research.assign merge <topic> <kept id> <other id>` merges a second record of a pool paper
    into it (`docs/formats.md`, "Paper IDs"). It keeps the arXiv record, refusing to keep a `CorpusId` over an arXiv ID,
    and refuses while the other record is a Coreset row. It deletes the other's Pool row, records it in `rejected.md` as
    "merged into <kept id>", and in `clusters.json` as a removal, counted as `remove` counts one; and records the
    other's Semantic Scholar ID in `pool.json`'s `aliases`, so that a pool paper citing either record cites the kept
    one; then refreshes `cites`, and prints the `Corrections to existing rows` and `Pool` lines, with how many pool
    papers' citations moved. It refuses, before changing anything, while either record is missing from `pool.json`. The
    G1 gate reads a merged record's screening rows, seeds and frontier candidates as the kept paper.
- `uv run python -m deeper_research.assign remap <topic>` runs after a recluster. It moves each name to the new cluster
    it matched, clears the ones that did not match, and lists the new clusters to name. Until it has run, `clusters`
    refuses, so old names cannot land on new clusters.

See `docs/process.md`, step 3 and "Late papers". On `reasoning-legacy`, 15 papers were held out of a clustering and then
assigned by the nearest-cluster rule: 13 went to the cluster the full clustering chose for them. One of the two misses,
`2402.03300`, was the top paper of its cluster in the full clustering, so a late paper's cluster is a good guess, not a
certainty.

## Expansion candidates

`uv run python -m deeper_research.expand collect <topic>` runs step 2's traversals and searches by script, at no model
cost. It reads the seeds, the frontier candidates and the themes from the latest pass's `Orientation` line. From the
Graph API's batch endpoint, up to 500 papers a call, it takes the reference and citer lists of every seed and frontier
candidate. A list shorter than the paper's own count is paged from the paper's references or citations endpoint instead,
up to that endpoint's limit of about 10,000, where the traversal is marked `capped`. Then it runs one search per theme
on the bulk search endpoint: the theme as an exact phrase in a paper's title or abstract, stemmed, so that "model
collapse" also matches "modeling collapse", keeping the 50 most-cited matches, and recording how many papers matched in
all. Last, it fetches the title, abstract, `tldr` and IDs of every candidate left, in batches. A record that carries
arXiv's DOI, `10.48550/arXiv.<id>`, has that arXiv ID, though Semantic Scholar lists none (`check.arxiv_of`).

It does not put on the sheet a candidate already in the pool, by ID or by title; one in `rejected.md`, by ID or by
title; one already on the sheet, by ID or by title; a second record of another new candidate, by ID or by title, keeping
the one with an arXiv ID; one Semantic Scholar does not know; and one with nothing to screen from (`no abstract`). An
abstract with no letter, such as the `,` Semantic Scholar gives for some papers, counts as none; so does a stub of fewer
than five words and 40 characters, such as its `and` (`screen.stub`); and so does one that opens with a reference list
(`screen.citation_list`: an opening `[1]`, or an author in citation form, `Surname, I.,`, with three in the first 400
characters). A kept record with no abstract takes, in this order: another record's abstract; the abstract of its arXiv
record, fetched by `ARXIV:<id>`, which is often another record than the one collected; or, failing both, Semantic
Scholar's `tldr`, a one-line summary written by its model, labelled as such on the sheet (see "Screening sheets"). With
none of them, it is `no abstract`. These are collection outcomes, not judgements: `already in the pool` means the pool
holds the paper, not that it was dropped (`docs/formats.md`, "1. Retrieval log", `Expansion`). Titles match when they
name one paper by `check.same_title`: the same once spaces are dropped, or, at four words or more, the same first word
and a character-level similarity of at least 0.93, which allows a venue version's changed word. A version renamed by
more than that is not caught. It records every source's full result, and what it did not put on the sheet and why, in
`graphs/<topic>/expand.json`, one round per collection. It appends the rest to the screening sheet
`graphs/<topic>/expand-screen.md`, one numbered row each (see "Screening sheets"). The sheet only grows: a row keeps its
number and its verdict. A row from an earlier pass is left as it is: `collect` does not offer it again, and this pass's
`add-expand` does not act on it. Whether a paper has the SPECTER2 embedding clustering needs is checked later, by
`add-expand`, for the `yes` rows only.

It saves its progress in `expand.json` after every batch and every search. If the Graph API stays busy past
`deeper_research/net.py`'s retries, it stops and says so, and the same command run again resumes where it stopped; a
second failure halts the pass (`H3`). Rerunning a finished collection in the same pass replaces its record and appends
only what is new, and any candidate of `expand.json` that has lost its row gets it back. A seed or frontier candidate
Semantic Scholar does not know is warned about and recorded as `not found`: it belongs in Open work. When `Orientation`
names neither seeds nor frontier candidates, it prints `STOP: H14`; when it names no themes, it refuses. Its last lines
give the counts, and the next step: screening, then `add-expand`.

`uv run python -m deeper_research.expand collect <topic> [--targeted <id>,...] --query "<theme>" --why "<why>"` is a
targeted expansion, in step 3. It traverses backward from the papers given, which are the region's, and searches the
theme. Without `--targeted`, for an expected theme with no cluster, it runs the search alone. Each is a round of its own
in `expand.json`, keyed by its region and query.

`uv run python -m deeper_research.expand judge <topic>` writes screening verdicts into the sheet (see "Screening
sheets"). Then `uv run python -m deeper_research.assign add-expand <topic>` acts on them (see "Pool table").

## Screening sheets

Two sheets hold candidates for agents to screen for scope: `expand-screen.md`, written by
`deeper_research/expand.py collect`, and `fringe-screen.md`, written by `deeper_research/fringe.py collect`. Each is a
table, one row per candidate: its row number `#`, its Semantic Scholar ID `s2`, its title, its whole abstract, and the
two columns the agent fills, `in scope` and `reason`. For a paper with no abstract, the cell holds its arXiv record's
abstract if it has one, else Semantic Scholar's `tldr`, which begins
`TLDR (Semantic Scholar's model-written summary; the paper has no abstract):`. A candidate with none of these is never
put on a sheet (`docs/process.md`, "Screening for scope"). The fringe sheet is blind: shuffled, with the route and the
year hidden. The agents that screen them are `survey-screen` agents, whose tools allow no lookup.

`uv run python -m deeper_research.expand judge <topic>` and `uv run python -m deeper_research.fringe judge <topic>`
write verdicts into their sheet, from stdin: one `<s2><TAB>yes|no|maybe<TAB><reason>` per line, where `<s2>` is the
row's `s2` cell. Both are one function, in `deeper_research/screen.py`. It refuses the whole batch, writing nothing, if
any line names an ID not on the sheet, gives a verdict other than `yes`, `no` or `maybe`, has no reason, gives a `yes`
or `no` a reason of fewer than two words, or judges one row twice differently. A row judged again takes the new verdict.
It holds a lock on the sheet while it reads and writes, so that agents judging disjoint row ranges may run at once;
`deeper_research/expand.py collect` takes the same lock to append. It prints how many verdicts it read and wrote, and
how many rows are still unjudged. A `maybe` parks a row: it counts as unjudged until it becomes `yes` or `no`, for the
add steps and for `G1` alike. Never edit a sheet by hand.

To send the tab-separated lines without writing a program, use `printf`, which repeats its format for every three
arguments. Keep the command on one line: a command split with `\` across lines needs the user's approval, which a pass
without a user cannot get. For example:

```bash
printf '%s\t%s\t%s\n' <s2> no "about image classification; the topic is language-model reasoning" <s2> yes "tests recursive training on generated text" | uv run python -m deeper_research.expand judge <topic>
```

Its count of rows still unjudged is for the whole sheet: other agents' ranges, and rows of earlier passes, included. To
confirm your own range is done, read its rows again.

`uv run python -m deeper_research.expand verdicts <topic>` and
`uv run python -m deeper_research.fringe verdicts <topic>` print the sheet without its abstracts: one line per row, with
its number, title, verdict and reason, and a count of the verdicts. They are for the agent that reconciles the verdicts
(`docs/process.md`, "Reconciling the verdicts"): about 30 tokens a row, where the sheet takes about 200.

## Guards

`deeper_research/guard.py` holds two Claude Code hooks, set in `.claude/settings.json`, that refuse what the spec
forbids rather than trust a brief to prevent it. A refusal tells the agent what to use instead. They hold for every
agent of the pass's own types, `survey-pass`, `survey-screen` and `survey-edit`, and, when `DEEPER_RESEARCH_PASS` is set
in the environment that starts Claude Code, for the main session and every other agent too. Set it for a pass; a
development session in the repo leaves it unset.

The `PreToolUse` guard refuses:

- a write outside the repository, by a file tool or by the shell: a redirect, `tee`, `cp`, `mv`, `rm` and the like;
- a write in `graphs/`, which only the scripts write (`docs/formats.md`, "`graphs/<topic>/`"), except a verifying
    agent's files in `graphs/<topic>/evidence/`;
- a program of the agent's own, saved or inline: `python -c`, Python from stdin or from a script file, `awk`, `perl` and
    the like, `sed -i`, or a script run by a shell or by its path. `python -m` passes for the repo's modules,
    `deeper_research.*`, and for `pytest`, `mdformat` and `pre_commit`;
- a shell read of a pipeline file (`cat`, `head`, `tail`, `sed` and the like, or a `<` redirect, from `inputs/`,
    `surveys/`, `outputs/`, `bib/` or `graphs/`): the Read tool shows a file whole and unaltered, where a shell layer
    may shorten or rewrite what a command prints;
- a read or search of a JSON file in `graphs/`, or of `graph.html`, whole: by Read, Grep, `grep` or `jq .`; and a
    recursive `grep` that reaches them, unless it filters by name (`--include='*.md'`). `jq` reads one field;
- for `survey-screen`, any shell command but `grep`, `cd`, and `printf` piped to the sheet's `judge` or `verdicts`; and
    any search of `graphs/` that reaches a file other than a screening sheet, which keeps the fringe sheet blind;
- a dispatch, by the `Agent` tool (`Task` in older builds), of any agent but `survey-pass`, `survey-screen` or
    `survey-edit`.

The `SubagentStop` guard sends a `survey-screen` agent back to work while a row of its range is unjudged, by the test
`judge` and `G1` use, naming the rows. It reads the sheet and the range from the brief's `Scope:` line
(`docs/dispatch.md`, "Screening"), and gives up after three tries. A report whose first line is `STOP:` ends the job
regardless: a halt is the way out of a range that cannot be finished.

Every refusal is appended, one JSON line each, to `.claude/guard.jsonl` (not in git): when, which agent, the call, the
rule and the reason. A refusal is the record of a rule an agent tried to break, so the log is reviewed with the pass,
and a rule that is refused often marks a brief to fix. An error inside a guard lets the call through, and is logged too:
a guard must not stop a pass by its own fault.

## Pool metadata

`uv run python -m deeper_research.pool <topic>` fetches publication dates, citation counts, full reference lists, author
IDs and SPECTER2 embeddings for every paper in a survey from the Semantic Scholar API into the pool sidecar
`graphs/<topic>/pool.json`, and fills the pool's `year`, `citations` and `cites` columns. It fetches by arXiv ID or
`CorpusId`, and records each paper's arXiv ID where Semantic Scholar knows it, from `externalIds` or an open-access PDF
on arXiv; `deeper_research/check.py` uses that to catch a `CorpusId` row for a paper that has an arXiv ID. It runs
outside any model's context, so it costs no tokens. It saves after every batch of 100 papers, and each record carries
the date it was fetched. Later runs fetch only new papers; `--refresh` refetches all. Every run reads the references
through `aliases`, the merges `deeper_research/assign.py merge` records, keeping the references as fetched in
`refs_fetched` and rewriting from them, so that a merged record put back in the pool gets its own citations back;
aliases survive `--refresh`. A record fetched before records kept the arXiv ID or the author IDs gets them, and its
`CorpusId`, by one light call per 100 papers; a paper Semantic Scholar no longer returns is given no authors, so that it
is not asked for them again; the rest of the record, and its fetch date, stay as they were. It ends by printing the
log's `Pool` line: the papers in scope, how many have an arXiv ID, and the range of fetch dates.

## Fringe candidates

`uv run python -m deeper_research.fringe collect <topic>` runs the two fringe routes of `docs/process.md`, `hidden` and
`new`, at the end of step 2. It needs no clustering: it seeds the `new` route from the frontier candidates of the latest
pass's `Orientation` line, plus up to 10 pool papers most cited within the pool, and records the seeds in `fringe.json`.
A frontier candidate not in the pool is skipped with a warning. It fetches the candidates' data into
`graphs/<topic>/fringe.json`, and writes a blind screening sheet, `fringe-screen.md`, for screening agents: numbered,
shuffled, with the route and the year hidden (see "Screening sheets"). A rerun rewrites and renumbers the whole sheet,
so hand its rows out in ranges only after the last `collect`. A paper already in `rejected.md` is not collected, nor a
second record of a pool paper, and two records of one paper are one candidate, the one with an arXiv ID kept. All three
match by ID or by title, as `expand.py collect` matches them. It prints how many it did not collect, and why. A rerun
keeps the judgements already on the sheet.

`uv run python -m deeper_research.fringe judge <topic>` writes the agents' verdicts into the sheet (see "Screening
sheets"). Then `deeper_research/assign.py add-fringe` adds the in-scope ones to the pool. `fringe.json` records each
candidate's arXiv ID or, failing that, its `CorpusId`. A candidate without a SPECTER2 embedding is dropped before the
sheet, since no clustering could place it.

`deeper_research/cluster.py` writes each pool paper's fringe score to its report, and prints the highest. Step 4 chooses
`fringe` rows from the fringe sheet (see "Sheets").

## Clustering

`uv run python -m deeper_research.cluster <topic>` runs the clustering method of `docs/process.md`: the `combined`
measure, the grid of levels, the stability tests, one null draw, the choice of level, and the fringe score. Options,
with their defaults: `--k 10`, `--c 10`, `--reps 20`, `--nulls 1` (at least 1), `--tau 0.75` and
`--levels 3,4,5,6,8,10,12,15,18,22`. The fringe score's age cohort is 30 papers. These are first guesses, not derived
values. A usage error, such as a bad option or `--nulls 0`, exits 2. It applies the input's `granularity` steering;
`--level coarser|finer|stablest|N` does the same as a user override, and takes precedence; `stablest` is the most stable
level, the finer of two equally stable; `N` may be a level's target or the number of clusters it reached, as the
viewer's slider shows it. A level reaches `--tau` within one standard error; the curve prints each level as
`clusters:stability±error`, with `*` on each that reaches it. While the level in use, the one the Clusters table names,
was chosen by `--level`, a rerun without `--level` exits 2. After a rerun, carry the names over with
`deeper_research/assign.py remap`. A pool with fewer than 12 embedded papers stops with `STOP: H8`. When a previous
`clusters.json` exists, it matches the new clustering to it by shared papers and prints the result, for
`deeper_research/assign.py remap`: where each new cluster came from, then one `changes:` line listing the splits, parts
split off a cluster that matched, merges, new and vanished clusters. Papers that left the pool since
(`deeper_research/assign.py remove` and `merge`) are left out of the match. It then compares the level with the level in
use, printing both curves where they differ, and diagnoses `level decision moved`, with `HALT: H5`, where the same
`--level` principle now chooses another level. It takes about 30 seconds for 200 papers. It writes the report to
`graphs/<topic>/clusters.json`. It prints each cluster's size, stability and sub-clusters, the stability diagnostics of
`docs/process.md` ("When stability fails") with their actions, the notes that need no action, the highest fringe scores
with each paper's number of resolved references, and the retrieval log's `Clustering` line, in the form
`docs/formats.md` gives, ready to paste once the ids and actions are filled in. Its Python dependencies are pinned in
`pyproject.toml` and locked in `uv.lock`; `uv run` installs them on first use. The report's `params` records the
settings used, `defaults` (the default of each), `seeds` (every random seed the method uses) and `versions` (Python and
each package), so that a run can be reproduced exactly.

## Sheets

`uv run python -m deeper_research.sheets <topic>` writes two compact sheets next to `clusters.json`, for the agents that
would otherwise need the large JSON files. `naming-sheet.md` (step 3) gives, per computed cluster: its size and
stability, its diagnostics and notes, its most-cited and most recent papers, its papers of the last 12 months in the
frontier role's order (every frontier candidate of the `Orientation` line first, then the five others with the highest
rates), and its sub-clusters, marked "internally divided" when at least two of them score 0.6 or more. Papers that left
the pool since the clustering are left out of both. `fringe-sheet.md` (step 4) lists the highest fringe scores, with
year, cluster, reference count and whether the paper is already a coreset row. On `reasoning-legacy` they come to about
2.8k and 0.8k tokens. Rerun it after naming, so that the sheets show the names. Each cluster's most recent papers carry
their citations per month since publication, counted to the date the citations were fetched: the frontier role's measure
of impact (`docs/process.md`, step 4).

## Graph viewer

`uv run python -m deeper_research.graph <topic>` reads `surveys/<topic>.md` and writes `graphs/<topic>/graph.html`: one
self-contained page that opens straight from the file system, with no server and no network. Nodes are papers, sized by
how often the other papers in the set cite them; edges are citations within the set. The map names groups only; paper
names appear as you zoom in, most-cited first, and full titles on hover. It offers three layouts: a citation map; tiles
grouped by the chosen attribute; and a timeline, with submission date left to right and one row per survey cluster. On
the citation map, a dragged paper pulls its links like elastic and springs back when released. Colour follows the chosen
attribute: cluster, citation community, declared dimension, verification source, or whether the paper has an arXiv ID,
which the overview also counts. It uses the eight hues of the `dataviz` reference palette, validated in both light and
dark mode; past eight groups the hues repeat as hollow rings, then as tinted fills, rather than adding hues that
colourblind readers could not tell apart. Every group is also named on the map, in the list and in the table. It also
has search, a date histogram to filter by dragging, a group list with each group's papers, a side panel showing a
paper's full survey row or a group's cohesion and outside links, and a table view. The URL hash records the current
view, so a view can be bookmarked.

Its main job is cluster review. Alongside the survey's own clusters it computes **citation communities** (Louvain
modularity over the citation graph) and reports, for each cluster, the share of its citation links that stay inside it.
A cluster whose papers mostly cite other clusters is a label, not a neighbourhood, and is worth questioning.

Where `deeper_research/cluster.py` has run, the viewer also shows how the clusters were produced: the measure and the
chosen level, `k`, `c`, `τ`, the stability curve with the null model's curve and the chosen level marked, each cluster's
clusterwise stability, the diagnostics and notes, and the sub-clusters of the level below. A `Similarity map` layout
places papers by the clustering's own neighbour graph, and a level slider recolours the map at each computed level, for
choosing the level by eye during review. The similarity map's layout is seeded, so it is the same on every load.

A coreset survey carries its own graph in the pool's `cites` column, so nothing is fetched. A survey without a pool has
its references fetched from the Semantic Scholar API and cached in `graphs/<topic>/references.json`; pass `--refresh` to
refetch. A paper is placed on the timeline by the month its arXiv ID encodes, or, without an arXiv ID, by its
publication date from the pool sidecar; its title links to its arXiv page or Semantic Scholar page. The viewer's code is
`deeper_research/graph_template.html`, and its libraries are vendored in `deeper_research/vendor/`.

The page is not committed. `uv run poe graphs` builds every topic's page and copies it into `docs/graphs/`, and
`uv run poe docs` runs it first, so the documentation site publishes each topic's map on its "Survey maps" page
(`docs/maps.md`). The site is deployed when a release is cut. A rebuild from the same data writes the same page, byte
for byte. When a new topic gets a survey, add its line to `docs/maps.md`.

## Full text

`uv run python -m deeper_research.fulltext <topic> <id> [<id> ...]` fetches papers' full text from arXiv into
`graphs/<topic>/fulltext/<id>.txt` (a slash or colon in the ID becomes `_`), for verification: every verified row quotes
it (`docs/verification.md`). `--abstract` fetches every coreset row still `abstract`-sourced: the main session runs it
once before dispatching verification (`docs/process.md`, step 5), since requests to arxiv.org are spaced 15 seconds
apart across every process on the machine, as its robots.txt asks, and parallel fetches would wait on each other. About
26 papers should take 7 minutes, an estimate (UNVERIFIED). A fetch that would run past the time a step has stops before
its next paper, prints `rerun:` with the papers left, and exits 4: running the same command again continues, since it
skips what it fetched today, under `--refresh` too, and what it found unfetchable today (in the fulltext directory's
`.failed`); a run always fetches at least one paper. Each request times out after 60 seconds.

The text is arXiv's HTML rendering flattened to plain text: markdown headings per section, `[caption]` lines for figure
and table captions, tables one row per line with cells separated by `|`, and equations as their LaTeX source. Where
arXiv has no HTML, it falls back to the PDF's text, marked `(pdf)` in the file's header, with `[page N]` markers; words
there are often hyphenated across line breaks, so search for word stems. A paper without an arXiv ID is fetched from the
open-access PDF Semantic Scholar lists for it, if that link serves a PDF; publishers' links often serve a web page, or
refuse. No model is involved, so the text is verbatim. Existing files are kept; `--refresh` refetches.

The bibliography is dropped, so that a search for a claim's terms cannot hit a reference title, and no quote can come
from one. In HTML it is its own element. In PDF text, a cut starts at each `References` or `Bibliography` heading that a
list of references follows, and a `[bibliography removed]` line marks it. It ends at the next appendix heading: one that
names itself, such as `Appendix` or `Supplementary material`, or one headed by its letter, such as "A Proofs", that no
reference closely follows. With no such heading, it ends after the list's last entry. The fetch prints a note for each
paper: the lines cut, and the line kept after each cut, or `nothing cut`.

PDF text has no markup, so the cut is a guess from how the lines look. The main session therefore checks every
PDF-sourced paper by hand after the fetch: it reads the lines around each `[bibliography removed]` line, and for a paper
with `nothing cut`, it looks for the list. Where a list, or part of one, is left in the text, it hands the line range to
the Verification agent (`docs/dispatch.md`, "Verification"), which quotes nothing from those lines. The fetched file is
never edited: it stays verbatim.

A paper with no fetchable full text is listed in a note, and the exit status stays 0: it is the uncheckable outcome of
`docs/verification.md`, not a failure. An unreadable PDF counts as not fetched. A failure of arXiv itself, after
retries, exits non-zero.

`uv run python -m deeper_research.fulltext show <topic> <id> [<pattern>] [--section <name>]... [--max <tokens>]` reads a
fetched file by section, so that an agent reads only what it needs:

- with no pattern, the outline: every heading, with the size of its section in tokens;
- with a pattern, a case-insensitive regular expression, each matching passage under its section heading;
- with `--section`, whole sections whose heading starts with the name, section numbers optional; with a pattern too, it
    searches only those;
- with `--tables` (`show <topic> <id> --tables [--section <name>]... [--max <tokens>]`), every table and caption in
    order, of the whole text or of the sections named, each under its heading with its line number. In HTML text: each
    caption, and each table's header rows and row labels, taken from the first column whose cells are mostly names, not
    numbers; numeric labels are counted, with the first and last, rather than listed. In PDF text, which keeps a table's
    cells but not its columns: the lines that open as captions do ("Table 3:", "TABLE II", "Fig. 2", "Table A.1:"), each
    followed until its sentence ends. The models and datasets a paper's results report are named there, often more than
    its setup section lists (`docs/verification.md`, `What "verify" means`). Its labels are cut and joined, so it is a
    map, not a source: quote the text at the line it gives.

Passages are printed verbatim, so they can be quoted, with the file's line numbers, to read on from. Output is capped at
`--max` tokens, 6000 by default, with a note when cut. PDF text has no markup: its sections are its pages (`page 3`) and
the lines that look like headings, and a heading such as "B Additional results" is not detected.

## Bibliography

`uv run python -m deeper_research.bib <topic>` regenerates `bib/<topic>.bib` from the coreset: from the arXiv API, or
from Semantic Scholar for a paper without an arXiv ID. It takes each row's paper from the first link in the row, as
`deeper_research/check.py` does. Where the arXiv API fails after its retries, or leaves a paper out, it reads that
paper's entry from its arXiv abstract page instead, and prints how many; a paper whose page cannot be read either is
listed as unresolved, and the script exits 1. The pages are read 15 seconds apart, as arxiv.org's robots.txt asks, and
none is tried once the time a step has is nearly spent: the script then prints `rerun:` and exits 4, and running it
again reads only the entries still missing. See `docs/formats.md`.

## Coverage

`deeper_research/coverage.py` measures how well the coreset covers the pool, and runs the coverage test's sample (step
7).

A pool paper's distance from the coreset is 1 minus its similarity to the nearest coreset row, under the `combined`
measure the clustering uses. That measure is built from neighbour ranks, so a distance reads as a share of the pool:
0.05 means the nearest coreset row is among the paper's nearest 5% of pool papers. The coreset's radius is the largest
such distance.

- `uv run python -m deeper_research.coverage radius <topic> [--loo]` prints the radius (max, p90 and mean) and the ten
    worst-covered pool papers, each with its nearest row. With `--loo`, it also prints how much the radius grows when
    each row alone is removed: a proxy for how much each row is needed.
- `uv run python -m deeper_research.coverage draw <topic> <R> [--n 10] [--seed <R>]` writes round R's sheet,
    `coverage-<R>.md`: `--n` pool papers drawn at random, with the seed recorded, from the worst-covered quarter of
    those outside the coreset and not sampled in an earlier round. It refuses to redraw a round.
- `uv run python -m deeper_research.coverage judge <topic> <R>` reads `<id><TAB><verdict><TAB><reason>` lines on stdin:
    `no change`, `changes <target>` or `new cluster`, the target being one of the input's. A verdict given again
    replaces the earlier one, and the printout says so. With `--recency`, each line adds a candidate from the recency
    query as a row of its own, and carries the paper's title as a fourth field; it refuses a paper not yet in the pool,
    which `deeper_research/assign.py add` enters first. A bad line refuses the whole batch.
- `uv run python -m deeper_research.coverage query <topic> <R> "<query>" "<window>" <n>` records the round's recency
    query and its number of results in the sheet's header; run again, it replaces it.
- `uv run python -m deeper_research.coverage line <topic> <R>` prints the round's `Coverage test` line, counted from the
    sheet, and the bound on what the round missed. It refuses while a candidate has no verdict or the recency query is
    not recorded. `deeper_research/check.py` compares the pasted line with it, for `G5`.

On the gate fixture's 195 papers and 19 rows, `radius --loo` takes about 4 seconds. `deeper_research/check.py` reads the
sheets for `G5`.

## Judgement audits

`uv run python -m deeper_research.audit` runs the two judgement audits (`docs/process.md`, "Auditing the judgements").
Standard library only.

- `reverify <topic> [--seed 1]` draws 10% of the rows verified from the full text, at least five, and writes
    `reverify.md`, with the claim and dimension cells empty.
- `fill <topic>` reads `<id><TAB><column><TAB><text>` lines on stdin into those cells. The re-verifying agent uses it.
- `compare <topic>` writes `reverify-compare.md`: each cell beside the survey's, to judge. It refuses while a cell of
    `reverify.md` is empty.
- `trace <topic> [--n 15] [--seed 1]` draws 15 output sentences, or all if there are fewer, that cite a coreset paper
    outside `Questions` and `Reading`, and writes `faithfulness.md`: each sentence, then each cited row's cells and
    evidence quotes.
- `judge <topic> reverify|faithfulness` reads verdicts on stdin:
    `<id><TAB><column><TAB>agree|partly|differ<TAB><reason>` or `S<n><TAB>supported|partly|unsupported<TAB><reason>`.
- `line <topic>` prints the `Judgement audit` line, once every row of both sheets has a verdict.
    `deeper_research/check.py` recomputes it for `G5`.

Each draw is made once a pass, and refuses to overwrite its sheet.

## Experiments

`deeper_research/recursive.py`, `deeper_research/match.py simulate` and `history`, and
`deeper_research/fringe.py analyse` are experiments, not part of a pass. No step runs them and no agent needs them. They
are described in `docs/experiments.md`, for human reviewers.

## Small helpers

`uv run python -m deeper_research.asta_config` reports whether the Asta MCP server is configured with an API key,
without printing the key; the session-start hook and the preflight check run it (`docs/external_services.md`).
`deeper_research/net.py` is the HTTP layer that every fetching script shares. It retries a 429, a 500, 502, 503 or 504,
a dropped connection or a timeout, and raises anything else. After its first two retries, it stops once a wait and the
next request could end more than 9 minutes after the script started, and the script then ends with one line naming the
host and the error, not a traceback. So run a fetching script in one `Bash` call with the tool's longest timeout, 10
minutes (`timeout: 600000`), and it ends in time to say why. It also paces Graph API requests and adds the Semantic
Scholar key to them (`docs/external_services.md`, "Semantic Scholar Graph API" and "Credentials and privacy"). With
`S2_LOCAL` set, it sends them to the local snapshot instead, unpaced and without the key (`docs/external_services.md`,
"The local snapshot"). The snapshot itself is built and served by its own repo,
[s2-snapshot](https://github.com/aidotse/s2-snapshot); nothing of it runs during a pass.

## Tests

`uv run poe test` runs the test suites under pytest, with coverage (`uv run poe test 4` spreads them over four
pytest-xdist workers); `uv run pytest tests/gates` runs the gate suites alone. `tests/gates/test_faults.py` and
`tests/gates/test_behaviour.py` test the gates of `deeper_research/check.py`. Both build a temporary topic,
`zz-gate-<pid>`, from the data of the legacy survey `reasoning-legacy` (`tests/gates/__init__.py`). The name is unique
per process, so two runs, or two xdist workers, never share files, and every file a process wrote is removed when its
tests end, pass or fail, and at exit even after a crash. `test_faults.py` makes every item depend on the unmodified
fixture passing `--gate G5`, since a fault is only caught if the baseline passes. It then injects at least one fault per
gate requirement, one pytest item per fault named by its requirement (`g4.evidence`, `g4.evidence-2`, ...), and confirms
that its own requirement catches it. `test_behaviour.py` checks what single requirements cannot show: waivers, a pending
halt, progress inferred mid-pass and by the safety net, the history checks, `deeper_research/assign.py reject`,
`add-expand` and `add-fringe`, the screening sheets' `judge`, including two at once, `deeper_research/expand.py collect`
against a stand-in for the Graph API, the fringe routes' title match, `deeper_research/check.py --print`, and a coverage
round through `deeper_research/coverage.py`. Each behaviour is a pytest subtest, reported by name. The fixture's
coverage sheet and audit sheets are written through the same tools' functions. Run both after any change to
`deeper_research/check.py` or `deeper_research/gates.py`; a miss fails its item or subtest. A change to a requirement
comes with its test case, in the same commit. To build the fixture and keep it for inspection, run
`uv run python -c "from tests.gates import keep; keep()"`; it prints the topic's name and the command that removes it.

## Formatting

Markdown in this repo is formatted with mdformat, as the `mdformat` hook of `.pre-commit-config.yaml` pins it (with the
`mdformat-mkdocs` and `mdformat-front-matters` plugins), configured in `.mdformat.toml`. It runs automatically when a
turn ends, on `docs/` and `outputs/` only; if it cannot run, the hook says so. It also runs on every commit, and in
`uv run poe lint`, on all Markdown except `inputs/`, `surveys/`, `graphs/`, the dated `.audits/` records and
`CHANGELOG.md`. It leaves alone the files agents may be editing at that moment (surveys and sheets) and the user's
inputs. Do not hand-align table pipes or adjust whitespace in the files it formats; it will be normalised regardless.

To format other files by hand, name them: `uv run pre-commit run mdformat --files CLAUDE.md`. Never run it on `inputs/`,
which only the user edits, or on a survey while agents are working on it. Do not use a separately installed `mdformat`:
without the same plugins it formats differently, and the hook would undo it.
