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
