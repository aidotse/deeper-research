# Runner report: `model-collapse`, step 3 through Gate `G2`

The run went from step 3's first row to Gate `G2`, and stopped there. `G2` ran and failed, on one requirement only: two
halts are pending, `H5` (no stable level) and `H7` (an expected cluster is missing). Both are recorded in the log's
`Halts` line with the decision `pending`, and wait for the user. Everything else on disk passes the plain check.

## 1. Rows run

In order, with each row's `done when`:

1. `Cluster`: `deeper_research/cluster.py`. Exit 0. Diagnostic `no stable level`: 3 clusters 0.70, 4 clusters 0.74,
   null at most 0.40, so not `no structure`. The rule calls for a targeted expansion of the 2 thinnest regions, then a
   rerun.
2. `Targeted expansion`, for the 2 thinnest regions on `no stable level`.
   - `deeper_research/sheets.py` ran first, to get each region's five most-cited papers.
   - Region `2403.07183` (c3, 69 papers, prevalence studies): query "AI-generated text". 158 rows, 1459–1616.
   - Region `2311.16822` (c2, 94 papers, LLM self-consuming training): query "language model collapse". 97 rows,
     1617–1713.
   - Step 2's Screen row: 3 `survey-screen` agents, on rows 1459–1544, 1545–1630 and 1631–1713. Every row was judged,
     with no `maybe` left.
   - After every dispatch: `Tokens` appended, then the plain check. It failed only on `g1.expansion-added` and
     `g1.expansion-line`, the open work the row allows until `add-expand` runs.
   - Step 2's Reconcile row: 1 `survey-screen` agent, rows 1459–1713. It changed row 1679 to `no`.
   - Step 2's Add row: `deeper_research/assign.py add-expand` exited 0. 3 papers added, 252 rejections recorded.
     `Expansion` was updated with the two `targeted,` parts.
   - Done when (`add-expand` exits 0 with every new row judged): met.
3. `Fetch and recluster`.
   - `deeper_research/pool.py`: exit 0. `Pool` set to 283 papers. The check then failed on the `Reconciliation` line
     (see section 2), which I fixed. Then `OK`.
   - `deeper_research/cluster.py`: exit 0. Still `no stable level`: 3 clusters 0.67, 4 clusters 0.75 as printed. The
     τ sensitivity line shows the 4-cluster level is below 0.75, and Naming later read it as 0.7479. The coarsest level,
     3 clusters, was taken, and `H5` was recorded as `pending`.
   - No `remap`: the clusters had no names yet.
4. `Carry names over`: not run. It is for a later pass only.
5. `Write the sheets`: `deeper_research/sheets.py`, exit 0.
6. `Name the clusters`: `survey-pass` "Naming".
   - It named 3 clusters, all `high`: `recursive-training-theory`, `llm-self-consuming` and `ai-text-prevalence`. Each
     definition's second sentence states the cluster's central claim.
   - It reported that the `expect` theme "mitigations of model collapse" has no cluster.
   - After every dispatch: `assign clusters`, then the check. `OK`.
   - The row's `done when` (every computed cluster named once, and the check passes) was met. The missing `expect` theme
     sent the pass back to the targeted-expansion rows, once.
7. `Targeted expansion`, for the missing `expect` theme.
   - `deeper_research/sheets.py`, then `expand collect` with no `--targeted` and the query "mitigating model collapse".
     9 rows, 1714–1722.
   - Screening: 1 `survey-screen` agent. It stopped on a usage limit, but had already judged all 9 rows; the sheet showed
     0 unjudged.
   - Reconciling: 1 `survey-screen` agent. No group split.
   - `add-expand`: exit 0. 1 added (row 1716, `CorpusId:273375064`), 8 rejected. `Expansion` was updated with the
     theme's `targeted,` part.
   - Done when: met.
8. `Fetch and recluster`, again.
   - `deeper_research/pool.py`: `Pool` set to 284.
   - `deeper_research/cluster.py`: still `no stable level`, with 3 clusters 0.66 and 4 clusters 0.72. Every cluster
     matched its named one (99%, 100%, 97%), with `changes: none`.
   - `remap`: 0 ids changed.
   - The expected theme is still missing, so `H7` was recorded as `pending`.
   - Naming was dispatched again, only to bring `Clustering`, `Clustering rationale` and `Clusters` up to this run's
     figures. It returned `STOP: H5, H7`, both already recorded.
   - `assign clusters`, then the check: `OK`, with the note "halt pending (H5, H7)".
