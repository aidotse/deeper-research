# Segment `pool`

Steps 1–2: Orient, Expand and screen, the pool fetch, the fringe routes and their screening, and `--gate G1`
(`docs/audits.md`, "Segments"). Starting state: checkpoint `sim-checkpoint-model-collapse-plan` (commit `1f90b53`): the
survey with step 0's entry, `G0` passed. This segment retrieves, so its iterations cannot be compared by their pools;
convergence is judged from the runner's report and the spot checks. Spot checks (`docs/audits.md`, "Spot checks per
segment"): about ten screening verdicts each way, in scope and out, against the input's topic and exclusions; and the
recency window, against the input.

Watch (from `simulation.md`, "Inherited, by segment", and `plan`): the stopping rules (`A1`); the fringe score and its
cohort (`M11`, `M12`); the `new` route's exclusion of rejected papers (`M16`); `maybe` on the screening sheet (`T5`);
`g1.orientation` with no frontier candidate; each Expand agent's context size, from its transcript; WebSearch latency,
which took about 300 s for one query in `plan`'s iteration 3.

## Iteration 1

### Run

- `Runner` — headless `claude -p`, session `a5fa5552-53ef-4bfc-9d89-f62aaeff9861`. Prompt: `runs/pool-1.prompt.md`.
  Steering: none.
