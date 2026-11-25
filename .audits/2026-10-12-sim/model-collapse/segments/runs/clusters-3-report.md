# Runner report: `model-collapse`, step 3 through Gate `G2`

The whole run, in two parts. Part 1 ran step 3 until two halts stopped it: `H5`, no stable level, and `H7`, an
expected cluster missing. Gate `G2` failed on them only. Part 2 began with the user's decisions of 2026-11-25. It
recorded them, reclustered at the 4 clusters the user chose, named the new cluster, and ran the remaining rows.

Gate `G2` passed on 2026-11-25 and is recorded in `Gates`. The survey now has 4 clusters, all `high`, over a pool of 284
papers. The plain check passes, and no halt is pending.

## 1. Rows run

### Part 1, before the halts

1. `Cluster`: `deeper_research/cluster.py`. Exit 0. Diagnostic `no stable level`: 3 clusters 0.70, 4 clusters 0.74,
   null at most 0.40, so not `no structure`. The rule calls for a targeted expansion of the 2 thinnest regions, then a
   rerun.
2. `Targeted expansion`, for the 2 thinnest regions on `no stable level`.
   - `deeper_research/sheets.py` ran first, to get each region's five most-cited papers.
   - Region `2403.07183` (c3, 69 papers, prevalence studies): query "AI-generated text". 158 rows, 1459–1616.
   - Region `2311.16822` (c2, 94 papers, LLM self-consuming training): query "language model collapse". 97 rows,
     1617–1713.
   - Screening: 3 `survey-screen` agents in parallel, on rows 1459–1544, 1545–1630 and 1631–1713. Every row was judged,
     with no `maybe` left.
   - After every dispatch: `Tokens`, then the plain check. It failed only on `g1.expansion-added` and
     `g1.expansion-line`, the open work the row allows until `add-expand` runs.
   - Reconciling: 1 `survey-screen` agent, rows 1459–1713. It changed row 1679 to `no`.
   - `add-expand`: exit 0. 3 papers added, 252 rejections recorded. `Expansion` was updated with two `targeted,` parts.
   - Done when: met.
3. `Fetch and recluster`.
   - `deeper_research/pool.py`: `Pool` set to 283 papers. The check failed on the `Reconciliation` line (see section 2).
     After my fix it read `OK`.
   - `deeper_research/cluster.py`: still `no stable level`: 3 clusters 0.67, 4 clusters 0.7479, printed as 0.75.
   - The coarsest level was taken, and `H5` was recorded as `pending`.
   - No `remap`: the clusters had no names yet.
4. `Carry names over`: not run. It is for a later pass only.
5. `Write the sheets`: exit 0.
6. `Name the clusters`: `survey-pass` "Naming".
   - It named 3 clusters, all `high`: `recursive-training-theory`, `llm-self-consuming` and `ai-text-prevalence`.
   - It reported that the `expect` theme "mitigations of model collapse" has no cluster.
   - After every dispatch: `assign clusters`, then the check. `OK`.
   - Done when: met. The missing theme sent the pass back to the targeted-expansion rows, once.
7. `Targeted expansion`, for the missing `expect` theme.
   - `expand collect` ran with no `--targeted` and the query "mitigating model collapse". 9 rows, 1714–1722.
   - Screening: 1 agent. It stopped on a usage limit, but had already judged all 9 rows.
   - Reconciling: 1 agent. No group split.
   - `add-expand`: 1 added (`CorpusId:273375064`), 8 rejected.
   - Done when: met.
8. `Fetch and recluster`, again.
   - `pool`: 284 papers. `cluster`: still `no stable level`, with 3 clusters 0.66 and 4 clusters 0.72. Every cluster
     matched its named one.
   - `remap`: 0 ids changed. `H7` was recorded as `pending`.
   - Naming was dispatched again to bring the three clustering lines up to this run's figures. It returned
     `STOP: H5, H7`, both already recorded.
   - `assign clusters`, then the check: `OK`.
9. `Write the clusters`: `assign clusters`. Open work's `Clusters not yet reviewed by the user` was written by hand (see
   section 2). Done when: met.
10. `Rewrite the sheets` and `Build the viewer`: both exit 0.
11. `Cluster review`: `H5` and `H7` were recorded as `pending`, and the run stopped for the user.
12. `Gate G2`: exit 1, on `G2 cannot pass while a halt is pending: H5, H7` alone.

### Part 2, after the user's decisions

13. `On a halt`: the user's decisions replaced `pending` in `Halts`, each with its date, 2026-11-25. `H5`: continue at
    4 clusters, chosen with the slider, as a manual override. `H7`: continue without a mitigations cluster. Done when
    (the user has decided): met.
