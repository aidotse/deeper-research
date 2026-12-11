# Segment `coreset`

Step 4: selection per cluster (anchor, frontier, dissent), bridges, fringe selection, and `--gate G3`
(`docs/audits.md`, "Segments"). Starting state: checkpoint `sim-checkpoint-model-collapse-clusters` (`6a727ed`): the
survey through step 3, `G0`–`G2` passed, 284 pool papers in 4 named clusters, `recursive-training-theory`,
`image-self-consuming`, `llm-self-consuming` and `ai-text-prevalence`, all `high`. The ignored sheets and viewer are
copied in `runs/checkpoints/clusters/`. Spot checks (`docs/audits.md`, "Spot checks per segment"): every row, its role
against the role's definition, and each `dissent` quote against the paper's abstract.

Watch (from `simulation.md`, "Inherited, by segment"): the tabletop's guesses on the Bridges search, on a dissent paper
returned for the pool, and on parallel `Edit`s of one survey file; `P31`, a `high` cluster's central claim, which every
cluster here states. Also the mitigations theme the input expects, carried across clusters (`H7`'s decision), and
`image-self-consuming`, whose clusterwise score is 0.60.

## Iteration 1

### Run

- `Runner` — headless `claude -p`, session `b427842c-1f1a-4cf2-b4af-07fe93e3803b`. Prompt: `runs/coreset-1.prompt.md`,
  `clusters`'s prompt with the steps and gate changed to step 4 and `G3`. Steering: none.
- `From` — checkpoint `sim-checkpoint-model-collapse-clusters` (`6a727ed`); the code and docs at `2b28378`.
- `First leg` (18 turns, $2.50; the JSON reports 44 s, the last turns only) — the four Coreset blocks set up, `check`
  `OK`; two Selection agents dispatched in parallel, two clusters each. About 10 minutes after the runner's last turn,
  headless `claude -p` stopped both agents and exited, before either returned or wrote a row (`E86`). JSON:
  `runs/coreset-1.json`.
- `Second leg` (16 turns, 436 s; $9.69 cumulative) — resumed in the same session with a prompt that only restates the
  state (`runs/coreset-1b.prompt.md`), on `runner.sh` with the ceiling lifted (`530a57e`). The runner logged the stopped
  agents as `stopped: unreported`, dispatched the same two briefs to fresh agents, wrote the log's lines and Open work,
  skipped Bridges by its condition (no trading pair, no internally divided cluster), rewrote the sheets, dispatched
  Fringe selection, and passed `G3`. Report: `runs/coreset-1-report.md`, covering both legs.
- `Coreset` — 22 rows, all `abstract`: 5 `anchor` (two in `recursive-training-theory`), 4 `frontier`, 3 `dissent`, 10
  `fringe`; no `bridge`. `ai-text-prevalence` has no dissent, recorded under `Empty roles`.
- `Dispatches` — 5, 432960 tokens reported: Selection 179418 (54 tool uses, 20.8 min) and 160063 (53, 21.1 min); Fringe
  selection 93479 (26, 4.9 min); the two first-leg Selection agents `stopped: unreported`. All in the survey's `Tokens`
  line.
- `Collected` — `runner.sh collect`: nothing written outside the topic's files. `--gate G3` and the plain check passed in
  the repo at collection, before `E87`'s check was built.
- `Guards` — 8 refusals (`runs/coreset-1-guard.jsonl`): `sed`, `cat`, `grep` and `awk` reads of pipeline files by the
  runner and the Selection agents (`shell-read`, `own-program`); each logged, none blocking.

### Findings

- `E86` — `blocker`, in the harness. Headless `claude -p` stops its background agents 10 minutes after the session's last
  turn, so a Selection agent of about 20 minutes cannot finish. This is the mechanism behind `E32`'s "`claude -p`
  exiting while the runner waits for an agent's notification", which earlier segments met as lost legs.
- `E87` — `guess`. The Selection agent gave `recursive-training-theory` two anchors, `2305.17493` and `2404.01413`: the
  input's two seeds, one for each side of the replace-versus-accumulate debate, since the input asks for both sides.
  "Roles" says anchors come from in-degree, "usually the paper most cited", and neither it, "Sizing" nor `G3` says how
  many; the runner accepted it.
- `E88` — `guess`. A dissent search for `ai-text-prevalence` found `CorpusId:290638020` ("Lexical change is not a
  calibrated measure of LLM prevalence or its determinants", a PNAS 2026 letter), outside the pool and with no abstract.
  The spec sends a dissent paper outside the pool to the main session to add and assign; one with no abstract cannot be
  screened. The runner recorded it under Open work's `Papers that could not enter the pool`, by orientation's rule, and
  did not re-dispatch Selection. Its relevance rests on a WebFetch summary the agent marked `UNVERIFIED`.
- `E89` — `guess` (retagged in iteration 2; recorded first as `minor`). The runner's guesses within the spec: two Selection agents for four clusters ("a few blocks per
  agent"); two dissent rows their own agent called partial, `2605.29267` and `2605.01130`, accepted without re-judging,
  for verification to settle; its check on disk of 2 of the 4 blocks against the agents' reports, the counts alone for
  the rest.
- `E90` — `minor`. Small things: the stopped Selection agents replaced by fresh dispatches, the pattern the docs give for
  Screening and Reconciling, which `E86`'s fix should make rare; several Open work items under one heading joined by
  `; `, the form the line already had, which `docs/formats.md` does not show; no `Demotions` line on a first pass, as
  the format allows; transient 429s in `bib.py` and one Asta "connection closed" per Selection agent, each recovered on
  retry; the Fringe agent's `n/a` dimension cells, and its note that three fringe rows (`2507.14805`, `2610.23946`,
  `2509.25135`) are not recursive loops as their abstracts describe them, both left for step 5.

The watch items, as exercised: the Bridges search did not run, by its condition; a dissent paper returned for the pool
did, and met `E88`; the two Selection agents edited the survey in parallel, and the check found no conflict.

Spot checks:

- Every row's role against its definition: 22 rows, 22 checked, 0 wrong. Each anchor is its cluster's in-degree leader
  within the pool, `2404.01413` aside (`E87`); each frontier comes from the `Orientation` line's frontier candidates; all
  10 fringe rows are on `fringe-sheet.md`.
- Every dissent quote against the paper's abstract: 3 rows (`2505.19046`, `2605.29267`, `2605.01130`), each quote
  verbatim. `2605.01130` is a partial dissent: it measures behavioural traits, not diversity, and finds amplification
  under continual DPO. The auditor's call, as content: defensible, and it stands.
- `P31`: every cluster has a dissent search in `Dissent searches`, run against its central claim; three found a dissent.

### Fixes

- `E86` — decided by the user, 2026-11-25: `.audits/runner.sh` sets `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`, so
  headless `claude -p` waits on its background agents however long they run. Commit `530a57e`, before the second leg.
- `E87` — decided by the user, 2026-11-25: one anchor per cluster, the paper most cited within the pool; the other side
  of a debate stays a pool paper, for the coverage test. By script, as the user prefers: `deeper_research/check.py`'s
  plain check fails a cluster with more than one `anchor` row. `docs/process.md`, step 4's `anchor` bullet and
  "Sizing"; the Selection brief in `docs/dispatch.md`; `docs/tooling.md`'s list of checks. Test: subtest 6n in
  `tests/gates/test_behaviour.py`.
- `E88` — decided by the user, 2026-11-25: as in orientation, a dissent paper outside the pool with no abstract goes to
  Open work's `Papers that could not enter the pool` with reason `no abstract`; the slot stays as searched, and the
  `Dissent searches` entry names it. `docs/process.md`, step 4's dissent paragraph; the Selection brief's `For the
  pool:`; `docs/formats.md`'s `Papers that could not enter the pool` and `Dissent searches` notes.
- The independent review found no bug in the code, and the test fails without it. Taken from it: a merge on a return to
  step 3 can bring two anchors into one block, so that is now the return's open work, not `H9`, and only the more cited
  stays an anchor; step 5 may still replace an uncheckable anchor with a verifiable paper; the entry names the paper by
  ID and ends `-> none found`, and the main session records the empty slot under `Empty roles`, which `G3` reads; the
  order of operations' Select row now lists `For the pool:`; three spaces mdformat had left inside a code span; the
  "Sizing" sentence and the check's docstring reworded. Tests: 253 pass. Commit `35b631b`.
- `E87`, the review's open question — decided by the user, 2026-11-25, on the auditor's recommendation: the rule bars
  the other side of a debate from a second anchor only. It may still fill another role, such as `dissent`, on that
  role's own test. `docs/process.md`, step 4's `anchor` bullet.
- `E89`, `E90` — no change.
- Docs, before → after: `docs/process.md` 87715 → 88985 B, `docs/dispatch.md` 22183 → 22369 B, `docs/tooling.md` 42612
  → 42650 B, `docs/formats.md` 41274 → 41416 B.

### Result

Not converged: `E86` is `blocker`, and `E87`–`E89` are `guess` (`E89` as retagged in iteration 2). The collected survey now fails the plain check on
`recursive-training-theory`'s two anchors, as `E87`'s fix intends. Next: iteration 2 from the same checkpoint.

## Iteration 2

### Run

- `Runner` — headless `claude -p`, session `159bcf43-2652-4a19-852c-af7cdaa34024`. Prompt: `runs/coreset-2.prompt.md`,
  the same as iteration 1's. Steering: none.
- `From` — checkpoint `sim-checkpoint-model-collapse-clusters` (`6a727ed`); the code and docs at `40a60c2`, with `E86`'s,
  `E87`'s and `E88`'s fixes.
- `Outcome` — one leg, launched 17:25 CET once the preflight read `ok (key)`, report written 18:01: about 36 min. $7.88;
  the JSON reports only the last 2 turns (7 s), so the run's turns are lost (`UNVERIFIED`). Set up the blocks; two
  Selection agents in parallel, two clusters each; the log's lines and Open work; Bridges skipped by its condition;
  sheets; Fringe selection; `G3` passed. Report: `runs/coreset-2-report.md`.
- `Coreset` — 23 rows, all `abstract`: 4 `anchor`, one per cluster, each its cluster's in-degree leader; 4 `frontier`; 5
  `dissent` (two in `recursive-training-theory`); 10 `fringe`; no `bridge`. Every cluster has a dissent this time:
  `ai-text-prevalence`'s is `2510.07226`, which iteration 1's Selection agent had judged not dissent.
- `Dispatches` — 3, 417963 tokens: Selection 153601 (44 tool uses, 18.3 min) and 156859 (49, 26.4 min); Fringe
  selection 107503 (36, 7.0 min).
- `Collected` — `runner.sh collect`: nothing written outside the topic's files. `--gate G3` in the repo fails only on
  the rows changed since the last commit, which holds iteration 1's survey; the copy's own check passed.
- `Guards` — 4 refusals (`runs/coreset-2-guard.jsonl`): `sed`, `cat` and `head` reads of pipeline files (`shell-read`);
  each logged, none blocking.

### Findings

- `E91` — `guess`, `E89` recurring. The runner grouped four `high` clusters into two Selection agents, pairing the two
  whose boundary is least settled. `docs/dispatch.md`'s "a few blocks per agent, spreading the `high` ones" does not
  choose between two agents of two clusters and four of one when every cluster is `high`.
- `E92` — `guess`. The runner read `naming-sheet.md`'s first 12 lines, found no sub-cluster scores and no mark, and took
  the scores from the `Clustering rationale` instead (0.54, 0.30, 0.03 for `llm-self-consuming`): not divided. The sheet
  does list every sub-cluster's score and marks a divided cluster `(internally divided)` (`docs/tooling.md`), so the
  answer was right; the Selection brief says the sheet "marks" it, but not where, nor that no mark means not divided.
- `E93` — `guess`, `E90`'s `Demotions` recurring. Both Selection agents returned `Demotions: none`, and the runner wrote
  no line: the Select row writes `Demotions` "on a later pass", while the log's form lists the line with `none`.
  Another runner might have written it.
- `E94` — `guess`, `E89`'s partial dissents recurring. Three dissent rows are partial contradictions, and say so:
  `2605.29267` (cross-model curation degrades alignment, not quality or diversity), `2605.01130` (traits, not
  diversity), `2510.07226` (a conservative low estimate on one platform, with peaks up to 9%). And
  `recursive-training-theory` has two dissents, `2505.19046` and `2410.04840` (one mixed training set, not generations).
  "Dissent" defines the contradiction but says nothing of a partial one, and "Sizing" sets a minimum without saying
  more is fine.
- `E95` — `guess`. The agents gave `regime` `accumulate` to papers that train once on a real-plus-synthetic mix, with no
  generations (`2410.04840`, `2609.40295`, `2610.23946`, `2509.25135`). The input defines `regime` per generation;
  `n/a` was the other reading. Nothing says what a drafter does when no value's definition fits.
- `E96` — `guess`. A few draft cells came from Asta snippets of the paper, not its abstract, though the row's `source` is
  `abstract`; the agents marked several venues and values `UNVERIFIED`. The Selection brief says to draft every cell
  from the abstract.
- `E97` — `minor`. Small things: the agents' checks failing on the bib before the main session's `bib` run, as expected;
  the status line's `next G4` before `G3` was recorded; one 429 in `bib.py`, recovered; the runner's `echo $?` refused,
  and a compound command split; the run's JSON reports its last 2 turns only, as in `clusters` iteration 2.

The fixes of iteration 1, as exercised: `E86`, no agent stopped, and the 26-minute Selection agent finished; `E87`, one
anchor per cluster, and `2404.01413` takes no role; `E88`, `CorpusId:290638020` went to `Papers that could not enter
the pool`, named in the `Dissent searches` entry before `->`.

Correction to iteration 1: its runner reported the agent grouping and the two partial dissents as `guess`, and a `guess`
the runner reports stays one (`docs/audits.md`, "Iterating a segment"). `E89` is retagged `guess`; iteration 1 had not
converged either way.

Spot checks:

- Every row's role against its definition: 23 rows, 23 checked, 0 wrong. Anchors against `check`'s in-degree leaders,
  frontiers against the `Orientation` line's candidates, fringe rows against `fringe-sheet.md`, by script; the dissent
  rows by reading, below.
- Every dissent quote against its abstract, by script against arXiv's abstracts (Semantic Scholar answered 429): 5 rows,
  5 verbatim, `2410.04840` once arXiv's LaTeX `1\%` is read as `1%`. The three partial dissents, the auditor's call as
  content: each contradicts part of its cluster's central claim, as its row says, and stands.

### Fixes

All decided by the user, 2026-11-25, on the auditor's recommendations unless noted.

- `E91` — each Selection or Verification agent takes at most two clusters, paired in the Clusters table's order.
  `docs/dispatch.md`, the rule for parallel agents and the two briefs; `docs/process.md`, the order of operations.
- `E92` — the auditor's wording fix: the Selection brief says the `Sub-clusters at the next finer level` line ends
  `(internally divided)` for a divided cluster, and that no mark means not divided.
- `E93` — no `Demotions` line until a row is demoted, on a later pass or by step 5's or Revise's replacement; not even
  `none`. `docs/formats.md`: the log's form drops `none`, and a note says so. The gate fixture loses its line.
- `E94` — a partial dissent counts when its `selected because` says which part of the central claim it contradicts and
  what it leaves standing; a cluster may have more than one dissent. `docs/process.md`, step 4's `dissent` bullet;
  `docs/formats.md`'s `selected because`; the Selection brief; `docs/verification.md`, where a verifier would otherwise
  take a partial dissent for a selection error; "Sizing" and `docs/coresets.md`, whose "role filled twice" now reads
  "for the same job".
- `E95` — a dimension value applies only where its definition fits the paper's main setting; otherwise the cell is
  `n/a`, never the nearest value. The review found that a declared dimension without `n/a`, such as this input's
  `evidence`, then had no legal value; the user's second decision: `n/a` is allowed in every dimension, whether or not
  it is listed. `deeper_research/check.py`; a test in `tests/gates/test_behaviour.py` (6j); `docs/formats.md`, the
  Coreset table's dimension row and "Analytic dimensions"; `docs/verification.md`; the Selection brief.
- `E96` — the user chose against the auditor's recommendation: Selection may draft a cell from Asta snippets where the
  abstract does not settle it. The review found that `[abstract-only]` would then misstate an unverified row's basis;
  the user's second decision, on the auditor's recommendation: the marker and the `source` `abstract` mean "not checked
  against the fetched full text", drafted from the abstract or from snippets, and the output's legend says so.
  `docs/formats.md`, `source` and the output's provenance; the Selection brief; the order of operations;
  `docs/external_services.md`, `snippet_search`'s uses.
- Independent review: no bug in the code. Taken from it, beyond the two decisions above: the rules placed where the
  briefs' reading lists reach them; "block" defined as at most two clusters; the Selection brief's drafting sentence
  split. Left as is: the safety net infers step 4 from a `Dissent searches` or `Demotions` line, so a later pass with
  no `high` cluster and no demotion shows step 4 only once the `Coreset` line is written; rare. Tests: 253 pass.
  Commit `a269349`.
- `E97` — no change.
- Docs, before → after: `docs/process.md` 88985 → 89442 B, `docs/dispatch.md` 22369 → 22820 B, `docs/formats.md` 41416
  → 42440 B, `docs/verification.md` 10812 → 11144 B, `docs/coresets.md` 12395 → 12412 B, `docs/external_services.md`
  21022 → 21082 B.

### Result

Not converged: `E91`–`E96` are `guess`, reported by the runner. The spot checks found no wrong role or quote, and every
fix of iteration 1 held. The fixes of iteration 1 caused no new `guess`: `E91`–`E96` concern rules no earlier fix
touched, so the stop-patching rule of `docs/audits.md` does not apply. Next: iteration 3 from the same checkpoint.

## Iteration 3

### Run

- `Runner` — headless `claude -p`, session `8a6aae7a-ee3e-4b71-be35-402570845b3f`. Prompt: `runs/coreset-3.prompt.md`,
  the same as iteration 1's. Steering: none.
- `From` — checkpoint `sim-checkpoint-model-collapse-clusters` (`6a727ed`); the code and docs at `aef89dd`, with the
  fixes of iterations 1 and 2.
- `First leg` (10 turns, $6.13; launched 19:09 CET) — set up the blocks; two Selection agents in parallel, two clusters
  each, which wrote 14 rows; the log's lines, Open work, `bib` and the plain check; Bridges skipped by its condition;
  the sheets; then Fringe selection, which the account's 5-hour usage limit stopped after 24 tool uses, with nothing
  written. JSON: `runs/coreset-3.json`.
- `Second leg` (14 turns; $8.83 cumulative; launched 20:31 CET, once the preflight read `ok (key)`) — resumed in the same
  session with a prompt that only restates the state (`runs/coreset-3b.prompt.md`), as `E32` prescribes. The runner
  logged the stopped Fringe agent as `stopped`, dispatched the same brief to a new agent, which wrote 9 `fringe` rows,
  ran `bib` and the check, and passed `G3`. Report: `runs/coreset-3-report.md`, covering both legs.
- `Coreset` — 23 rows, all `abstract`: 4 `anchor`, one per cluster, each its in-degree leader; 4 `frontier`; 6
  `dissent`, two each in `recursive-training-theory` and `llm-self-consuming`, all six partial and saying so; 9
  `fringe`; no `bridge`. Dimensions: `regime` `n/a` 9 (iteration 2: 5), `modality` `n/a` 2.
- `Dispatches` — 5, 556048 tokens by the runner's sum: Selection 176973 (54 tool uses, 28 min) and 177352 (48, 19 min);
  Fringe selection 84448 when stopped (24, 7 min) and 97527 on rerun (35; its 12.6 h of wall-clock time includes the
  wait for the usage limit); a no-op agent of 19748 (`E98`).
- `Collected` — `runner.sh collect`: nothing written outside the topic's files. `--gate G3` in the repo fails only on
  the rows changed since the last commit, which holds iteration 2's survey; the copy's own check passed.
- `Guards` — 4 refusals (`runs/coreset-3-guard.jsonl`): an inline loop (`own-program`) and `sed`, `head` reads of
  pipeline files (`shell-read`), by the Selection and Fringe agents; each logged, none blocking.

### Findings

- `E98` — `guess`, reported by the runner as its own mistake. While its Selection agents ran, the main session
  dispatched a no-op `claude` agent (haiku, "Reply with OK") "to pass the time": 19748 tokens for nothing, left out of
  `Tokens`. Nothing in the spec or the guards stops a pass from dispatching an agent that is not the pipeline's.
- `E99` — `guess`, `E90` recurring. The usage limit stopped the Fringe agent, and the runner re-dispatched its brief
  with the stopped entry in `Tokens`. `docs/dispatch.md` gives that procedure for Screening and Reconciling only.
- `E100` — `guess`. The frontier of `image-self-consuming` came from an exact tie: `2610.09409` and `2610.09415` share a
  date, 1 citation and 0.6 per month. The Selection agent broke it by its own judgement. Iteration 1 chose
  `2610.09409`, iterations 2 and 3 `2610.09415`.
- `E101` — `guess`. The runner pointed the Selection agents at the `Orientation` line for the frontier candidates,
  through `check --print Orientation` or a line number, rather than pasting the 33 IDs, and did not confirm `--print`
  takes a log line's name; it takes only a section's. The Selection brief's hand-over omits the candidates, though the
  order of operations names them as the row's input. Both agents found them.
- `E102` — `minor`. Small things: a typo of the runner's own in one brief ("deeprecheck"), with the printout pasted
  whole; both agents' reports rendered `->` as `-&gt;`, which the runner corrected in `Dissent searches`; the Fringe
  agent left the check failing on the bib, which the main session's `bib` run settles; a system note in the first
  session listing Asta tools, which were the agents' calls.

The fixes of iteration 2, as exercised: `E91`, two clusters per agent, paired in the table's order; `E93`, no
`Demotions` line; `E94`, every dissent row partial and saying which part it contradicts and what it leaves standing;
`E95`, `n/a` where no value fits (`regime` `n/a` on 9 rows); `E96`, cells drafted from snippets, among them two
dissent quotes. `E92`'s mark read as meant: no cluster divided.

Spot checks:

- Every row's role against its definition: 23 rows, 23 checked, 0 wrong. Anchors against `check`'s in-degree leaders;
  frontiers against the `Orientation` line's candidates; fringe rows against `fringe-sheet.md`; the dissent rows by
  reading, below. The frontier `2606.13732` and the dissent `CorpusId:292863766` both carry the idea that curation can
  backfire, as the Selection agent flagged; they fill different roles, and both stand.
- Every dissent quote against its abstract: 6 rows. 8 quotes verbatim, by script against arXiv's abstracts; the quote of
  `CorpusId:292863766` verbatim against Semantic Scholar's abstract, from Asta, but for an editorial `[we]`. Two quotes
  of `2311.12202` are from snippets, as `E96` now allows; both verbatim in the paper's `RESULTS` section, from Asta's
  snippet search. `2409.01754`'s dissent is an inference, that humans adopting LLM words undercuts the excess-vocabulary
  estimators, and its row says so; it breaks an assumption the central claim's measurements depend on, which the
  definition allows. The auditor's call, as content: all six stand.

### Fixes

All decided by the user, 2026-11-26, on the auditor's recommendations unless noted.

- `E98` — by script, as the user prefers: in a pass, `deeper_research/guard.py` refuses an `Agent` (or `Task`) call
  whose `subagent_type` is not `survey-pass`, `survey-screen` or `survey-edit`, rule `agent-type`, and logs the type
  asked for. `.claude/settings.json`: the `PreToolUse` matcher gains `Agent|Task`. `docs/dispatch.md`, the main
  session's rules, says to dispatch only the pipeline's agents, and that waiting needs no dispatch; `docs/tooling.md`,
  "Guards". Tests: `test_agent_types` and `test_agent_type_hook` in `tests/test_guard.py`.
- `E99` — one stopped-agent rule for every brief, in the main session's rules: the same brief to a new agent, told what
  the stopped one left on disk; the brief-specific copies shrink to what is particular to a sheet.
- `E100` — a frontier tie on both measures goes to the paper listed first under the cluster's `Last 12 months, by
  citations per month` on the naming sheet, which sorts an exact tie by ID. `docs/process.md`, step 4's `frontier`.
- `E101` — the auditor's wording fix: the Selection brief hands over the `Orientation` line's frontier candidates,
  pasted, as the order of operations already names them.
- Independent review: no bug in the guard. Taken from it: a new agent after a stop finishes a row left incomplete and
  redoes any part that was only to be reported, such as a dissent search, which `G3` would otherwise miss; a stopped
  Reconcile's re-judged rows, shown by their reasons, count in the new agent's `Reconciliation` line, as the removed
  text had said; the tie-break names its list, covers a cluster with nothing from the last 12 months, and
  `selected because` names what decided; the refusal log records the type asked for; the dispatch rule says the guard
  holds in a pass the runner starts, where `DEEPER_RESEARCH_PASS` is set; a test of `Task` and of the hook's output.
  Tests: 255 pass. Commit `93c0aee`.
- `E102` — no change.
- Docs, before → after: `docs/process.md` 89442 → 89860 B, `docs/dispatch.md` 22820 → 23521 B, `docs/tooling.md` 42650
  → 42780 B.

### Result

Not converged: `E98`–`E101` are `guess`. None comes from an earlier fix: the fixes of iterations 1 and 2 held, and these
rules were untouched before, so the stop-patching rule of `docs/audits.md` does not apply. The guesses grow narrower:
iteration 2's were about what a role is and how a cell is drafted, iteration 3's about procedure and a tie. Next:
iteration 4 from the same checkpoint.

## Iteration 4

### Run

- `Runner` — headless `claude -p`, session `25363338-feee-455d-a252-8974a7bf652b`. Prompt: `runs/coreset-4.prompt.md`,
  the same as iteration 1's. Steering: none.
- `From` — checkpoint `sim-checkpoint-model-collapse-clusters` (`6a727ed`); the code and docs at `02c26b7`, with the
  fixes of iterations 1–3.
- `Outcome` — one leg, launched 13:53 CET once the preflight read `ok (key)`, report written 14:35: about 42 min. $8.78;
  the JSON reports only the last 9 turns (65 s). Set up the blocks; two Selection agents in parallel, two clusters each;
  the log's lines and Open work; `bib` and the check; Bridges skipped by its condition; the sheets; Fringe selection;
  `G3` passed. Report: `runs/coreset-4-report.md`.
- `Coreset` — 26 rows, all `abstract`: 4 `anchor`, one per cluster, each its in-degree leader; 4 `frontier`; 9
  `dissent`, all partial (2, 2, 3, 2 by cluster); 9 `fringe`; no `bridge`. Dimensions: `regime` `n/a` 11, `modality`
  `n/a` 4. Two dissent papers outside the pool with no abstract, `CorpusId:290638020` and `CorpusId:286849112`, went to
  `Papers that could not enter the pool`.
- `Dispatches` — 3, 519626 tokens: Selection 195244 (54 tool uses, 24.8 min) and 203067 (66, 27.3 min); Fringe
  selection 121315 (35, 9.8 min).
- `Collected` — `runner.sh collect`: nothing written outside the topic's files. `--gate G3` in the repo fails only on
  the rows changed since the last commit, which holds iteration 3's survey; the copy's own check passed.
- `Guards` — 4 refusals (`runs/coreset-4-guard.jsonl`): `cat` and `head` reads of pipeline files (`shell-read`) and an
  inline loop (`own-program`), by the Selection and Fringe agents; each logged, none blocking. No dispatch met the new
  `agent-type` rule.

### Findings

- `E103` — `minor`, reported by the runner as `guess` and retagged under the user's ruling of 2026-11-26 (below). The
  runner wrote the `Dissent searches` line itself, after `Dimensions`, and joined the two agents' parts with `;`. Its
  report cites the rules that settle each: parallel agents return their log lines for the main session to write
  (`docs/dispatch.md`), an entry's lines keep the template's order, and entries are separated by `;` or `|`
  (`docs/formats.md`).
- `E104` — `minor`, retagged likewise. Two dissent papers outside the pool had no abstract. The runner recorded both
  under `Papers that could not enter the pool` and wrote no `Empty roles` entry, since each cluster kept dissent rows,
  citing `E88`'s rule, which says exactly that. The one point the docs left open, the order of items within a heading,
  is fixed as wording (below).
- `E105` — `minor`. Small things: the runner's first `bib` and check outran the Bash tool's 120 s and went to the
  background, while the second Selection agent was still writing, so it ran `bib` again once both had returned; a
  compound command refused by the permission layer, split; the `Tokens` entries named by cluster id rather than the
  example's `c1+c2`, which only illustrates a scope; both agents' `Errored queries: none`, not written, the line being
  Orient's; the Fringe agent leaving `bib` to the main session, as the order of operations does.

The fixes of iterations 1–3, as exercised: one anchor per cluster (`E87`); no-abstract dissent papers recorded and
named (`E88`); two clusters per agent (`E91`); no `Demotions` line (`E93`); partial dissents saying what they leave
standing (`E94`); `n/a` where no value fits (`E95`); a quote drafted from a snippet (`E96`); the frontier tie broken by
the naming sheet's order, `2610.09409` taking `image-self-consuming`'s frontier and saying so (`E100`); the frontier
candidates pasted into the briefs (`E101`). `E98`'s guard and `E99`'s stopped-agent rule were not met: no agent was
dispatched outside the pipeline's, and none stopped.

Spot checks:

- Every row's role against its definition: 26 rows, 26 checked, 0 wrong. Anchors against `check`'s in-degree leaders;
  frontiers against the `Orientation` line's candidates; fringe rows against `fringe-sheet.md`; the dissent rows by
  reading. In `llm-self-consuming`, the three dissents contradict different parts of the central claim: that the decline
  is inherent and human data counters it (`2611.01059`), that recursive finetuning distorts behaviour (`2605.01130`),
  and that the diversity measures show narrowing (`2611.08892`).
- Every dissent quote against the paper: 9 rows, 15 quotes. 14 verbatim against arXiv's abstracts, by script. The 15th,
  `2311.12202`'s "at the same rate", is from a snippet, as `E96` allows, and is verbatim in the paper's `RESULTS`
  section. In `2611.08892`'s row, "narrows" quotes the cluster's claim, the word it contests, not the paper. The
  auditor's call, as content: all nine stand.
- A correction to iteration 3's spot checks: they called `2311.12202`'s two snippet quotes verbatim before the auditor
  had read the snippet's text, which the `headroom` proxy had compressed out of the search result. Retrieved whole on
  2026-11-26 (`headroom_retrieve`), the text holds both verbatim, so the result stands; the claim had been made
  unverified.

### Fixes

- The rule on runner-reported guesses — decided by the user, 2026-11-26, on the auditor's recommendation:
  `docs/audits.md`, "Iterating a segment". A `guess` whose own report cites the rule that settles it, where the runner
  followed that rule, is retagged `minor`, with the reason recorded. `E103` and `E104` are such guesses.
- `E104` — wording, without another run: in `docs/formats.md`, "5. Open work", a new item is appended after its
  heading's last.
- `E103`, `E105` — no change.
- Docs, before → after: `docs/audits.md` 35649 → 35868 B, `docs/formats.md` 42440 → 42489 B.

### Result

Converged: no `blocker`, `guess` or `silent` finding, and the spot checks found no wrong role or quote. The iteration's
end state is the `coreset` checkpoint, `sim-checkpoint-model-collapse-coreset`.

## Whole-pass confirmation

The confirmation run's fourth segment (`plan.md`, "Whole-pass confirmation", for the setup), continuing the same runner
session from the pause after `G2`.

### Run

- `Runner` — session `d252e906-4a55-448b-a34a-d149b36d05b1`, resumed by `runs/whole-1-go-3.prompt.md`: 21 turns, about
  37 minutes; $44.41 cumulative. Report `runs/whole-1-coreset-report.md`.
- `Rows` — the four blocks; two Selection agents in parallel, 15 rows; no bridge (none needed by the check); Fringe
  selection, 9 rows; 24 rows, all `abstract`; `G3` passed (checked again by the auditor in the copy). No halt.
- `Coreset` — `recursive-training-theory` anchor, 2 frontier, 2 dissent, 1 fringe; `llm-self-consuming-loops` anchor,
  frontier, 2 dissent, 2 fringe; `ai-text-prevalence` (`medium`) anchor, frontier, 4 fringe;
  `self-consuming-generative-models` anchor, frontier, 2 dissent, 2 fringe.
- `Dispatches` — 3: Selection 176265 (46 tool uses, 24 min) and 166741 (48, 22 min); Fringe selection 125893 (37, 8
  min).
- `Collected` — nothing outside the topic's files. `Guards` — `runs/whole-1-coreset-guard.jsonl`.

Fixes met, first time end to end:

- The seed rule and `g3.seeds` (`E142`, `E147`): both seeds are rows, `2305.17493` the anchor, `2404.01413` an extra
  `frontier` with "input seed: not the anchor"; `g3.seeds` passed.
- Partial dissents, each naming what it contradicts and what it leaves standing; `Dissent searches` one entry per
  cluster.
- `E160`, watched: `self-consuming-generative-models`'s dissent search found two partial dissents, `2311.12202` (real
  data does not rescue the loop) and `2605.29267` (curation backfires); the disjunctive claim did not stop it.

### Findings

- `E54` — recurring, `guess`: Selection treated `2305.17493` and its Nature record `CorpusId:271448069` as one paper and
  asked for a merge no tool makes; the pool keeps both, and the check notes the anchor is not the in-degree leader.
  Feeds `E158`'s removals.
- `E161` — `guess`, reported by the runner: frontier choices outside the rule's mechanism. In
  `llm-self-consuming-loops` no frontier candidate is in the naming sheet's top five by rate, so the agent ranked them
  from `pool.json` by hand (`sheets.py` lists only five); in `ai-text-prevalence` all four tie at 0 and the agent
  skipped the lower-ID `2607.09705`, an essay with no result, for `2610.36631`. Both defensible, neither the rule's.
- `minor`: the agents' cells drafted from snippets, re-derived at verification; two fringe rows, `2510.04226` and
  `2608.19437`, close in idea; `bib.py` met arXiv API 429s and fell back to the abstract pages, as specified.

Spot checks:

- Every row's role, and every dissent against its abstract, judged blind by an agent from step 4's text, the Clusters
  table, the input and the abstracts through Asta (`/tmp/auditor-mc/whole/coreset-blind.md`): 24 rows, 15 `ok`, 8
  `weak`, 1 `wrong`. The auditor read the `wrong` one, `2611.01059` (dissent, `llm-self-consuming-loops`), against its
  abstract and the claim: its first quote, accuracy unchanged, contradicts nothing the claim states, a detail; its
  second, "Reference-data mixing also overshoots", does go against the claim's remedy clause, since mixing over-corrects
  rather than slowing the degradation. So `weak`, not wrong: a partial dissent on a thinner basis than it argues. Step
  5's selection-error check is where the spec tests this; watch it there. The `weak` rows: `2606.05408` (LLM-driven
  program evolution, no model trained on generated data) and `2501.10476` (an agent-based social learner) at the edge
  of the topic; `2002.05715` (self-distillation of a regressor) near the self-training exclusion, as in the iterated
  runs; `2605.29267`'s contradiction holds where models train on each other's outputs; `2501.10476`'s quotes are not in
  the abstract (from snippets, re-checked at verification); the two frontier choices of `E161`; `2405.13977`'s novelty
  as a fringe.

### Result

No `blocker`, and no row wrong on the auditor's reading; `E161` for after the run. Tagged
`sim-confirm-model-collapse-coreset`.

### Fixed after the run

As the user approved on 2026-12-11, each as the auditor recommended:

- `E54` — `389fce5`: `assign.py merge` (`pool.md`, "Fixed after the run").
- `E161` — `14f0137`: the naming sheet lists every frontier candidate of the `Orientation` line from the last 12
  months, first, each with its rate, then the five others by rate, under `Last 12 months, by citations per month,
  every frontier candidate first`; the frontier rule lets a tie at zero citations pass over a paper that reports no
  result, saying so in `selected because`. `docs/process.md`, step 4, `frontier`; `docs/tooling.md`, "Sheets".