9. `Write the clusters`: `deeper_research/assign.py clusters`. 283 cells written after the first Naming, 4 after the
   rerun, 0 after the second Naming. Open work's `Clusters not yet reviewed by the user` was written by hand (see
   section 2). Done when: the check passes, with no cluster cell left to fill. Met.
10. `Rewrite the sheets`: `deeper_research/sheets.py`, exit 0.
11. `Build the viewer`: `deeper_research/graph.py`, exit 0. It wrote `graphs/model-collapse/graph.html`.
12. `Cluster review`, on `H5` and `H7`.
    - The halts are recorded in `Halts` as `pending`. The `Clusters` line reads `halted for review: H5, H7`.
    - No user was available, so nothing was shown to the user, and no override is recorded.
    - Done when (the user has decided): not met. Pending.
13. `Gate G2`: `check --gate G2` exit 1. The only failure: `G2 cannot pass while a halt is pending: H5, H7`. `Gates` was
    not updated.

The decisions the user faces:

- `H5`: whether to continue at 3 clusters, or pick another level with the viewer's slider. 4 clusters scores 0.72 on the
  latest run, and would split `recursive-training-theory` along its sub-clusters.
- `H7`: whether the expected theme, mitigations, counts as carried by the two clusters it is split across.
  `recursive-training-theory` holds the theory of accumulation, curation and verification. `llm-self-consuming` holds the
  text-side methods.

## 2. Stalls, guesses, improvisations and tool failures

- Row 1 (Cluster). `minor`. The pass's guard refused, in turn, `cat` on the input (use Read instead), a `${PIPESTATUS}`
  variable, a redirect to `/tmp`, and an `echo $?`, which needed approval. I ran each script plain, and read its exit
  status from the tool result. Each refusal is logged by `deeper_research/guard.py`.
- Row 2 (Targeted expansion, region c3). `guess`.
  - The titles' shared phrases were already step 1 themes (`LLM-assisted writing`, `LLM-modified content`,
    `AI-generated web content`).
  - So I chose "AI-generated text", which the titles also use.
  - It matched 1603 papers and kept 50; only 3 were in scope.
- Row 2 (Targeted expansion, region c2). `guess`. I chose "language model collapse" from two titles. It matched only 6
  papers, and added 0.
- Row 2 (Screening). `guess`. I split the 255 rows into three blocks of about 85, each under the limit of 100. The docs
  set only the limit, not the split.
- Row 2 (Reconcile). `minor`. The step 3 Targeted expansion row names only "step 2's Screen and Add rows". The Reconciling
  brief in `docs/dispatch.md` says it runs on "every targeted expansion". I followed the brief, and ran Reconcile after
  each round.
- Row 3 (Fetch). `guess`.
  - The Reconciling agent returned its decision as `-> out (as earlier rows 1182 and fringe 6 decided), rows changed:
    1679`.
  - Pasted as returned, it failed `g1.reconciliation`.
  - I deleted the parenthetical. The decision and the changed row are as the agent returned them.
  - For the second Reconcile, the brief spelled out the exact form, and the line passed.
- Row 3 (Recluster). `minor`. The rerun printed 4 clusters at "0.75" while also saying no level reaches 0.75. Only the
  τ sensitivity line, and Naming's `jq` read (0.7479), show that it falls below τ. I treated the level as below τ.
- Row 6 (Naming), and the return to step 3 for the `expect` theme. `guess`.
  - `H5` was already pending when Naming reported the expected theme missing.
  - The Cluster review row says the step 3 rows up to the viewer still run, and the Naming row sends a missing `expect`
    theme back to the targeted-expansion rows.
  - I ran that expansion, so that the user decides with `H7` settled. Another agent might have stopped at `H5`.
- Row 7 (Targeted expansion, expected theme). `guess`.
  - The process says the main session takes the theme from the input's `expect` line, and also that it is written as
    papers write it.
  - I used "mitigating model collapse", not the input's "mitigations of model collapse".
  - It matched 19 papers. 10 were in the pool already, and 1 of the 9 new ones was in scope.
- Row 7 (Screening). `minor`. The screening agent stopped on a usage limit, but had judged all its rows. The brief's
  rule for a stopped block is a new agent on the rows still unjudged. There were none, so I dispatched none. `Tokens`
  shows the entry as `Screening rows 1714-1722 stopped: 32520`.
- Row 8 (Fetch and recluster, again). `guess`.
  - I recorded `H7` myself, from `remap` matching every cluster with `changes: none`, plus Naming's earlier report. I did
    not wait for a fresh naming verdict on the theme.
  - The second Naming agent agreed (`STOP: H5, H7`).
