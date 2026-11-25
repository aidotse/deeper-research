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
- `E89` — `minor`. The runner's guesses within the spec: two Selection agents for four clusters ("a few blocks per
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

Not converged: `E86` is `blocker`, and `E87` and `E88` are `guess`. The collected survey now fails the plain check on
`recursive-training-theory`'s two anchors, as `E87`'s fix intends. Next: iteration 2 from the same checkpoint.