14. `Cluster review`, the override.
    - Per "Cluster review": `deeper_research/cluster.py model-collapse --level 4`. Exit 0, at stability 0.72, with a
      warning that this is below τ.
    - Its `Clustering` line reads `moved by user override (4)` and `manual overrides: level 4 (--level)`.
    - Then `assign remap`: 3 names carried over.
      - `recursive-training-theory` moved to c3 (64 papers).
      - `llm-self-consuming` moved to c1 (100).
      - `ai-text-prevalence` moved to c2 (69).
      - c4 (51, reshuffled) was listed as new.
15. `Write the sheets`: exit 0.
16. `Name the clusters`: `survey-pass` "Naming".
    - It named c4 `image-self-consuming` (`high`, with its central claim).
    - It renamed `recursive-training-theory`, keeping its id, to "Theory of recursive training and model collapse", and
      narrowed its definition.
    - It replaced `Clustering`, `Clustering rationale` and `Clusters`. The rationale explains the override and the
      rename, and says how the mitigations theme is carried across clusters (`H7`).
    - No cluster was retired.
    - After every dispatch: `Tokens`, then `assign clusters` (55 cells written), then the check. `OK`.
    - Done when: met.
17. `Write the clusters`: done by the `assign clusters` above. Open work's entry was updated by hand, to add
    `image-self-consuming`. Done when (the check passes, with no cluster cell left to fill): met.
18. `Rewrite the sheets`: exit 0.
19. `Build the viewer`: exit 0, with 4 clusters.
20. `Gate G2`: `check --gate G2` passed. I added `G2 2026-11-25` to `Gates`, and the plain check then read `OK`, with
    "declared G0 G1 G2".

## 2. Stalls, guesses, improvisations and tool failures

### Part 1

- Row 1 (Cluster). `minor`. The pass's guard refused, in turn:
  - `cat` on the input: use Read instead;
  - a `${PIPESTATUS}` variable;
  - a redirect to `/tmp`;
  - an `echo $?`, which needed approval.

  I ran each script plain, and read its exit status from the tool result. Each refusal is logged by the guard.
- Row 2 (Targeted expansion, region c3). `guess`.
  - The titles' shared phrases were already step 1 themes.
  - So I chose "AI-generated text". It matched 1603 papers and kept 50; 3 were added.
- Row 2 (Targeted expansion, region c2). `guess`. I chose "language model collapse" from two titles. It matched 6, and
  added 0.
- Row 2 (Screening). `guess`. I split the 255 rows into three blocks of about 85. The docs set only the limit of 100,
  not the split.
- Row 2 (Reconcile). `minor`. The step 3 row names only "step 2's Screen and Add rows", but the Reconciling brief says it
  runs on "every targeted expansion". I followed the brief.
- Row 3 (Fetch). `guess`.
  - The Reconciling agent's decision carried a parenthetical, `-> out (as earlier rows ... decided)`.
  - Pasted as returned, it failed `g1.reconciliation`.
  - I deleted the parenthetical. The decision and the changed row are as the agent returned them.
- Row 3 (Recluster). `minor`. The script printed 4 clusters at "0.75" while also saying no level reaches 0.75. Only the
  τ sensitivity line showed that the level was below τ.
- Row 6 into row 7. `guess`.
  - `H5` was already pending when Naming reported the expected theme missing.
  - I still ran that theme's targeted expansion, because the Cluster review row says the step 3 rows up to the viewer
    still run.
  - Another agent might have stopped at `H5`.
- Row 7 (query). `guess`. I used "mitigating model collapse", as papers write it, not the input's "mitigations of model
  collapse".
- Row 7 (Screening). `minor`. The agent stopped on a usage limit, with all its rows judged. No replacement was needed.
  `Tokens` lists it as `stopped: 32520`.
- Row 8 (`H7`). `guess`. I recorded `H7` from `remap`'s full match and Naming's earlier report, without waiting for a
  fresh naming verdict. The second Naming agent agreed.
- Row 8 (Naming rerun). `guess`.
  - No row asks for Naming when every cluster matched, but the three clustering lines held stale figures.
  - I re-dispatched Naming for them.
  - That agent read `clusters.json` with `jq`. It is an inline query, which the "no programs of its own" rule may or may
    not cover.
- Row 8 (`Clusters` line). `minor`. The form gives `halted for review: no | <id>`, a single ID. Two halts were written
  as `H5, H7`, and the check accepts it.