- Row 8 (Naming rerun). `guess`.
  - No row asks for Naming when every cluster matched. But `Clustering` and `Clustering rationale` still carried the
    previous run's figures, and the `writes` column gives those lines to Naming.
  - So I re-dispatched Naming, with the brief scoped to those lines.
  - The agent read `clusters.json` with `jq` to describe the 4-cluster split. That is an inline query by the agent, which
    the "no programs of its own" rule may or may not cover.
- Row 8 (Clusters line). `minor`. `docs/formats.md` gives `halted for review: no | <id>`, a single ID. For two halts the
  line reads `H5, H7`. The check accepts it.
- Row 9 (Write the clusters). `minor`.
  - The row's `writes` column lists Open work's `Clusters not yet reviewed by the user`.
  - `deeper_research/assign.py clusters` did not write it, and `docs/formats.md` says the main session writes it after
    naming.
  - I wrote it by hand: `recursive-training-theory, llm-self-consuming, ai-text-prevalence`.
- Row 11 (Build the viewer). `minor`. After the viewer row, plain `check` printed `next G3`, although `G2` had not
  passed. `--gate G2` then reported the pending halts as `G2`'s blocker. The `next` field looks misleading while a halt
  is pending.
- The Naming agent flagged some pool papers that may be out of scope, from titles alone: "Can Large Reasoning Models
  Self-Train?", "KORMo", "What's In My Big Data?" and "CapsFusion". This is `UNVERIFIED`. They were screened in at step
  2 or 3, so nothing was done.
- `minor`. Mid-run, a prompt arrived that I had scheduled myself as a fallback wakeup: "wait for the three screening
  agents, then After every dispatch, Reconcile, add-expand". That work was already done, so I carried on from the
  actual state.

## 3. Halts and waivers

- `H3`, twice, from steps 1–2 of this pass. Both are decided (2026-11-24 and 2026-11-25). Unchanged.
- `H5` — after the targeted expansion of the 2 thinnest regions and a rerun, still `no stable level`, so the coarsest
  level (3 clusters) was taken. Decision: `pending`. The latest run gives 3 clusters 0.66 and 4 clusters 0.72.
- `H7` — the `expect` theme "mitigations of model collapse" is still missing after its targeted expansion and a rerun.
  Decision: `pending`.
- Waivers: none.

## 4. Dispatches

| dispatch | brief | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| `survey-screen` | Screening, rows 1459–1544 | 66822 | 19 | 99.3 s |
| `survey-screen` | Screening, rows 1545–1630 | 74715 | 21 | 93.8 s |
| `survey-screen` | Screening, rows 1631–1713 | 68509 | 22 | 95.1 s |
| `survey-screen` | Reconciling, rows 1459–1713 | 83818 | 38 | 107.0 s |
| `survey-pass` | Naming, c1–c3 | 75986 | 30 | 126.6 s |
| `survey-screen` | Screening, rows 1714–1722 (stopped on a usage limit, all rows already judged) | 32520 | 13 | 35.3 s |
| `survey-screen` | Reconciling, rows 1714–1722 | 46872 | 21 | 55.4 s |
| `survey-pass` | Naming, after the rerun: the three clustering lines | 62983 | 25 | 109.1 s |

Total: 512225 tokens over 8 dispatches. Each is in `Tokens`.

## 5. Reading

- I read `docs/dispatch.md` and `docs/gates.md` whole. I needed the main-session rules and the briefs, and `G2` with
  "Halts and waivers". The rest of `docs/gates.md` was beyond what these rows needed.
- In `docs/process.md`, I read lines 1–200: the overview, the order of operations and "When a pass ends". I also read
  lines 390–700: "Step 3" through "Returning to step 3". "Late papers" and "Returning to step 3" were beyond what these
  rows needed; I read them because they came in the same range.
- In `docs/formats.md`, I read "1. Retrieval log" (lines 187–311) and "5. Open work" (lines 369–404). They gave the
  `Tokens`, `Expansion`, `Clustering`, `Halts` and Open work forms.
- In `docs/tooling.md`, I read only the lines that mention `--targeted`, through Grep.
- I read `deeper_research/expand.py`'s usage text. I ran `verdicts --help`, which printed the usage, to check the
  `verdicts` subcommand.
- I did not read git history or `.git/`, or any file outside this directory.
- Two near misses on the outside-file rule. I tried to redirect a printout to `/tmp`, a write that the guard refused.
  The Agent tool's output files under `/tmp` were never read.

## 6. Outside calls

None. I made no Asta, WebSearch or WebFetch calls myself. The Semantic Scholar calls were made by the scripts:
`expand collect`, `add-expand` and `pool`.