- `From` — checkpoint `sim-checkpoint-model-collapse-plan` (commit `f06b260`, the segment's opening, whose topic state
  is the checkpoint's).
- `Outcome` — cut off by the account's usage limit (`usage_limit_reached`, HTTP 429) after 56 min, 15 runner turns,
  $14.31, during the Expand dispatch. The runner wrote no report. The findings below come from the two agents'
  transcripts, the files the run left, and the auditor's spot checks. The partial survey, `rejected.md`, and the scripts
  the Expand agent wrote for itself are kept in `runs/pool-1-partial/`.
- `Dispatches` — `survey-pass` "Orient": 157053 tokens (from the log's `Tokens`), 92 turns, 17 min, final context 155k;
  21 WebSearch queries, 17 frontier candidates, all within the recency window. `survey-pass` "Expand": cut off; 187
  turns, 38 min, context 17.7k at its start, 271k at mid-run, 448k at its last turn, no compaction (the model's window
  is 1M).
- `Where it stopped` — Expand had traversed backward from all 17 frontier candidates (810 candidates, by the `Expansion`
  line's counts) and forward from both seeds (491 and 182) and from the frontier candidates (7); the relevance searches
  on the themes were still to run. The pool stood at 169 papers, against the narrow topic's expected 50–150, and
  `rejected.md` at about 1200 rejections.

### Findings

- `E15` — `silent`. Most screening verdicts were made from titles alone. `docs/process.md`, "Screening for scope",
  judges every candidate "from its title and abstract". The Expand agent's traversal calls fetched only titles and IDs
  (`get_paper` with `references.title,references.externalIds`, 16 calls; `get_citations` with `title,externalIds`, 4
  calls). It fetched abstracts for a few batches and for the relevance-search results, and printed them for six
  candidates it was unsure of. Nothing in the run flags this. The spot check found no wrong verdict (below), so the
  harm, if any, is not yet shown.
- `E16` — `guess`. With about 1200 candidates to screen, the Expand agent built its own screening toolchain: eight
  scripts in `/tmp/mc-tools/` (`proc.py`, `mk.py`, `auto.py`, …) that print candidates as ID and title, take verdicts as
  short codes (`GEN`, `DET`, `ONCE`, `OTH`, `BIO`, …) expanded into canned reasons, and assign a default code to every
  undecided candidate of a result set (all of one query's results became `BIO`, "a biomedical paper on cellular
  autophagy"). The spec offers `tools/assign.py reject`, "many at once on stdin", and no more. 356 rejections share one
  canned reason, which ties the verdict to the topic only generically.
- `E17` — `guess`. The Expand agent kept its working files outside the repository, in `/tmp/mc-expand/` and
  `/tmp/mc-tools/`, and read the harness's saved tool results under `~/.claude/projects/`. No doc says where an agent
  keeps working files. `runner.sh collect` could not see them.
- `E18` — `blocker`. Screening the expansion in one agent does not scale to this topic. One Expand dispatch took on
  about 1500 candidates; its context reached 448k tokens and it had not finished after 38 minutes. On a model with a
  200k window it would have compacted several times mid-screening; here the run hit the usage limit first. The volume
  comes from the spec's own rules: backward traversal from every frontier candidate (17 here, so 810 candidates), plus
  forward traversal from the seeds.
- `E19` — `guess`. The agent corrected 50-odd rejection reasons by rewriting `rejected.md` with an inline script,
  bypassing `tools/assign.py reject`, which the file's header names as its only writer. No tool amends a recorded
  rejection.
- `E20` — `guess`. The order of required and optional work in Expand. Its `done when` requires backward traversal from
  every frontier candidate and a relevance search per theme; forward traversal is beyond the required work, under the
  stopping rule. The agent ran forward traversal from the seeds (673 candidates) before the required relevance searches,
  and the run ended before those. Whether it applied the stopping rule within the forward traversal is not visible.

Spot checks:

- Screening verdicts, a random sample (seed 20261012) of 10 rejections and 10 pool papers, each judged by the auditor
  against its abstract, fetched with Asta: 20 checked, 0 wrong. All 10 rejections are right; one carries a reason that
  fits poorly (`2608.05466`, recursive task synthesis with no model retrained, given "an RL or reasoning post-training
  method"). Two of the 10 pool papers are borderline and in by "borderline is in" (`2510.18814`, `2608.20290`, rounds of
  self-training on a model's own outputs).
- The recency window against the input: 1 checked, 0 wrong. The input names none; the log gives the last six months, as
  `docs/process.md`, "Step 1: orient", sets for a first pass.

### Fixes

Decided by the user: option B with A's cap, and the input narrowed (`simulation.md`, "Decisions"). A scoped spec audit
of step 2 came first, in `.audits/2026-10-12-spec/`, and its remediation is the fix for all six: `E16`, `E17` in
`ac34b92`; `E15`, `E18`–`E20` in `79ae39f` (code) and `97a23f0` (docs). Its disposition says what each became.

### Result

Not converged: the fixes go to iteration 2.

## Iteration 2

### Run

- `Runner` — headless `claude -p`, session `1526c065-0ee9-4b06-8f8c-b24ee2259c65`. Prompt: `runs/pool-2.prompt.md`,
  the same as iteration 1's. Steering: none at launch.
- `From` — checkpoint `sim-checkpoint-model-collapse-plan` (commit `748c7a5`), the topic's files unchanged since; a
  scratch copy built from `d530389`.
- `First leg` — halted at `H3` after 23 min, 27 runner turns, $5.93 (the runner's own `total_cost_usd`). `survey-pass`
  "Orient": 183098 tokens, 69 tool uses, 15 min; 14 frontier candidates, both seeds; the pool at 71 papers.
  `tools/expand.py collect` saved all 32 traversals (backward and forward from 16 start papers: 1,209 unique papers,
  forward from `2305.17493` 551 and from `2404.01413` 182, nothing capped), then failed on the first theme search with
  429s past `tools/net.py`'s retries; the rerun resumed and failed the same way. The runner recorded `H3`, `pending`.
- `Decision` — the auditor probed the search endpoint: `/paper/search` answered 429 to every call for at least 10
  minutes, while `/paper/{id}` and `/paper/search/bulk` answered 200. The user chose to wait for the search endpoint
  and resume the session (2026-10-13), rather than switch to bulk search or wait for the Semantic Scholar key. A
  background probe tries it every 5 minutes for up to 2 hours; the decision goes in by `runs/pool-2-resume.prompt.md`.
- `Second leg` — the session resumed with the fix for `E21` (below) at 17:22, reread the two sections, recorded the
  decision in `Halts`, and reran `collect`. It finished in 4.5 min: the 32 saved traversals were kept, the 17 theme
  searches ran on the bulk endpoint. 9 of the 17 searches, and 2 of the batch calls fetching abstracts, met 429s that
  `tools/net.py`'s retries absorbed, at most 4 retries for one call. 1,302 new candidates went onto the sheet; left out were 64 already in the pool, 7 rejected
  earlier and 3 duplicates of another record. The runner then dispatched 14 "Screening" agents at once, in ranges of
  100 rows, and the account's usage limit cut the run off 10 s later. The agents had made 3 or 4 reads each and written
  no verdict. `runs/pool-2b.json` holds only the error, since the cut came in the run's last turn.
- `Theme matches` — kept of matched, from `collect`'s output: "model collapse" 50 of 931, "model autophagy" 50 of 114,
  "iterative retraining" 50 of 105, "knowledge collapse" 24, "self-consuming generative models" 12, "recursive
  retraining" 8, "self-consuming training loops" 6, "AI autophagy" 5, "strong model collapse" 2, "accumulating real
  and synthetic data" 1, "networked self-consuming generative models" 1; and none for 6 themes: "synthetic data
  verification model collapse", "curated self-consuming retraining", "machine-generated text detection model collapse",
  "model collapse scaling laws", "linguistic diversity decline synthetic text", "recursive training diffusion models".
  Orient wrote these themes before the brief asked for phrases as papers write them, so this run does not test that
  instruction.
- `Third leg` — resumed after the limit reset, with `runs/pool-2c.prompt.md`: the interruption, and that no verdict
  was written; carry on from the screening row. The runner dispatched 14 "Screening" agents again, in ranges that
  partition the sheet (1–100 to 1201–1300, and 1301–1302), and all 14 judged their rows in about 6 min. The headless
  session then ended: its turn closed while it waited for the last agent's notification, and `claude -p` exits when a
  turn ends (`runs/pool-2c.json`).
- `Fourth leg` — `runs/pool-2d.prompt.md`: the session had ended, the last agent was done; carry on. `add-expand` added
  134 papers (pool 205) and reported one paper judged `no` on the sheet but in the pool, `2308.07462`, through a second
  record; a re-judging "Screening" agent kept the `no`, and the runner halted on `H12`, `pending`.
- `Decision` — the auditor decided `H12` as steering, 2026-10-13: keep the paper, by "borderline is in"; the re-judging
  agent had called the `yes` defensible too (`runs/pool-2e.prompt.md`).
- `Fifth leg` — the runner recorded the decision, judged row 1015 `yes` itself as the decision's record, fetched the
  pool, ran the fringe routes (120 candidates, two blind "Screening" agents of 60 rows, 19 in scope), fetched again,
  and ran `G1`: passed. The pool is 224 papers, 177 with an arXiv ID. The auditor reran `--gate G1` and the plain check
  in the repo after `runner.sh collect`: both pass, with one note of near-identical titles.
- `Cost` — the session's `total_cost_usd` is $24.13 over five legs, about 46 min of running. Dispatches: Orient 183098
  tokens; 14 expansion "Screening" agents of 33562–90594 tokens (final contexts 62k–89k; the notifications' own figures,
  130k–264k, count something else, `UNVERIFIED` what); the re-judge 48291; two fringe agents 63324 and 66568. The 14
  agents killed by the limit reported no tokens. The raw report: `runs/pool-2-report.md`.

### Findings

- `E21` — `blocker`. The unauthenticated Graph API's relevance search, `/paper/search`, can refuse every call for long
  spells, while its other endpoints answer. `collect`'s resume, the fix for `P2`, cannot help when the one call left
  keeps failing. Every pass now hinges on it until the user's Semantic Scholar key arrives. That the search endpoint has
  a tighter anonymous limit than the rest is the auditor's inference from these probes, `UNVERIFIED`. The probes: the
  search endpoint answered 429 to 3 calls at about 15:45, then to 16 probes 5 minutes apart from 15:51 to 17:07; in the
  same spell `/paper/{id}` answered 200, and `/paper/search/bulk` answered 200 to most calls and 429 to some (2 of 7 in
  one set). On the bulk endpoint, the theme as an exact phrase, sorted by citations, matched: "model collapse" 931, with
  a paper titled "MODELING COLLAPSE AND ACCRETION IN TURBULENT GAS C…" (the probe printed 50 characters) among the top
  three, so the match is stemmed; "model autophagy" 114; "self-consuming generative models" 12; "knowledge collapse" 24;
  "AI autophagy" 5; "strong model collapse" 2; "accumulating real and synthetic data" 1; and none for "synthetic data
  verification model collapse", "model collapse scaling laws", "linguistic diversity decline synthetic text" and
  "recursive training diffusion models". Without quotes, every word is required, and the most-cited matches were off
  topic: for "self consuming generative models" (207 matches), a survey of deep-learning tools came first. Fix: below.

- `E22` — `minor`, in the audit's harness, not the spec. `runner.sh`'s fixed tool allowlist is not enforced: the runner
  ran `cat`, `sed -n`, `awk` and `sed -i` (to append its `Tokens` entry to the survey), none of them on the list, and
  its transcript shows no denial. Nothing in the user's or the copy's settings allows them. The cause is not
  established: a global hook that rewrites shell commands may be approving them, `UNVERIFIED`. Why it matters: the
  allowlist is how the audit sees a runner reach outside the spec's tools, as a tool failure in its report. Fix: the
  user's, since it concerns permissions; reported to the user.

- `E23` — `minor`. The runner's screening ranges overlapped: it dispatched rows 1201–1302 and also 1301–1302, so two
  agents owned rows 1301 and 1302 at once. The brief tells each agent that other agents own the other rows. `judge`
  holds a lock, so the cost is a duplicated judgement, last write kept, not a corrupted sheet. The docs say blocks of
  at most 100 rows but not that the ranges partition the sheet. Seen in the second leg, before the cutoff; the third
  leg's dispatch partitioned the sheet correctly.
- `E24` — `silent`. `collect` drops a second record of one paper only when the titles match exactly
  (`tools/expand.py`, the `keep` and `sheet_titles` tests, by `title_key`). Records whose titles differ by a word reach
  the sheet as separate rows, are judged separately, and can be judged both ways. Here: `2308.07462` at rows 965 (`yes`)
  and 1015 (`no`), which became `H12`, a user decision about what is really one paper; `2305.16960` at rows 978 and
  1016 (both `no`, harmless); and "Multilingual Arbitrage" (`2408.14960`, row 827, `no`) against "Multilingual
  Arbitration" (row 996, no arXiv ID, `yes`), now a pool row whose other record was judged out. The plain check notes a
  fourth pair already in the pool, `2505.21677` and `CorpusId:278959832`. Nothing in the run flagged the first three.
- `E25` — `guess`. Screening in parallel ranges settles the same scope boundary differently from range to range. The
  runner listed the kinds with rows on both sides: loops with no retraining (a text corpus or retrieval index fed with
  generated text); studies of how much text is AI-generated; "knowledge collapse" of human knowledge, one of Orient's own
  themes; synthetic data used once but studied for degradation; iterated learning; performative prediction (about 30
  rows rejected as one call in 501–600, while `2607.15623`, row 1061, was let in). Each agent was consistent within its
  range. The input's `Clustering` exclusions do not settle these kinds, and nothing reconciles ranges. The spot check
  (below) found the inclusions it questions in exactly these kinds.
- `E26` — `guess`. The sheet shows at most 700 characters of an abstract (`tools/screen.py`, `ABSTRACT_CHARS`), and 1,033
  of the 1,077 abstracts here are longer (mean 1,308, median 1,282). The deciding sentence can fall past the cut: row
  1061's tie to the topic, "data feedback loops in language modeling", is in its last sentence. The brief says to judge
  "from its title and abstract" and names no lookup. Agents improvised: most fetched fuller abstracts or tldrs from
  Asta, one ran `snippet_search`, two used WebSearch, and one tried WebFetch on OpenReview. On the fringe sheet this
  partly unblinded 14 rows: Asta's reply carries an arXiv link, which gives the year away. Both fringe agents say no
  verdict changed, `UNVERIFIED`.
- `E27` — `guess`. Orient kept second records of pool papers out of the pool by writing them to `rejected.md`, with
  reasons that begin "not out of scope": `CorpusId:271448069` (the Nature version of the seed `2305.17493`, which the
  agent marks `UNVERIFIED`) and `CorpusId:282047062`. `docs/formats.md`, "Paper IDs", covers merging two pool rows, not
  keeping a second record out. `rejected.md` now lists in-scope papers. Citers of the Nature version do not count
  toward the seed's in-degree, `UNVERIFIED` how many.
- `E28` — `guess`. The recency window's dates. The runner ended the window on the day the queries ran, 2026-10-13; the
  pass is dated 2026-10-12, and `docs/process.md` says "the last six months" without saying up to which day. Orient
  counted a paper as inside the window by its Semantic Scholar publication date, which left `2608.21366`, `2602.16601`
  and `2503.03150` off the frontier list; all three are in the pool. The docs name no date to use.
- `E29` — `guess`. "How a halt works", step 1, records what is outstanding in Open work, but none of Open work's fixed
  headings fits the rows a halt leaves undone. The runner wrote them into each `Halts` sentence instead.
- `E30` — `guess`. The `add-expand` row says a `no` for a pool paper "is re-judged on the sheet", not by whom, nor that
  the re-judge may keep the `no`. The runner dispatched one "Screening" agent for the row and told it of the other
  record; a re-judge that keeps the `no` leads to `H12`, as here. With `E24` fixed, the case arises only for a paper
  whose second record no test catches.
- `E31` — `minor`. The runner broke two reading rules: one inline `python3 -I -c` that read `expand.json`, and one
  `git diff --stat` run by mistake. It kept the `Expansion` line in `/tmp/claude-1000/expansion-line.txt`, a file no row
  names. The 301–400 agent used one read-only inline `awk`. The runner reported all of them itself. Runner and agents
  otherwise used only the spec's tools: every verdict went through `judge`, by `printf`, in 1 to 4 batches per agent.
- `E32` — `minor`, in the audit's harness. Twice a leg ended with no work lost but the run stopped: the account's usage
  limit cut the second leg 10 s after a dispatch, and `claude -p` ended the third leg while the runner waited for a
  notification. Each needed a resume prompt that only restated the state.
- `E33` — `guess`. Orient treated Asta's "Title match not found" replies as empty results, not as errored queries.
  `docs/external_services.md`, "Errored queries", does not say which they are.

Spot checks:

- Screening verdicts, a random sample (seed 20261013) of 10 `yes` and 10 `no` rows from a snapshot of the expansion
  sheet, each judged by the auditor against the full abstract (from the sheet, or from Asta past the cut): 20 checked.
  All 10 rejections are right; 5 of them were judged from the title alone (`(no abstract)`), rightly. 7 of the 10
  inclusions are right (`2607.15623` only by its abstract's last sentence, past the cut). 3 are in `E25`'s kinds and
  outside the `Topic` as written, though "borderline is in" can defend each: row 578, a single round of corrupted
  training data with no loop, which the input excludes; row 896, a position paper on AI output feeding back into human
  knowledge; row 655, LLM-generated text fed into a retrieval index, no model retrained.
- The recency window against the input: 1 checked; its end date is `E28`.
- Duplicates on the sheet: the arXiv IDs of all 1,302 candidates, by script: 2 pairs, plus the pair found by title
  (`E24`).

### Fixes

- `E21` — decided by the user, 2026-10-13: the theme searches move to the bulk endpoint, and a comparison with
  relevance search is kept as future work (`docs/roadmap.md`, "Theme searches, and the Semantic Scholar key").
  `tools/expand.py`: each theme is searched as an exact phrase, its 50 most-cited matches kept and its total recorded;
  the `Expansion` line prints `"<theme>" (<kept> of <matched>)`; a search saved by the old code is run again on
  resume; an empty theme is refused. The Orient brief and step 1 ask for themes written as papers write them. Reviewed
  by a fresh agent (six findings, all fixed: one wording each in step 3 and the roadmap, four small ones in the code
  and tests). Both gate suites pass, 92 of 92 and 74 of 74. The halted session resumes with the fixed script and docs
  copied into the scratch copy, as steering (`runs/pool-2-resume.prompt.md`): the change cannot alter what Orient
  wrote, since only the collect row and those after it search.

- `E22` — the user's; open. Partly explained on 2026-11-08: the user's own `PreToolUse` hook, `rtk hook claude` (a
  token-saving tool the user runs everywhere, not this project's), rewrites some commands, such as `cat x` into
  `rtk read x`, and this repo's `.claude/settings.local.json` allows `Bash(rtk read *)`. A rewritten `cat` would then
  run without a prompt; whether the scratch copy carried that local setting is `UNVERIFIED`. It passes `sed -i` through
  unchanged, so the `sed -i` that ran without a denial is still unexplained. Weakened on 2026-11-11: given a `cat`,
  `rtk hook claude` answers with the rewritten command only, and no `permissionDecision`, so it does not approve what it
  rewrites. The same day, `~/.claude/settings.json` was found malformed (a trailing comma), which kept every user setting
  from loading, the `rtk` hook among them; whether it was malformed during iteration 2 is `UNVERIFIED`. From iteration
  3 the runner runs without user settings, so the question no longer bears on a run.
- `Deterministic enforcement` — decided by the user, 2026-11-08: where code can check a rule, a hook or a script
  enforces it, rather than a brief asking for it. The brief still states the rule, so that an agent knows it before it
  tries; the hook makes breaking it fail, and its refusal names the command to use instead. The mechanisms, from Claude
  Code's docs (`https://code.claude.com/docs/en/hooks`, `.../sub-agents`), read by a research agent on 2026-11-08 and
  not yet tested in this repo:
  - an agent definition's `tools:` list, which takes a tool away outright;
  - hooks in an agent definition's frontmatter, active only while that agent runs; a `Stop` hook there runs as
    `SubagentStop`;
  - hooks in `.claude/settings.json`, whose input names the calling agent in `agent_type`, so one script can apply
    different rules to the main session and to each agent;
  - a `PreToolUse` hook refuses a call with a reason the agent reads; a `SubagentStop` hook with `decision: block` sends
    the agent back to work with a reason. Both run in a headless `claude -p` session, which the runner is.

  Applied to this segment's findings:
  - `E16`, `E17`, `E19`, `E31`, which are about form, not judgement: a `PreToolUse` guard for the runner and its
    agents. No writes outside the repository; no inline interpreter (`python -c`, `awk`, `sed -i`) on the pipeline's
    files; `rejected.md`, the screening sheets and `expand.json` change only through their scripts.
  - `E26`'s "no lookups": screening runs as an agent type of its own, whose `tools:` list has no Asta, WebSearch or
    WebFetch. `agent_type` names the definition, not the role a brief gives it, and `survey-pass` serves Orient,
    Expand, Screening and Verify. Split it only where the tools must differ; screening is the first such case.
  - `E23`, and a range left half-judged: a `SubagentStop` check that keeps a screening agent working while a row in its
    range is unjudged, with the test `G1` already applies to the whole sheet.
  - Not enforceable this way: `E15` and `E25`, which are judgements; a hook can check that a verdict exists, not that
    it is right. They stay with the reconcile row (`E25`, above) and the judgement audits (`docs/roadmap.md`).

  Rules for the guards themselves:
  - `Measured, not hidden.` A guard that silently forces compliance would hide the spec failures this audit exists to
    find. Every refusal is appended to a log that `runner.sh collect` gathers, and the auditor records each as the
    finding it prevented. A guard that fires often marks a brief to fix.
  - `Tested with RTK active.` The user's `rtk` hook also runs on every `Bash` call. Hooks for one event run in parallel,
    so a guard most likely sees the command as the agent wrote it, before RTK's rewrite (`UNVERIFIED`); the guards'
    tests settle it.
  - `Code fixes' rules apply`: the guards live in `deeper_research/`, with tests, and get an independent review before
    they are committed. They enter the spec (`docs/dispatch.md`, `docs/tooling.md`) with iteration 3's other fixes, and
    stay only if the iteration shows they help.
- `E25` — decided by the user, 2026-10-13: reconcile after screening, rather than voting. Voting averages out an
  agent's misreading, but these splits come from a boundary the input leaves open, which three voters split as well, at
  three times the cost. Proposed: a row after the screening, one agent that reads only the verdicts and reasons, groups
  rows that turn on the same scope question, and flags each group judged both ways; each flagged group gets one
  decision, with "borderline is in" breaking ties, applied through `judge`.
- Proposed, awaiting the user:
  - `E24` — `collect` treats records that share an arXiv ID or a corpus ID, or whose titles the plain check's test calls
    near-identical, as one paper, before the sheet; the same test against the pool and `rejected.md`.
  - `E26` — the sheet shows the whole abstract, and the brief says the sheet is all the agent reads: no lookups. This
    also closes the unblinding on the fringe sheet. Cost: about 15k more tokens per 100-row range, `UNVERIFIED`.
  - `E27` — the docs say a second record of a pool paper is never rejected: `collect`'s tests keep it off the sheet
    (with `E24`), and one found in the pool is merged under `Corrections`. The two entries in this run's `rejected.md`
    go with the iteration's state.
  - `E28` — the docs say the window ends on the day the recency queries run, and that a paper's date is its first
    arXiv version where it has one, else Semantic Scholar's publication date.
  - `E29` — "How a halt works": the rows a halt leaves undone go in its `Halts` sentence, not Open work.
  - `E30` — the `add-expand` row: a "Screening" agent re-judges the row, told of the pool record; a kept `no` is `H12`.
  - `E33` — `docs/external_services.md`: "Title match not found" is an empty result, not an error.
  - `E23`, `E31` — no spec change: `E23` did not recur, and the runner reported `E31` itself. `E32` — no change; a
    resume prompt that restates the state is enough.

- `State on 2026-11-08`, where the next session picks up. The proposals above are still awaiting the user, now with the
  auditor's recommendations, revised for deterministic enforcement:
  - `E24` — adopt. Half-built: the paused session's code is in (`5240550`: `check.same_title`, threshold 0.93,
    calibrated on this run's candidates; `screen.Papers`; `collect` uses both), but has no tests and no docs, and
    `collect` checks `rejected.md` by ID only, not by title.
  - `E26` — adopt, with "no lookups" enforced: screening becomes an agent type of its own, without Asta, WebSearch or
    WebFetch in its `tools:`. Half-built: the sheets already show the whole abstract (`expand.py`, `fringe.py`), but
    `docs/tooling.md` still says "up to 700 characters" and `screen.ABSTRACT_CHARS` is left over.
  - `E27` — adopt, enforced: `assign.py reject` refuses a second record of a pool paper too, by `E24`'s test, and says
    to merge it under `Corrections`.
  - `E28`, `E29`, `E30`, `E33` — adopt as proposed above.
  - `E23`, `E31` — now covered by the guards under "Deterministic enforcement", rather than no change.
  - `E25` — decided; the reconcile row is still to build.

  The order of work, by the step 2 audit's principles (`.audits/2026-10-12-spec/remediation-plan.md`, "Principles"):
  the user's decisions; then code and tests (`E24`'s tests, `E27`'s refusal, the guards and the screening agent type,
  what the reconcile row needs); an independent review of the code by a separate agent; the docs; then iteration 3
  from the checkpoint `sim-checkpoint-model-collapse-plan`. The scripts now send the user's Semantic Scholar key
  (`v0.2.0`), so `E21`'s comparison of relevance and bulk search can be folded into iteration 3.

- `Decided by the user, 2026-11-10 and 2026-11-11`, on the recommendations above:
  - `E24` — adopted. A known limit, recorded and not fixed: a version renamed between records escapes the title test.
    Rows 124 and 1007 of iteration 2's sheet are two, whose arXiv versions, `2406.07515` and `2407.04503`, are in the
    pool. The harm is a duplicate row in the pool, which the plain check can show and `Corrections` merges.
  - `E26` — adopted, with "no lookups" enforced by a screening agent type. A candidate with no abstract is not screened
    at all: no lookup, and no verdict from the title. `collect` and `deeper_research/fringe.py` leave it off the sheet, keep it in
    their saved state, and count it in their summary line, so the loss is stated rather than silent. It does not go to
    `rejected.md`, which holds verdicts, and these have none. The user's reasons: a title too often misleads about where
    a paper goes, and a manual search rarely went past what arXiv holds. The check behind it, 2026-11-10: of iteration
    2's 238 rows with no abstract (225 on the expansion sheet, 13 on the fringe sheet), Semantic Scholar still had no
    abstract for any, and none carried an arXiv ID, so a fallback to arXiv by ID would never fire. 211 were judged `no`.
    Of the 27 judged `yes`, at least 6 are second records of pool papers, found by an arXiv title search: rows 124, 995,
    1007, 1015, 1126 and 1131. The rest are mostly older work not on arXiv, and a few look on topic (rows 238, 1281).
  - `E27` — adopted. The refusal in `assign.py reject` is the enforcement; the doc line explains it.
  - `E28`, `E29`, `E30`, `E33` — adopted as proposed.
  - `Guards` — adopted as listed under "Deterministic enforcement".
  - `Runner` — `runner.sh` launches `claude -p` without the user's own token-saving layers: with `ANTHROPIC_BASE_URL`
    unset, so the `headroom` proxy is out of the path, and with `--setting-sources project,local`, so the user's `rtk`
    hook does not load. It refuses to start without `S2_API_KEY`. Why: `headroom` compresses what the model reads, `Read`
    included, which no guard can undo; and `rtk` rewrites commands after a guard or a reviewer has seen them, which
    leaves `E22` open and, on 2026-11-11, stopped auto mode from clearing a call in the auditor's own session. Whether
    Asta's MCP server still loads under `--setting-sources project,local` is `UNVERIFIED`, and tested before the launch.
    Token efficiency waits until the pipeline runs end to end (`docs/roadmap.md`).
  - `E21` — the comparison of relevance and bulk search runs as a side probe on iteration 3's themes; `collect` stays on
    the bulk endpoint, so that a change in the pool traces to this iteration's fixes alone.

- `Built, 2026-11-11 and 2026-11-12`, on the branch `audit/model-collapse-pool-3`; lint and tests pass (223 tests):
  - `4087de5` the decisions above; `20e7c38` the scripts require `S2_API_KEY` (`v0.2.0`'s key, now failing loudly).
  - `E24` (`f91fcbd`): records of one paper matched by ID or title in `collect`, `fringe.py` and against `rejected.md`,
    whose rows now carry titles. `E27` (`d4b31c9`): `assign.py reject` refuses a second record of a pool paper.
  - `E26` (`42de23d`): the `survey-screen` agent type, with no Asta, WebSearch or WebFetch; no-abstract candidates
    left off the sheets and counted as `no abstract`; "left out" renamed "not put on the sheet", so that it is not
    read as a pool paper outside the coreset.
  - `E25` (`7b7aa54`): `expand.py verdicts` and `fringe.py verdicts`, and the "Reconcile" rows and brief. The same
    commit fixes the docs of `E28`, `E29`, `E30` and `E33` as proposed.
  - `Guards` and `Runner` (`259eb48`): `deeper_research/guard.py`, a `PreToolUse` and a `SubagentStop` hook, logging
    every refusal to `.claude/guard.jsonl`, which `runner.sh collect <topic> <log>` lists and copies out. Settled by a
    live test with `rtk` loaded: the guard sees the command as the agent wrote it, not `rtk`'s rewrite, and its `deny`
    wins. A live `survey-screen` agent was refused `curl`, and sent back once with its range unjudged. The other
    `UNVERIFIED` point, Asta under `--setting-sources project,local`: it does not load, since its entry is in the user
    scope of `~/.claude.json`; the runner now hands the session that entry alone (`--mcp-config`, `--strict-mcp-config`),
    and Asta loads (tested 2026-11-12). Reviewed by a separate agent: 13 findings, all fixed with tests. The main ones:
    the documented multi-line `printf` into `judge` was refused; commands inside `for`, `if` and `{ }` went unchecked;
    `/dev/stderr` counted as outside the repo; and shell `grep` or `jq .` could still read `graphs/` JSON whole.
  - Next: iteration 3 from `sim-checkpoint-model-collapse-plan`, with `E21`'s side probe. Its runner prompt
    (`.audits/runner-prompt.md`) is still to write for this iteration, and `runner.sh collect` takes the log's path.

### Result

Not converged: `E24` is `silent` and `E25`–`E30`, `E33` are `guess`. Confirmed fixed from iteration 1: `E16`–`E18`
(every verdict through `judge`, no own scripts, contexts at 62k–89k against 448k), `E15` (abstracts on the sheet) and
`E20` (the work is fixed by script). The fixes go to iteration 3, which runs the segment again from the checkpoint.

## Iteration 3

### Run

- `Runner` — headless `claude -p`, session `3807ef8f-0eda-4a49-b904-491319aeb59e`, the first run without the user's
  settings, `rtk` hook and `headroom` proxy, with `S2_API_KEY` and the guards on. Prompt: `runs/pool-3.prompt.md`, the
  same as iteration 2's. Steering: none at launch; three halt decisions, below.
- `From` — checkpoint `sim-checkpoint-model-collapse-plan` (`748c7a5`), restored for the topic's files only; the code
  and docs at `e4ab5d4`. The checkpoint's step 0 record predates the key: its `Preflight` line reads `Graph API ok
  (429, busy)`, which `G0`'s test still passes. The pass is dated 2026-10-12 and ran on 2026-11-12.
- `First leg` (43 min, 15:25–16:08 UTC) — Orient (25 min): 67 pool papers, 10 rejections, 13 themes, 20 frontier
  candidates, recency window 2026-05-12 to 2026-11-12. `collect`: 1,172 rows; not on the sheet 58 in the pool, 6
  rejected, 12 another record, 305 no abstract. 12 screening agents in parallel: 4 finished their ranges; 8 had their
  multi-line `printf … | judge` call denied by Claude Code's permission check, not the guard, and stopped with `STOP:`
  (`E35`). 5 rows whose abstract is `,` stayed unjudged (`E34`): halted on `H3`, `pending`. Report:
  `runs/pool-3a-report.md`.
- `Decision 1`, the user's, 2026-11-12 — narrow fixes, not a reassessment of the segment (the rule of "Iterating a
  segment" for blockers caused by the last fixes, waived by the user): an abstract with no letter is none; an arXiv DOI
  gives the arXiv ID and the arXiv record's abstract; failing both, Semantic Scholar's `tldr`, labelled (`E34`, `E36`;
  under "Fixes"). The user asked first for `printf` on `runner.sh`'s allowlist; a test session showed that the rule does
  not admit the multi-line form while the one-line form runs without it, so the allowlist was left as it was and the
  docs' example became one line (`E35`). Steering (`runs/pool-3b.prompt.md`): the fixed scripts and docs copied into the
  scratch copy; the five rows taken off the sheet and counted under `no abstract`, and the rows after them renumbered,
  as the fixed `collect` would have written them; two rows given the arXiv IDs their DOIs carry. The script:
  `/tmp/e26-arxiv-probe/steer.py`, not kept.
- `Second leg` (4 min) — 8 screening agents, one-line `judge` calls, none refused; every row judged. Halted on `H3`
  again: row 730 also had `,` as its abstract, and its agent judged it `yes` from the title (`E38`). The auditor's
  error: the six comma records were counted (`6x ,`) but only the runner's list of five was removed. Report:
  `runs/pool-3b-report.md`.
- `Decision 2`, the user's — row 730 off the sheet in the same way (`runs/pool-3c.prompt.md`); the auditor checked
  that no abstract cell without a letter was left.
- `Third leg` (18 min) — Reconcile (6 min): 7 groups split across ranges, 14 rows re-judged, 7 each way, 2 groups
  `undecided (in)`. `add-expand` added 134; the pool fetch, 201. `fringe collect` crashed on a DNS failure past its
  retries; halted on `H3` (`E39`). Report: `runs/pool-3c-report.md`.
- `Decision 3`, the user's — a passing outage: rerun (`runs/pool-3d.prompt.md`). The network answered again.
- `Fourth leg` (14 min) — `fringe collect`: 117 candidates (hidden 57, new 60), 2 with no abstract, row 102 shown by
  its `tldr`; 2 blind screening agents; a blind Reconcile, 2 groups `undecided (in)`, 4 rows re-judged; `add-fringe`
  21; fetch, 222 papers, 182 with an arXiv ID; `G1` passed. Report: `runs/pool-3-report.md`.
- `Cost` — $27.26 (`total_cost_usd`, cumulative over four legs), about 79 min of running; 1.94M dispatch tokens by the
  runner's count. Dispatches: Orient 163619; first-round screening agents 39070–91444 (the 8 refused ones
  39070–68416); second-round 69835–94071; Reconcile, expansion sheet 167499 (76 tool uses, 6 min); fringe screening
  86108 and 38457; Reconcile, fringe sheet 67314.
- `Collected` — `runner.sh collect`: nothing written outside the topic's files but the auditor's own steering copies,
  identical to the repo's. `--gate G1` passes in the repo. The plain check passes in the copy; in the repo it fails
  `pool papers removed since the last commit`, since the repo's last commit holds iteration 2's pool: an artifact of
  where it runs, not a finding.
- `Guards` — 16 refusals (`runs/pool-3-guard.jsonl`): 1 `shell-read` (Orient's `cat` of the input), 9 `screen-shell`
  (`grep | head`, `wc`, `awk`, `cut` on docs and sheets), 6 `screen-unjudged` (the agents of `E35`, sent back once
  each). No guard error.

### Findings

- `E34` — `blocker`. Semantic Scholar gives the abstract `,` for some papers: six records here. `E26`'s test, an empty
  string, let them through, and six rows reached the sheet. The spec forbids screening them and editing the sheet, so
  the runner halted, twice. Caused by `E26`'s fix.
- `E35` — `blocker`, in the harness and the docs. The `judge` example in `docs/tooling.md`, a `printf` split across
  lines with `\`, needs the user's approval in Claude Code, whatever the allow rules say (tested with `Bash(printf:*)`
  added: still refused); the same command on one line runs under the runner's allowlist. 8 of 12 agents stopped with
  nothing written. It surfaced now because the runner loads no user settings (`E22`): the allowlist is the only rule.
- `E36` — `silent`. Records that carry arXiv's DOI (`10.48550/arXiv.<id>`) but no `ArXiv` ID and no abstract are
  second records of arXiv papers. `collect` counted them `no abstract`, and its ID test did not tie them to their arXiv
  records. 19 of the 311 abstract-less records here; at least two on-topic papers were lost to the pass, `2407.04503`
  and `2410.15234`, in neither the pool, the sheet nor `rejected.md`. Nothing in the run flagged it. It also explains
  `E24`'s known limit (`2406.07515`, `2407.04503`).
- `E37` — `guess`. No halt fits two of the stops. A collector that wrote rows the spec forbids: the runner took `H3`, a
  script that fails, as the nearest. A permission denial: the 8 agents' `STOP:` lines read `H3`, "no halt ID fits" and
  "permission-denied", and the runner folded them into one `H3`.
- `E38` — `guess`. The `survey-screen` definition says the guard "sends you back to work if you stop with a row of your
  range unjudged", and only later, for halt conditions, that a report may begin `STOP:`. The 701–800 agent read the
  first as forbidding a stop, and judged row 730 `yes` from its title, which the spec forbids; it said so in its report.
  The guard did not fire: the agent anticipated it.
- `E39` — `guess`. `fringe collect` has no rerun rule after a network failure; `expand collect` has one. The runner
  halted where another might have rerun.
- `E40` — `guess`. Each sheet is reconciled alone, so the same scope question is settled differently on the two:
  feedback loops of predictive models (performative prediction, recommenders) are out throughout the expansion sheet
  and `undecided (in)` on the fringe sheet; measurements of how much text is AI-generated are `undecided (in)` on the
  expansion sheet and out on the fringe sheet. Four groups are left `undecided` for the input: those two, one round of
  training on generated data studied for what it does to the model, and one-step distillation that narrows a
  distribution. `E25`'s reconcile settles splits within a sheet, as designed.
- `E41` — `guess`. Rows 999 and 1000 carry a reference list as their abstract; it cites "Self-consuming generative
  models go MAD", which is likely how the theme search matched them. Their agent judged both `yes` by "borderline is
  in", and named them the likeliest wrong inclusions. Both are in the pool. The no-letter test cannot catch this.
- `E42` — `guess`. The runner reported the recency window's end as a guess: the pass is dated 2026-10-12, the queries
  ran 2026-11-12, and it took the latter, as `E28`'s fix says. The mismatch comes from the checkpoint's old pass date,
  not from a real pass.
- `E43` — `minor`. The runner reran `expand collect` and `add-expand` only to see the head of their printouts; both were
  no-ops on the files. It reported both.
- `E44` — `minor`. 10 guard refusals of the kind `E31` was about: screening agents reached for `grep | head`, `wc`,
  `awk` or `cut` to find doc headings and row lines, and Orient for `cat` on the input. Each recovered with Grep or
  Read.
- `E45` — `minor`. `add-expand` recorded 1,031 rejections for 1,032 `no` rows without saying why. Here two rows were
  records of `2403.02990` (rows 776 and 868), the second left on the sheet by the auditor's steering, which set its
  arXiv ID but did not take the row off as the fixed `collect` would have.

The fixes of iteration 2, as exercised:

- `E24` — exercised: 12 second records kept off the expansion sheet, 1 off the fringe sheet. Its gap is `E36`.
- `E25` — exercised on both sheets; worked within a sheet (`E40`).
- `E26` — exercised: no screening agent called Asta, WebSearch or WebFetch; no-abstract counts stated (311 and 2). Its
  test was too literal (`E34`).
- `E27` — not exercised: no rejection reads "not out of scope", and no refusal of `assign.py reject` was visible.
- `E28` — exercised: the window ends on the query day; frontier candidates dated by their first arXiv version, as the
  ID gives it.
- `E29` — exercised: each `Halts` sentence lists the rows its halt left undone.
- `E30` — not exercised: no `no` for a pool paper.
- `E33` — exercised: Orient met one "Title match not found" and logged `Errored queries: none`.
- `Guards` — 16 refusals, all logged; the `SubagentStop` check sent back the 6 agents of `E35` once each.

Spot checks:

- Screening verdicts, a random sample (seed 20261112) of 10 `yes` and 10 `no` rows from the expansion sheet after
  Reconcile, each judged against its whole abstract on the sheet: 20 checked, 1 wrong. All 10 rejections are right.
  Of the inclusions, row 521 ("Methodology for Evaluating the Occurrence, Multiplication, and Spread of Errors in AI
  Models") has no training on generated data: its reason, "mechanism unclear, borderline", stretches "borderline is
  in". Rows 569 and 1035 are borderline and defensible.
- The recency window and frontier dating: 3 checked, 0 wrong. `CorpusId:286833714`, dated 2026-03-24, is a frontier
  candidate as "named as current" by May press coverage (`docs/process.md`, "Step 1: orient"); `2606.05168` and
  `2608.21366` fall inside the window by their first arXiv versions.
- Abstract cells: none without a letter on either sheet after the fix, by script.
- `E21`'s side probe (`runs/pool-3-e21-probe.py`, `.json`, `.log`): both searches on the 13 themes, run after
  `collect`; one theme's bulk search failed past its retries, so 12 compared. Both endpoints met frequent 429s with the
  key. Per theme, the two shared 0–14 of 50. Of the results the pass saw, bulk's were in the pool or judged `yes` 49
  of 233 times, relevance's 67 of 94; of relevance's own (not in bulk's), 31 of 33. Relevance search also returned 459
  papers the pass never saw; a sample of 20 (seed 20261112), judged by the auditor against their abstracts: 0 in scope
  (about 15% at most, by the rule of three; `UNVERIFIED`). Its totals run to millions: it matches a theme's words
  apart. The upshot: relevance ranks better, but the pass found its in-scope papers by other routes; bulk loses nothing
  visible here, on one topic.

### Fixes

- `E34`, `E36` — decided by the user, 2026-11-12: an abstract with no letter is none; a record with arXiv's DOI has
  that arXiv ID (`check.arxiv_of`), so the second-record and pool tests catch it; a paper with no abstract takes its
  arXiv record's, fetched by `ARXIV:<id>`; failing that, Semantic Scholar's `tldr`, labelled `TLDR (Semantic Scholar's
  model-written summary; the paper has no abstract):` on the sheet; with none, `no abstract` as before. Not adopted:
  an arXiv title search (1 match in 20, likely false), Crossref by DOI (10 of 30, mostly old off-topic papers, and a
  new service), and model summaries of the paper (no text to summarize for most; 1–2M tokens). Built in
  `deeper_research/{check,screen,expand,fringe}.py` with tests (224 pass); reviewed by a separate agent: no
  correctness bug; an upper-case DOI fixed, and three test gaps filled. Docs: `docs/process.md`, "Screening for
  scope"; `docs/tooling.md`, "Expansion candidates" and "Screening sheets"; `docs/formats.md`, `Expansion`;
  `docs/external_services.md`; `.claude/agents/survey-screen.md`. Orientation's handling of an abstract-less paper
  (Open work) is unchanged.
- `E35` — the `judge` example in `docs/tooling.md`, and `.claude/agents/survey-screen.md`, now say to keep the command
  on one line, and why. `runner.sh` unchanged.
- `E37`–`E45` and `E21` — decided by the user, 2026-11-12, each on the auditor's recommendation but `E41`. Code in
  `deeper_research/{screen,assign,expand,fringe}.py` with tests (224 pass), reviewed by a separate agent: one bug, the
  citation-list opener taking "Recently, A. Smith, …" for an author, fixed by requiring the comma after the initials; the
  conflict rows added to `add-expand`'s count; three test gaps filled.
  - `E37` — `H3` (`docs/process.md`, "When a pass ends") covers a script or tool call that fails, or writes what the spec
    forbids, with no allowed action to repair it: a permission denial and a row that may not be judged among its
    examples, and a guard's refusal named as not `H3`. One halt, no new IDs.
  - `E38` — `.claude/agents/survey-screen.md`, beside the guard: a report that begins `STOP:` ends the job whatever the
    guard says, and a row the spec forbids judging is a reason to stop, never to judge it from its title. The guard
    already let such a report through (`deeper_research/guard.py`, `stop`); no code.
  - `E39` — the rerun rule moved into `H3`: a script that fails on the network after its retries is run once more, and a
    second failure halts. Every fetching script reruns safely (`expand`, `pool`, `graph` and `fulltext` keep what they
    fetched; `fringe collect` writes nothing until it ends). Deleted from the `expand collect` row; stated in
    `docs/external_services.md` and `docs/dispatch.md`.
  - `E40` — the input (`inputs/model-collapse.md`): a single round of training on generated data stays out unless its
    main finding is how the trained model's distribution narrows, loses its tails or drifts (one generation of the loop,
    in); measurements of how much of the text a model might train on is AI-generated are in, as a sentence of the
    `Topic`, since `Clustering` has only `expect` and `exclude`; feedback loops of predictive or recommender models are
    out. The spec: the fringe sheet's Reconcile, and every Reconcile of step 3, prints both sheets' verdicts and takes
    the other sheet's as precedent; a group judged both ways across the sheets is flagged even when each sheet is
    uniform (`docs/process.md`, "Reconciling the verdicts" and the order of operations; `docs/dispatch.md`,
    "Reconciling"). Not chosen: handing over only the expansion sheet's `Reconciliation` line, which would have missed
    performative prediction, never split on that sheet; one Reconcile after both sheets, which reorders step 2. No code:
    the guard already lets a `survey-screen` agent print either sheet's verdicts.
  - `E41` — the user's choice over the auditor's "no change": an abstract cell that opens with a reference list counts
    as none (`screen.citation_list`: an opening `[1]`, or `Surname, I.,` with three authors in citation form in the
    first 400 characters), so the record falls back to its arXiv record, then its labelled `tldr`. Over the 1,413
    distinct abstracts under `graphs/`, it flags the two rows of `E41` and nothing else. They are rows 998 and 999 on
    the sheet as it stands: the runner's 999 and 1000 predate the second renumbering (`E38`'s row 730). Known misses, the
    cheap direction: initials first, a numbered `1.`, a non-ASCII or lower-case surname.
  - `E42` — the step 0 refresh, below under iteration 4's "Run".
  - `E43` — no change; reported by the runner itself.
  - `E44` — the two examples in `.claude/agents/survey-screen.md` are Grep tool calls rather than shell lines, and it
    says never to pipe into `head`, `wc`, `awk` or `cut`. Orient's `cat` is left to the guard.
  - `E45` — `add-expand` prints the `no` rows it did not record, by cause: already in `rejected.md`, another row of a
    paper just recorded, no ID, or in the pool; with the recorded ones they add up to the `no` rows.
  - `E21` — keep `collect` on the bulk endpoint; the comparison is recorded above and in `docs/roadmap.md`.
- Docs, before → after: `docs/process.md` 85822 → 86810 B, `docs/dispatch.md` 21253 → 21360 B, `docs/tooling.md`
  41845 → 42190 B, `docs/external_services.md` 20658 → 20798 B, `.claude/agents/survey-screen.md` 3642 → 4021 B;
  `inputs/model-collapse.md` 3559 → 4121 B.

### Result

Not converged: `E34` and `E35` are `blocker`, `E36` is `silent`, and `E37`–`E42` are `guess`. Confirmed fixed from
iteration 2: `E24` within its limit (now `E36`), `E26`'s blind screening, `E28`, `E29`, `E33`, and `E25` within a
sheet. Not exercised: `E27`, `E30`. The fixes go to iteration 4, from the refreshed checkpoint.

## Iteration 4

### Run

- `Runner` — headless `claude -p`, session `4a16cbad-f954-4d6b-b7c6-34a67ef992d2`, without the user's settings, `rtk`
  hook and `headroom` proxy, with `S2_API_KEY` and the guards on. Prompt: `runs/pool-4.prompt.md`, the same as
  iteration 3's. Steering: none.
- `From` — checkpoint `sim-checkpoint-model-collapse-plan`, moved to `7787975` by the step 0 refresh (`E42`): the pass
  dated 2026-11-12, the preflight rerun with today's scripts and the key (`Graph API ok (key)`; Preflight dispatch 40755
  tokens, 17 tool uses, 435 s, by the auditor), `G0` passed, and the input with `E40`'s rulings. The code and docs at
  `c849093`. `G0` first failed in the repo on the two checks against the last commit, which held iteration 3's pool;
  committing the refreshed state first (`5e936b8`) cleared them. Iteration 3's sheets and survey are in
  `runs/pool-3-state/`.
- `First leg` (23 min, 18:23–18:46 UTC−5, 36 turns) — Orient (16 min): 72 pool papers, 11 frontier candidates, recency
  window 2026-05-12 to 2026-11-12. `collect`: 1,273 rows. 13 screening agents in parallel; all 13 stopped on the
  account's 5-hour usage limit (`usage_limit_reached`), with 150 rows judged (x01–x25 of six blocks). Not a halt: the
  work on disk was intact (`E32`).
- `Second leg` (resumed after the reset, about 20:50–21:13; the JSON's `duration_ms` reads 346 s, which cannot cover the
  dispatches it made, `UNVERIFIED` why; 14 turns) — prompt `runs/pool-4b.prompt.md`, which restates the state only. 13
  fresh screening agents, six of them on narrowed ranges (`E46`); Reconcile, 8 groups, 17 rows re-judged; `add-expand`
  141 added, 1,132 rejections; fetch, 213 papers; `fringe collect`, 117 candidates (hidden 57, new 60); 2 blind
  screening agents; a blind Reconcile, 3 groups, no row changed (`E48`); `add-fringe` 22; fetch, a 429 past the retries,
  rerun once as `H3` now says, 235 papers, 194 with an arXiv ID; `G1` passed. Report: `runs/pool-4-report.md`.
- `Cost` — $22.30 (`total_cost_usd`, cumulative over the two legs); about 46 min of running. Dispatches: Orient 156881;
  the 13 first-round screening agents unreported (`E47`); second round 63474–88966 (the six narrowed ones, 75 rows each,
  63474–73558); Reconcile, expansion sheet 180325 (84 tool uses, 5 min 12 s, 1,273 rows); fringe screening 63292 and
  61718; Reconcile, fringe sheet 63405 (26 tool uses), against iteration 3's 67314 without the expansion sheet.
- `Collected` — `runner.sh collect`: nothing written outside the topic's files. `--gate G1` and the plain check pass in
  the repo.
- `Guards` — 3 refusals (`runs/pool-4-guard.jsonl`): Orient's `cat` of the input (`shell-read`), the main session's
  `sed` on the survey (`shell-read`), and its shell loop of `grep` over `pool.json` (`read-json`). The harness also
  refused two of its commands with shell loop variables. No screening agent was refused (iteration 3: 9). No guard
  error.

### Findings

- `E46` — `guess`. The Screening brief does not say how to resume a block whose agent stopped partway. The runner
  narrowed each new agent's `Scope:` line to the rows still unjudged (`rows 26–100`), and told it the earlier rows were
  not its own. The 150 rows judged by the stopped agents were seen again only by the Reconcile, and their agents' reports,
  with the rows they were unsure about, are lost.
- `E47` — `guess`. `Tokens` has no form for a dispatch that ended without a count. The 13 stopped agents have no entry,
  so the line understates the pass's spend; the runner said so in its report, not in the log.
- `E48` — `guess`. The fringe sheet's Reconcile wrote conditional decisions, "-> in only when the main finding is
  narrowing or lost coverage (77 in; 6, 21, 68, 90 out)" and "-> in when …, out when …", not one of
  `in | out | undecided (in)` (`docs/formats.md`). Each names a broad kind of paper and splits it by a condition, where
  the spec's grouping would make two groups, each with one decision. The runner pasted them as returned; `check.py`
  accepts the line. The input's own conditional `exclude` entry (`E40`) is the likely model for the form.
- `E49` — `minor`. `deeper_research/expand.py verdicts … | head` prints a `BrokenPipeError` traceback when `head`
  closes the pipe. The runner judged it harmless, not `H3`.
- `E50` — `minor`. Two agents' reports miscounted against the sheet: the expansion Reconcile's prose named 9 split
  questions and its line 8; the fringe 60–117 agent reported 19 `yes` where the sheet holds 14. The runner took the
  sheet as the record.
- `E51` — `minor`. The runner read only the tail of `add-expand`'s printout; a list for Open work prints above it.
  Nothing was missed here: no in-scope candidate lacked an ID or an embedding (the fetch says so).
- `E52` — `minor`. 3 guard refusals and 2 harness refusals, each followed by a recovery: Orient's `cat` of the input
  recurred (left to the guard by `E44`); the main session's `sed`, and shell loops over JSON.

The fixes of iteration 3, as exercised:

- `E34`, `E36` and `E41`, the abstract chain — exercised: `no abstract` 130 on the expansion side (iteration 3: 311),
  `another record` 24 (12); `TLDR` cells on 147 expansion rows (2 `yes`) and 6 fringe rows (2 `yes`); no abstract cell
  without a letter or opening with a reference list on either sheet, by script. Whether `collect` caught any reference
  list is not recorded (`UNVERIFIED`). `2410.15234` is in the pool; `2407.04503` reached the sheet (row 623) and was
  reconciled out with iterated generation chains with no model retrained, as iteration 3's Reconcile decided that kind:
  `E36` called it on-topic, which was too strong.
- `E35` — exercised: no `judge` call refused.
- `E37`, `E38` — not exercised: no forbidden write, no row that may not be judged.
- `E39` — exercised: `pool.py`'s 429 past its retries was rerun once, and passed.
- `E40` — exercised. The input's rulings held on both sheets: measurements of generated text in on both (expansion rows
  378, 579, 631, 811; fringe rows 25, 38, 69, 79, `no` in iteration 3); predictive and recommender feedback loops out
  on both (row 437, `yes`, is an LLM retrained on its own outputs). No group `undecided`. The fringe Reconcile printed
  the expansion sheet's verdicts and searched them for its groups' kinds (its transcript), at no rise in tokens.
- `E42` — exercised: the pass date and the query day agree; no guess on the window.
- `E44` — exercised: no screening agent reached for a shell pipe (iteration 3: 9 refusals). Orient's `cat` recurred.
- `E45` — not exercised: every `no` was recorded (1,132 of 1,132), so there was nothing to count.
- `E27`, `E30` — not exercised, a third time.

Spot checks:

- Screening verdicts, a random sample (seed 20261112) of 10 `yes` and 10 `no` rows from the expansion sheet after
  Reconcile, each judged against its abstract on the sheet: 20 checked, 0 wrong. All 10 rejections are right. Of the
  inclusions, four are borderline and defensible by "Borderline is in": row 422 (a humanities paper, judged from its
  `tldr` alone), 502 (AI-associated words in human speech, which stretches the `Topic`'s new sentence on measuring
  generated text), 753 (a chapter on text-to-image practice) and 820 (a review of on-policy self-distillation).
- Row 595 ("A Little Human Data Goes A Long Way"), which the runner flagged: one round of replacing human annotation
  with synthetic data, judged by task performance. Out is right by the input's `exclude` as the user ruled it (`E40`);
  that it bears on keeping real data in the mix is a scope question only the user can reopen.
- The recency window and frontier dating: 11 checked, 0 wrong. Ten carry arXiv IDs 2605–2610; `CorpusId:292022319` was
  published 2026-09-13 (Asta `get_paper`).

### Fixes

- `E46`–`E52` — decided by the user, 2026-11-13, as the auditor proposed. Code in `deeper_research/{gates,screen}.py`
  with tests (229 pass), reviewed by a separate agent: one bug, the new gate rule refusing a valid line whose scope
  question holds `->`, and three lines it let through (a `→` arrow, a condition after `rows changed:`, a non-list
  value); fixed by matching each quoted question to one well-formed decision, with three more faults and a fixture
  line that covers `undecided (in)`, a row list and a line wrapped mid-decision. The pipe test now asserts an empty
  stderr: the old failure printed no traceback.
  - `E46` — the Screening brief (`docs/dispatch.md`): a block whose agent stopped goes to a new agent with its `Scope:`
    narrowed to the rows still unjudged; the rows already judged stand, and the Reconcile sees them with the rest.
  - `E47` — `docs/formats.md`, `Tokens`: a dispatch that ended without a count is `<brief>: unreported`. `G5`'s
    `Tokens` pattern accepts it (`gates.TOKENS`); the fixture carries one.
  - `E48` — `docs/process.md`, "Reconciling the verdicts": a condition that splits a kind of paper makes two groups,
    each with one decision. A new `G1` rule, `g1.reconciliation` (`docs/gates.md`), refuses any other decision form;
    on iteration 4's line it refuses the three fringe decisions and accepts the eight expansion ones.
  - `E49` — `verdicts` exits 0, silently, when its reader closes the pipe.
  - `E50`, `E51`, `E52` — no change: the sheet is the record, nothing was missed, and the guard did its job.
- Docs, before → after: `docs/process.md` 86810 → 87063 B, `docs/dispatch.md` 21360 → 21787 B, `docs/formats.md`
  41047 → 41224 B, `docs/gates.md` 12373 → 12469 B.
- `The user's ruling on scope calls`, 2026-11-13: whether a given paper is in or out matters to the audit only where a
  decision breaks a rule or pattern the spec sets. From iteration 5 on, the auditor settles scope questions (an
  `undecided` group, a borderline paper such as row 595) as steering, recorded, and brings the user only decisions on
  rules, behaviour, the spec or the harness. The screening spot checks stay: they test whether verdicts follow the
  input.

### Result

Not converged: `E46`–`E48` are `guess`. None is `blocker` or `silent`, and the spot checks found no wrong verdict. `E46`
and `E47` arose from the usage-limit stop, which the spec has no words for; `E48` likely from the input's conditional
`exclude` entry (`E40`), a fix of the last round, so by "Iterating a segment" the user may prefer a reassessment over
another patch. Confirmed fixed: `E34`–`E36`, `E39`–`E42`, `E44`. Not exercised: `E27`, `E30`, `E37`, `E38`, `E45`.

## Iteration 5

### Run

- `Runner` — headless `claude -p`, session `057bf2c3-2dc6-4fcf-bfd1-75d707c7eca5`, as in iteration 4. Prompt:
  `runs/pool-5.prompt.md`, the same as iteration 4's. Steering: none.
- `From` — checkpoint `sim-checkpoint-model-collapse-plan` (`7787975`), the topic's files only; the code and docs at
  `976501e`.
- `First leg` (2026-11-13) — Orient: 60 pool papers, 11 frontier candidates; `collect`: 1,163 rows; 12 screening agents;
  Reconcile, 4 groups, 6 rows re-judged; `add-expand` 166 added, 997 rejections; fetch, 226 papers; `fringe collect`,
  117 candidates; 2 blind screening agents; the fringe Reconcile stopped on the account's usage limit after 16 tool uses,
  with no verdict changed. The JSON reports 1 turn and 922 ms for the leg, which cannot be its whole: a usage-limit stop
  seems to report only its last turn (`UNVERIFIED`).
- `Second leg` (2026-11-14, 16 turns, 256 s by the JSON) — prompt `runs/pool-5b.prompt.md`, the state only. A fresh
  fringe Reconcile: the iterated-learning group decided by the expansion sheet's precedent, 4 rows to `yes`;
  `add-fringe` 25; fetch, 251 papers, 200 with an arXiv ID; `G1` failed `g1.reconciliation`, the runner repaired the
  line's form (`E55`), and `G1` passed. Report: `runs/pool-5-report.md`.
- `Cost` — $19.57 (`total_cost_usd`, cumulative over the two legs). Dispatches: Orient 147432 (71 tool uses, 25 min);
  screening agents 74002–89188 (63 rows: 62799); Reconcile, expansion sheet 159303 (68 tool uses, 5 min 26 s, 1,163
  rows); fringe screening 62018 and 60837; fringe Reconcile 38142 when stopped, 70681 rerun (35 tool uses).
- `Collected` — `runner.sh collect`: nothing written outside the topic's files. `--gate G1` passes its own rules in the
  repo; the plain check fails only `pool papers removed since the last commit`, since the branch's last commit holds
  iteration 4's pool, as before.
- `Guards` — 1 refusal (`runs/pool-5-guard.jsonl`): Orient's `cat` of the survey (`shell-read`). The harness refused
  two of the main session's commands with shell variables (`$?`, a `for` loop). No screening agent refused.

### Findings

- `E53` — `guess`. Orient met its stopping rule, two consecutive queries with no new frontier candidate, at queries 8–9,
  and went on on purpose, to cover parts of the `Topic` it had not yet searched; that found two more frontier candidates,
  and it stopped after query 16. The rule as written would have stopped orientation early on this topic (`A1`).
- `E54` — `guess`, and the auditor's miss in iterations 3 and 4. `CorpusId:271448069`, the Nature version of seed
  `2305.17493` ("AI models collapse when trained on recursively generated data", 2024, 1,200 citations), is a pool paper
  beside its preprint. Semantic Scholar keeps it as a separate record, under another title, with no arXiv ID and no link
  to the preprint, so neither `check.same_title` nor `check.arxiv_of` can tie them. It was in the pool in iterations 3
  and 4 too; the runner flagged it this time and left it, since a merge is not its rows' decision. Two records of the
  seed split its citations and in-degree, which step 3 reads.
- `E55` — `guess`. The fringe Reconcile wrote `-> undecided (in), as decided on the expansion sheet, rows changed: …`.
  `g1.reconciliation` refused it (`E48`'s fix, working); the runner, which writes the line, cut the phrase and reran
  the gate, rather than taking `H9`. The phrase came with the cross-sheet precedent (`E40`).
- `E56` — `guess`. The stopped fringe Reconcile did return a count (38142). `E47`'s `unreported` covers a dispatch with
  no count, so the runner recorded it under a label of its own, `Reconciling fringe stopped by usage limit: 38142`.
- `E57` — `minor`, as in iteration 3. The expansion Reconcile returned two questions for the input under `Open work:`,
  for which Open work has no heading; the runner wrote neither, the `undecided` mark being the spec's trace.
- `E58` — `minor`. The runner read the resumed session's prompt as "wait for the 12 expansion screening agents, then
  reconcile", which `runs/pool-5b.prompt.md` does not say; where the text came from is `UNVERIFIED` (the resumed
  session's own context, likely). It followed the prompt's instruction to read the state from the files.
- `E59` — `minor`, the copy. `CLAUDE.md` names `tests/gates/` and a `pass/<topic>` branch; the copy has neither.

The fixes of iteration 4, as exercised:

- `E46` — not exercised as written: no screening block stopped partway. The stopped fringe Reconcile was rerun whole by
  a fresh agent, which the brief allows.
- `E47` — exercised, and too narrow (`E56`).
- `E48` — exercised: the gate refused a decision with extra words, and the line was repaired before `G1` passed
  (`E55`). The expansion Reconcile wrote its eight decisions in form.
- `E49` — not exercised: no `verdicts` call was piped.
- `E40`'s cross-sheet Reconcile — exercised: the fringe sheet decided the iterated-learning group as the expansion
  sheet had, 4 rows changed.
- `E27`, `E30`, `E37`, `E38`, `E45` — not exercised.

Spot checks:

- Screening verdicts, a random sample (seed 20261112) of 10 `yes` and 10 `no` rows from the expansion sheet after
  Reconcile: 20 checked, 0 wrong. Borderline and defensible: rows 409 (compensating creators to keep generated content
  out of training data) and 559 (degradation in iterative self-improvement, against the self-training exclusion).
- Scope calls, the auditor's by the user's ruling of 2026-11-13: the iterated-learning group stays `undecided (in)`, as
  "Borderline is in" says; rows 437 and 669, generated text accumulating in a retrieval corpus, stay in. Neither breaks a
  rule; no input change.

### Fixes

- `E53`–`E59` — decided by the user, 2026-11-14, each on the auditor's recommendation but `E54`.
  - `E53` — `docs/process.md`, "When to stop": orientation stops after two consecutive queries with no new frontier
    candidate, once every part of the input's `Topic` has had a query of its own.
  - `E54` — no change, the user's choice: a retitled, revised journal version is a paper of its own, and selection picks
    between the two. The auditor's recommendation was a note from matching authors.
  - `E55`, `E56` — the reassessment "Iterating a segment" asks for, as simplification rather than a new rule. `E55`: no
    change; the gate refused the line and its writer repaired it, which is the enforcement working. `E56`: `E47`'s
    sentence in `docs/formats.md` rewritten, not added to: a stopped dispatch is `<brief> stopped: <tokens>`, or
    `<brief> stopped: unreported` with no count; `docs/dispatch.md`'s pointer follows. `gates.TOKENS` already accepts
    both; the fixture's entry takes the new form. No separate review: the code change is a comment and a fixture line.
  - `E57`, `E58`, `E59` — no change.
- Docs, before → after: `docs/process.md` 87063 → 87368 B, `docs/dispatch.md` 21787 → 21791 B, `docs/formats.md`
  41224 → 41274 B.

### Result

Not converged: `E53`–`E56` are `guess`. None is `blocker`, and the spot checks found no wrong verdict. `E55` and `E56`
follow from iteration 4's fixes (`E48`, `E47`), so by "Iterating a segment" the next step for them is a reassessment
proposed to the user, not another patch. Confirmed fixed: `E48`'s gate, `E40`'s cross-sheet Reconcile.

## Iteration 6

### Run

- `Runner` — headless `claude -p`, session `8c8ff7b9-cccf-42bd-9bd2-c1ec90f3df86`. Prompt: `runs/pool-6.prompt.md`, the
  same as iteration 5's. Steering: none. A first launch, session `5d0b05cf-…`, was lost with the scratch copy when `/tmp`
  was cleared, probably by a restart of WSL (`UNVERIFIED`); its JSON is kept as `runs/pool-6-aborted.json` ($15.63, 5
  turns). Not an iteration; the copy was rebuilt and the run relaunched from the checkpoint.
- `From` — checkpoint `sim-checkpoint-model-collapse-plan` (`7787975`), the topic's files only; the code and docs at
  `ff41180`.
- `First leg` (2026-11-15, stopped on the usage limit) — Orient: 73 pool papers, 35 frontier candidates; `collect`:
  1,448 rows; 15 screening agents, 170 `yes`; the expansion Reconcile stopped on the limit, with 9 rows re-judged and
  its `Reconciliation` line not returned.
- `Second leg` (22 turns, 1,530 s) — prompt `runs/pool-6b.prompt.md`, the state only. It was scheduled for the reset on
  2026-11-16 but ran on 2026-11-18, the machine having slept (`UNVERIFIED`). A fresh Reconcile, handed the first one's
  re-judged rows (`E61`), finished the line: 7 groups, 6 `undecided (in)` and 1 `out`, 182 `yes`; `add-expand` 182
  added, 1,266 rejections; fetch, 255 papers. `fringe collect` failed twice on HTTP 429 with a traceback, and the
  runner halted at `H3` (`E60`).
- `Third leg` (2026-11-24, 14 turns, 267 s) — prompt `runs/pool-6c.prompt.md`, the user's decision on `H3` (continue)
  and nothing else; launched once the preflight's Graph API check answered without a 429. `fringe collect`, 114
  candidates; 2 blind screening agents, 20 `yes`; the fringe Reconcile, one group decided by the expansion sheet's
  precedent, row 14 to `yes`; `add-fringe` 21; fetch, 276 papers, 223 with an arXiv ID; `G1` passed first time.
  Report: `runs/pool-6-report.md`.
- `Cost` — $25.75 (`total_cost_usd`, cumulative over the three legs), plus the lost launch's $15.63. Dispatches: Orient
  192358 (68 tool uses, 28 min); screening agents 74936–85720 (48 rows: 47921); expansion Reconcile 174733 when stopped
  (81 tool uses; its 109 min include the wait on the limit, `UNVERIFIED`), 195255 finishing it (79 tool uses, 5 min 35
  s); fringe screening 81346 and 34986 (14 rows); fringe Reconcile 57027 (29 tool uses).
- `Collected` — `runner.sh collect`: nothing written outside the topic's files. `--gate G1` passes its own rules in the
  repo; the plain check fails only `pool papers removed since the last commit`, since the branch's last commit holds
  iteration 5's pool, as before.
- `Guards` — 1 refusal (`runs/pool-6-guard.jsonl`): Orient's `cat` of the input (`shell-read`), as in iterations 3–5. No
  screening agent refused.

### Findings

- `E60` — `blocker`, from outside the harness. `fringe collect` hit HTTP 429 on 2026-11-18, ran out of `net.py`'s
  retries (8 attempts, linear pauses of 5–35 s, about 140 s in all), and ended in an uncaught traceback, twice; `add-expand`
  and `pool.py` had needed long backoff the same day. The runner took `H3`, after the one rerun `E39`'s fix allows: the
  halt worked as designed. The auditor's probe of 2026-11-24 put the cause outside the harness: with this machine idle,
  the key got 429 on every request, keyed or not, on two endpoints, while a bogus key got 403, so the key was accepted
  and then throttled. Nothing else on the machine, in CI or in other local projects uses the key. The 429s cleared within
  minutes (the 11:09 CET preflight answered 200). Whether another user of the key or Semantic Scholar's own load caused
  it is `UNVERIFIED`; one request ID for their support: `b39cf468-c9a3-4c26-93b3-e152a7ef762d`, 2026-11-24 10:06:09
  GMT. The harness's part: a retry budget of about two minutes against throttling that lasts hours, and a traceback
  where `H3` wants a one-line cause.
- `E61` — `guess`. The expansion Reconcile stopped on the usage limit before returning its `Reconciliation` line.
  `docs/dispatch.md` says how to restart a stopped Screening block (`E46`'s fix) but not a stopped Reconcile. The runner
  found the 9 rows the stopped agent had re-judged from their reasons, and handed them to a fresh agent with the
  instruction to keep those decisions unless one contradicted the input; the fresh agent kept all six and re-judged 5
  more rows. A group the stopped agent decided with no row changed is lost from the line; the fresh agent would find it
  again only if it is still split.
- `E62` — `guess`. Orient ran the recency queries through Asta `search_papers_by_relevance` with a date filter. Step 1
  says "Run WebSearch …; In addition, run a set of recency queries", and names no tool for the second set. Asta's date
  filter is what a window wants; another agent might run them through WebSearch, which has none.
- `E63` — `minor`, recurring (iteration 4's measurements). Two of Orient's themes were broad: "linguistic diversity"
  matched 10,689 papers, and its 50 most-cited were linguistics and education; "machine-generated text detection"
  brought mostly detectors, which `exclude` rules out. About 100 of 1,448 rows, all rejected by screening.
- `E64` — `minor`, `E57` recurring. Screening rows 901–1000 flagged row 982, whose title does not match its abstract;
  the fringe Reconcile asked the user to rule on two `undecided` kinds of paper. Open work has no heading for either;
  the runner wrote neither.
- `E65` — `minor`. The runner's own small guesses, each within the spec: the `Halts` decision paraphrases the user's
  words; the 114 fringe rows split 100 and 14, not 57 and 57; `Tokens` names a block `Screening expand <a>-<b>`, the
  form iteration 5 used too.

The fixes of iteration 5, and earlier ones, as exercised:

- `E53` — exercised, and working: Orient stopped after two empty recency queries in a row, once every part of the
  `Topic` had had a query of its own. 35 frontier candidates, against 11 in iteration 5.
- `E56` — exercised: `Reconciling expand stopped: 174733` in `Tokens`; `G1` accepted it.
- `E39` — exercised: `fringe collect` was rerun once after the network failure, then halted.
- `E40`'s cross-sheet Reconcile — exercised again: the fringe sheet decided its one group by the expansion sheet's
  precedent.
- `E48` — exercised: both Reconciles wrote their decisions in form, and `G1` passed without a repair.
- `E46` — not exercised as written (no Screening block stopped); `E61` is its Reconcile counterpart.
- `E45` — not exercised: `add-expand` recorded a rejection for every `no` row, so its skip counts were all zero.
- `E27`, `E30`, `E37`, `E38`, `E49` — not exercised. `E54`'s second record of the seed, `CorpusId:271448069`, is in the
  pool again, as the user decided.

Spot checks:

- Screening verdicts, a random sample (seed 20261112) of 10 `yes` and 10 `no` rows from the expansion sheet after
  Reconcile: 20 checked, 0 wrong. Borderline and defensible: rows 472 (iterative RLHF, a reward model retrained on
  policy-generated data), 592 (a market model in which homogenized content feeds back into training) and 996 (fine-tuning
  on LLM-generated errors, one generation).
- Recency window: 2026-05-15 to 2026-11-15, ending the day the queries ran. All 35 frontier candidates fall inside it;
  `2608.21366`, dated 2026-03-20 by Semantic Scholar, by its first arXiv version, as step 1 says.
- Scope calls, the auditor's by the user's ruling of 2026-11-13: the six `undecided (in)` groups stand, as "Borderline
  is in" says; none breaks a rule. No input change.

### Fixes

- `E60`–`E62` — decided by the user, 2026-11-24, each on the auditor's recommendation.
  - `E60` — `deeper_research/net.py`. A transient failure is retried with a wait that doubles from 10 s up to 5 min. The
    user first chose a budget of about 30 minutes; the independent review found that the runner runs fetching scripts
    as foreground `Bash` calls with the tool's longest timeout, 10 minutes (as its transcript shows), so a longer budget
    would be cut off mid-wait and its message lost. The user then chose to wait as long as a call allows: the retries
    stop once the next wait would end more than 9 minutes after the script started. Then `GaveUpError`, a `URLError`
    so that the callers' handlers still catch it, and an `excepthook` that ends the script with one line naming the
    host, the attempts and the time, and saying to rerun once before `H3`. With the one rerun `E39` allows, about 18
    minutes of throttling pass before a halt. `docs/tooling.md` makes the runner's habit spec: one `Bash` call with
    `timeout: 600000`. The review's other findings fixed: the minutes count wall time, the hook chains to the one it
    replaced, and the tests cover a dropped connection and a timeout as well as a 429. A second review of the deadline
    found it gave up too early and too late; fixed: the first two retries are always made, so a script that has run
    past 9 minutes still waits out a moment's 429; the deadline counts the next request's timeout as well as the wait;
    the retry line no longer claims a count of retries left. Left as is: a failure that is not transient, such as a bad
    certificate, is retried too, now bounded by the deadline; a future test that lets a request fail without patching
    `net.STARTED` could give up early in a long test session. Tests: 7 new in `tests/test_net.py`; 238 pass.
  - `E61` — `docs/dispatch.md`, the Reconciling brief: a stopped agent's restart, as `E46`'s for Screening: the same
    brief for a new agent over the same rows; the rows it re-judged stand; `Tokens` marks it `stopped`. No hand-over.
  - `E62` — `docs/process.md`, step 1: the recency queries run through Asta `search_papers_by_relevance`, with its
    publication-date filter set to the window; the Orient brief in `docs/dispatch.md` says the same.
  - `E63`–`E65` — no change.
- The user's side of `E60`: an email to Semantic Scholar, sent 2026-11-24, with the probe's request IDs; and a roadmap
  item, "Alternatives to Semantic Scholar", not urgent.
- Docs, before → after: `docs/dispatch.md` 21791 → 22183 B, `docs/process.md` 87368 → 87472 B,
  `docs/external_services.md` 20798 → 20989 B, `docs/tooling.md` 42190 → 42545 B.

### Result

Not converged: `E60` is `blocker`, from outside the harness, and `E61` and `E62` are `guess`. None follows from
iteration 5's fixes, which all worked where exercised, so these are new proposals, not a reassessment. The spot checks
found no wrong verdict. Confirmed fixed: `E53`'s stopping rule, `E56`'s `stopped` form, `E39`'s rerun.

## Iteration 7

### Run

- `Runner` — headless `claude -p`, session `00eb4f6b-fe20-4b0f-8f05-e4a229342e3a`. Prompt: `runs/pool-7.prompt.md`, the
  same as iteration 6's. Steering: none beyond the user's two `H3` decisions. Launched by a loop that waited for the
  preflight's Graph API check to read `ok (key)` without `429`; each later leg was launched the same way.
- `From` — checkpoint `sim-checkpoint-model-collapse-plan` (`7787975`), the topic's files only; the code and docs at
  `7bba647`.
- `First leg` (2026-11-24, 30 turns, 93 min) — Orient: 71 pool papers, both seeds, 33 frontier candidates, stopped by its
  rule; `expand collect` failed twice on HTTP 429, each time in one line inside one `Bash` call (`E60`'s fix), and the
  runner halted at `H3`. Report kept as `runs/pool-7a-report.md`.
- `Second leg` (2026-11-24) — prompt `runs/pool-7b.prompt.md`, the user's decision (rerun `collect`) and nothing else.
  `collect` resumed and finished: 1,458 rows. 15 screening agents, all stopped on the account's usage limit, and the
  leg with them. The JSON reports only the last turn (`is_error`, 1 turn, 381 ms), as in iteration 5.
- `Third leg` (2026-11-24, 22 turns, 24 min) — prompt `runs/pool-7c.prompt.md`. The auditor's slip: the prompt said the
  second leg had stopped before its first turn, with nothing done, reading the JSON's one turn as the whole leg. The
  runner went by the sheets and the log, as the procedure says, and was not misled: 8 replacement agents for the 225
  unjudged rows (`E46`'s fix), the expansion Reconcile (6 groups, 12 rows changed, 192 `yes`), `add-expand` (one 429,
  then the one rerun allowed), fetch, 263 papers; then `fringe collect` failed twice on HTTP 429, `H3` again. Report
  kept as `runs/pool-7c-report.md`.
- `Fourth leg` (2026-11-25, 15 turns, 5 min) — prompt `runs/pool-7d.prompt.md`, the user's second decision (rerun
  `fringe collect`) and nothing else. 115 candidates; 2 blind screening agents; the fringe Reconcile, 2 groups, row 91
  to `no`, 17 `yes`; `add-fringe` 17; fetch, 280 papers, 227 with an arXiv ID; `G1` passed first time. Report:
  `runs/pool-7-report.md`.
- `Cost` — $28.41 (`total_cost_usd`, cumulative over the four legs). Dispatches: Orient 197283 (126 tool uses, 78 min);
  the 15 stopped screening agents unreported; replacement agents 39720–57271 for 25–50 rows; expansion Reconcile 188580
  (76 tool uses, 6 min); fringe screening 61187 and 58681 (58 and 57 rows); fringe Reconcile 89553 (40 tool uses).
- `Collected` — `runner.sh collect`: nothing written outside the topic's files. `--gate G1` passes its own rules in the
  repo; the plain check fails only `pool papers removed since the last commit`, since the branch's last commit holds
  iteration 6's pool, as before.
- `Guards` — 4 refusals (`runs/pool-7-guard.jsonl`), all in the first leg: Orient's `cat` of the input, as in iterations
  3–6; the runner's `cat` and `head` of pipeline files (`shell-read`); its redirect of `collect`'s output into `graphs/`
  (`write-graphs`). No screening agent refused.

### Findings

- `E66` — `blocker`, from outside the harness, `E60` recurring. Semantic Scholar's 429s halted the pass twice at `H3`:
  `expand collect` on 2026-11-24 and `fringe collect` on 2026-11-24/25, each after the one rerun allowed; `add-expand`
  needed its rerun too, and the Asta MCP server once failed to connect with a 429. Between legs the preflight read
  `429, busy` for hours with nothing of the audit's running. `E60`'s fix worked as designed: every failure ended in one
  line naming the host, the attempts and the minutes, inside one `Bash` call, and the runner reran once and halted. The
  remedy is outside this audit's fixes: the user's email to Semantic Scholar of 2026-11-24, and a local snapshot of its
  datasets (`docs/roadmap.md`, "Alternatives to Semantic Scholar"; the brief `design/s2-snapshot.md` on `feat/local`).
- `E67` — `minor`, `E57` and `E64` recurring. The expansion Reconcile returned an `Open work:` item asking the user to
  settle a group in the input (generated content fed back into generation with no model retrained: rows 677, 742, 1145,
  and Orient's `2608.22118`), and the fringe Reconcile one about expansion row 670 (below). The brief's `Returns` is the
  `Reconciliation` line alone, and the runner wrote neither item, reporting both: the `undecided (in)` mark is how the
  user is told.
- `E68` — `minor`. Expansion row 670 (DataSpinner, one round of curating synthetic data, collapse cited as motivation)
  is `no`, while 166, 787 and 1131, which the fringe Reconcile grouped with it, are `yes`. The expansion Reconcile did
  not group them; the fringe Reconcile decided the group `in` but could change only its own rows, as the brief says. So
  one borderline paper stays out where its group is in. The distinction 670's reason draws ("no generations") is
  defensible, so this is not a wrong verdict.
- `E69` — `minor`. The runner filtered a network script's output twice and hid its failure: `collect` piped through `tail`
  lost the exit code, and `fringe collect` filtered with `grep -v "HTTP 429"` dropped the one-line error, which names
  the 429. It caught both, from the missing output files, and ran the scripts bare from then on. `docs/tooling.md` says
  to run a fetching script in one `Bash` call, not that its output must not be filtered.
- `E70` — `minor`. `fringe collect` keeps the screening judgements across a rerun but refetches everything, while
  `expand collect` resumes where it stopped (the runner's observation; the code carries judgements over and has no
  fetch cache). Under throttling, a rerun repeats every request the failed run made.
- `E71` — `minor`. Small guesses, each within the spec: a replacement agent's brief carried one extra sentence; the
  fringe sheet split 58 and 57; the fringe Reconcile was told the expansion sheet is the earlier one, which its brief
  already says; Orient's `Orientation` line has a "resolution lookups" group, which the format has no place for; Orient
  rejected plainly unrelated titles (cell biology, physics, generative-model applications) without reading their
  abstracts; `Tokens` lists 15 agents `stopped: unreported`, so it understates the spend.

The fixes of iteration 6, and earlier ones, as exercised:

- `E60` — exercised, and working: five failures across three scripts, each one line inside a `Bash` call; two `H3`s.
- `E62` — exercised, and working: the recency queries ran through Asta `search_papers_by_relevance` with the window's
  date filter, as the `Orientation` line records.
- `E46` — exercised for the first time, and working: 8 replacement agents over the unjudged rows of the 15 stopped
  blocks, the judged rows standing; the Reconcile saw all of them.
- `E56` — exercised: `stopped: unreported` for each stopped agent; `G1` accepted it.
- `E39` — exercised: one rerun after each network failure, then `H3`.
- `E53` — exercised: Orient reports stopping by its rule; 33 frontier candidates.
- `E40`'s cross-sheet Reconcile — exercised: the fringe Reconcile read the expansion sheet's verdicts.
- `E61` — not exercised: no Reconcile stopped. `E45` — not exercised: 1,266 rejections for 1,266 `no` rows. `E27`,
  `E30`, `E37`, `E38`, `E49` — not exercised.
- `E63` — recurring, `minor`: the theme "model autophagy" brought cell-biology papers on autophagy, all rejected.

Spot checks:

- Screening verdicts, a random sample (seed 20261112) of 10 `yes` and 10 `no` rows from the expansion sheet after
  Reconcile (rows 378, 977, 376, 764, 1437, 461, 1122, 224, 437, 820; 841, 421, 1128, 1294, 493, 543, 1184, 1018, 1032,
  63): 20 checked, 0 wrong. Borderline and defensible: 977 (one-round LLM distillation data losing the tails), 224
  (iterative RLHF, as row 472 in iteration 6), 437 (self-improvement reversal), 764 (entropy collapse in feedback loops).
- Recency window: 2026-05-24 to 2026-11-24, ending the day the queries ran. 32 of 33 frontier candidates fall inside it,
  `2608.21366` by its first arXiv version as in iteration 6. `2510.16657` ("Escaping Model Collapse via Synthetic Data
  Verification", first version 2025-10-18) is outside; step 1 allows a frontier candidate "named as current by the
  sources orientation reads", and the verification theme is one the input's questions name, so it stands.
- Orient's rejections: the first 57 of the 175 it recorded, read by title and reason: none in doubt.
- Scope calls, the auditor's by the user's ruling of 2026-11-13: the `undecided (in)` group stands, as "Borderline is
  in" says; row 141 ("AI and the problem of knowledge collapse", human knowledge collapse, model collapse only an
  analogy) stays out; row 670 stays as the spec leaves it (`E68`). No input change.

### Result

Not converged: `E66` is `blocker`, from outside the harness. Every finding of the harness's own is `minor`, the spot
checks found no wrong verdict, and iteration 6's fixes worked where exercised. Confirmed fixed: `E60`'s one-line
failure within a call, `E62`'s recency tool, `E46`'s restart of a stopped Screening block.

The user's decision, 2026-11-25, on the auditor's recommendation: `pool` counts as converged on the harness's side,
`E66` recorded as from outside it. Iteration 7's end state, commit `0ec407d`, is tagged
`sim-checkpoint-model-collapse-pool`; the topic has no ignored files to copy at this stage. `pool` runs again on the
lab's snapshot of Semantic Scholar once one exists. `E67`–`E71`: no change.

## Whole-pass confirmation

The confirmation run's second segment (`plan.md`, "Whole-pass confirmation", for the setup), continuing the same
runner session from the pause after `G0`, on the local snapshot (release 2026-11-17).

### Run

- `Runner` — session `d252e906-4a55-448b-a34a-d149b36d05b1`, resumed by `runs/whole-1-go.prompt.md`. First leg: 28
  turns, about 69 minutes, stopped by the account's usage limit with the expansion Reconcile running
  (`runs/whole-1-pool.json`). Resumed by `runs/whole-1-pool-resume.prompt.md`, the auditor's note naming that row and
  the stopped-agent rule: 36 turns, about 11 minutes (`runs/whole-1-pool-2.json`). The session's cost through `G1`,
  $24.73 as the run reports it cumulatively. Report `runs/whole-1-pool-report.md`.
- `Rows` — Orient: 12 WebSearch and 16 Asta recency queries, 15 themes, both seeds, 33 frontier candidates, 81 pool
  papers, 7 papers that could not enter the pool (6 absent from the snapshot, 1 without an abstract). Expansion: 1323
  candidates from 35 start papers and 15 themes; 14 Screening agents, 180 `yes`; the Reconcile, stopped once and
  re-dispatched, decided 7 groups and changed 6 rows, 182 `yes`. Pool 260. Fringe: 117 candidates, 2 blind Screening
  agents and a blind Reconcile following the expansion sheet's precedent, 18 in. Pool 278, 226 with an arXiv ID. `G1`
  passed (checked again by the auditor in the copy). `Halts: none`.
- `Dispatches` — 19: Orient 232641 tokens (135 tool uses, 64 min); expansion Screening 46036–92126 per block, 1150927 in
  all; expansion Reconcile stopped 131447, again 168150; fringe Screening 88411 and 40246; fringe Reconcile 75380.
- `Collected` — nothing outside the topic's files. `Guards` — 2 refusals, a `head` on another topic's survey and an
  agent's `cat` chain (`runs/whole-1-pool-guard.jsonl`).

Fixes met: the stopped-agent rule (`E46`, `E61`): the stopped Reconcile left nothing, found so on disk, and was
re-dispatched whole, with a `stopped` `Tokens` entry. `E40`'s cross-sheet precedent: met. `E54`: the seed's Nature
record `CorpusId:271448069` is a pool paper beside its preprint again, as the user decided.

### Findings

No `blocker`, and no new `guess` in the spec's own rows. As the runner reported them:

- `guess`, carried: `E54` (above); the Reconcile's moves of rows 311 ("AI and the problem of knowledge collapse") and 544
  out, matching the auditor's earlier scope call on the same paper (iteration 7, row 141).
- `guess`, new and small: Orient flagged four pool papers that turn self-training into a correction signal under a model
  autophagy framing (`2408.16333`, `2510.03597`, `2609.35512`, `2611.41683`); no row reconciles orientation's own pool
  papers, so they stay in. The fringe Reconcile's question on LLM chains with no retraining had no Open work heading;
  its `undecided (in)` mark in the `Reconciliation` line records it. Each `Papers that could not enter the pool` item
  under a heading of its own, as Orient first wrote them.
- `minor`: a rerun of `expand.py collect` to see its head, harmless; `$?` and a shell loop refused; `rejected.md` not
  uniform on noise hits; the pass dated 2026-12-08 with its `G1` on 2026-12-09.

Spot checks:

- Screening verdicts, a random sample (seed 20261209) of 10 `yes` and 10 `no` rows from the expansion sheet after
  Reconcile (rows 57, 361, 412, 439, 441, 522, 546, 562, 598, 697, 739, 792, 840, 883, 1011, 1047, 1087, 1128, 1130,
  1314), judged blind by an agent from the input alone (`/tmp/auditor-mc/whole/pool-blind.md`): 20 checked, 19 agree,
  0 wrong. Row 697 (video diffusion models covering only a subspace of their data, `yes`) is borderline both ways; the
  input's exception for a study whose main finding is how the distribution narrows, and "borderline is in", keep it.
- Recency window: 2026-06-08 to 2026-12-08, the day the queries ran. All 33 frontier candidates fall inside it,
  the seven without an arXiv ID by their Semantic Scholar dates (2026-06-30 to 2026-11-14).
- The borderline papers of the iterated runs: `2002.05715` and `2509.25135` are in the pool again.

### Result

Clean: no `blocker`, and no wrong verdict in the sample. Tagged `sim-confirm-model-collapse-pool`.

### Fixed after the run

- `E54` — `389fce5`, as the user approved on 2026-12-11: `deeper_research/assign.py merge <topic> <kept> <other>` merges
  a second record into the pool paper, as `docs/formats.md`, "Paper IDs", already asked, which no tool did. It keeps the
  arXiv record, records the other in `rejected.md` as merged, so the collectors leave it out and the `G1` gate reads it
  as the kept paper, and counts it as a removal toward a recluster (`E158`). Then, the user's decision of 2026-12-14 on
  the auditor's recommendation, replacing the ruling of 2026-11-14 (above): two records are one paper when they have the
  same authors and one is a later version of the other, retitled or not; they stay two when the later one makes a new
  contribution. `check.py` now notes a `CorpusId` record without an arXiv ID that shares at least two authors (or the
  only one) with an arXiv pool paper and whose SPECTER2 embedding is at least 0.95 similar; `pool.py` fetches author
  IDs. On this topic's pool, with author IDs fetched in memory, the note names five pairs: the seed and its Nature
  record, and three others whose titles and authors suggest a retitled venue version (`2505.08803`, `2407.01490`,
  `2410.12341`, each beside a `CorpusId` record; `UNVERIFIED` against the texts), and one likely follow-up paper
  (`2404.10496` and `CorpusId:284861474`, 0.961), the main session's to keep apart. Two arXiv papers of one group scored
  up to 0.979, which is why two arXiv IDs are never paired. Reviewed independently: `merge` and `remove` reached the
  network on an older pool, after editing the survey; the backfill could refetch a missing paper on every run; the note
  was silent on an older pool. All fixed. Record in `simulation.md`, "Fixes after the whole-pass run".
- `E54`, citations combined — the user's approval of 2026-12-14. A trial on a copy of this survey, the four pairs merged
  after the auditor checked each against its records (`2410.12341`'s `CorpusId` record is arXiv version 3, by its title
  on arXiv's page; "Spiral of Silence" and "Breaking the Spiral" kept apart, a new contribution), showed every gate
  passing but the seed's citations not combined: 196 pool papers cite it through either record, 115 through the arXiv
  one, and after the merge the anchor had 113. Now `merge` records the other record's Semantic Scholar ID as an alias of
  the kept one in `pool.json`, and `pool.py` reads every reference through the aliases, keeping the fetched references
  in `refs_fetched` so that an alias can be undone; the same trial then gave the seed 194 (196, less two merged records
  that cited it). Reviewed independently: a merge without `pool.json` went ahead with no alias; the fringe analysis read
  candidates' references raw; no undo, and a past clustering not recomputable from the file; all fixed, and `fringe.py
  collect` now counts the survey's pool papers only, not records that left it.