- Row 9 (Write the clusters). `minor`. `assign clusters` does not write Open work's
  `Clusters not yet reviewed by the user`, though the row's `writes` column lists it. I wrote it by hand.
- Row 10 (Build the viewer). `minor`. While a halt was pending, plain `check` printed `next G3`, although `G2` had not
  passed.
- `minor`. My own fallback wakeup fired mid-run, with already-done work. I carried on from the actual state.

### Part 2

- Row 13 (Halts). `guess`. The docs give the decision's slot only as `<the user's decision, YYYY-MM-DD>`. I wrote each
  decision as the user gave it, shortened, with the date.
- Row 14 (override). `minor`. The `--level 4` run printed the `no stable level` diagnostic again, with its action "halt
  for review (H5)". The user's decision covers that, so I did not halt again.
- Row 16 (Naming). `guess`.
  - The docs say how to settle clusters `remap` did not match. They do not say whether to revise a matched cluster whose
    papers changed.
  - `recursive-training-theory` lost 45% of its papers to c4. So the brief let Naming revise its row and keep its id.
  - Naming renamed it, and narrowed its definition.
- Row 16 (the `H7` wording). `guess`. The user's decision says the theme's theory is in one cluster and its methods in
  another. At 4 clusters, Naming finds the methods split across two clusters: image-side methods in
  `image-self-consuming`, and text-side methods in `llm-self-consuming`. The rationale says so. I did not change the
  user's recorded decision. The user may want to confirm it still holds.
- Row 16 (`Clusters` line). `guess`. After the decisions, I kept `halted for review: H5, H7; not yet reviewed`. The
  halts did happen, and the user chose a level but did not review the named clusters. The form has no slot for a halt
  that has been decided.
- Row 17 (Write the clusters). `minor`. As in part 1, `assign clusters` did not update Open work. I added
  `image-self-consuming` by hand.
- Row 16 (cluster fit), as the Naming agent reported it. `image-self-consuming` scores 0.605, just above the 0.6 line
  for an unstable cluster. It also holds some papers on non-image data, such as human motion, tabular data and
  calorimeter showers. Its definition says "images and other continuous data, mostly diffusion". Nothing was done.
- Naming, in part 1, flagged four pool papers that may be out of scope, from titles alone: "Can Large Reasoning Models
  Self-Train?", "KORMo", "What's In My Big Data?" and "CapsFusion". This is `UNVERIFIED`. They were screened in at step
  2 or 3, so nothing was done.

## 3. Halts and waivers

- `H3`, twice, from steps 1–2 of this pass. Decided on 2026-11-24 and 2026-11-25. Unchanged.
- `H5` — still `no stable level` after the targeted expansions and reruns. Decided 2026-11-25: continue at 4 clusters,
  chosen with the slider, recorded as the manual override `level 4 (--level)` in `Clustering`. Done.
- `H7` — the `expect` theme "mitigations of model collapse" is still missing after its targeted expansion. Decided
  2026-11-25: continue without the cluster, with the theme carried across clusters, as the `Clustering rationale` says.
  Done. At 4 clusters it is carried across three clusters, not two (section 2).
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
| `survey-pass` | Naming, level 4: c4, the `recursive-training-theory` row, the three clustering lines | 97847 | 42 | 306.6 s |

Total: 610072 tokens over 9 dispatches. Each is in `Tokens`.

## 5. Reading

- I read `docs/dispatch.md` and `docs/gates.md` whole. I needed the main-session rules and the briefs, and `G2` with
  "Halts and waivers". The rest of `docs/gates.md` was beyond what these rows needed.
- In `docs/process.md`, I read lines 1–200: the overview, the order of operations and "When a pass ends". I also read
  lines 390–700: "Step 3" through "Returning to step 3". "Late papers" and "Returning to step 3" were beyond what part 1
  needed, but part 2 used "Cluster review" and the renaming rules in "Late papers".
- In `docs/formats.md`, I read "1. Retrieval log" and "5. Open work".
- In `docs/tooling.md`, I read only the lines that mention `--targeted`, through Grep.
- I read `deeper_research/expand.py`'s usage text, which `verdicts --help` printed.
- I did not read git history or `.git/`, or any file outside this directory.
- One attempted write outside it, a redirect to `/tmp`, was refused by the guard. The Agent tool's output files under
  `/tmp` were never read.

## 6. Outside calls

None. I made no Asta, WebSearch or WebFetch calls myself. The Semantic Scholar calls were made by the scripts:
`expand collect`, `add-expand` and `pool`. The level-4 Naming agent used Asta's `get_paper_batch` within its own job.
