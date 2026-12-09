# Runner report: pass of 2026-12-08, `model-collapse`, stopped at halt `H5` (step 3, before Gate `G2`)

This segment ran from the row after Gate `G1` to the `Build the viewer` row. The pass has halted at `H5`, recorded as `pending`, and Gate `G2` was not run. It cannot pass until you decide.

## Rows run

1. `3 Cluster`. `cluster.py` chose 3 clusters, as the coarsest level, because no level reached τ 0.75: the best was 0.70, at 5 clusters. It diagnosed `no stable level`, with 16% of papers having fewer than 10 references. Done when: met (exit 0). There was no `STOP:`, and the diagnostic was acted on in the next two rows.
2. `3 Targeted expansion` (on `no stable level`, the 2 thinnest regions). `sheets.py` wrote the naming sheet. Then I ran one `expand collect --targeted` per region, each from the region's 5 papers most cited within the pool:
   - the `c3` region, from `2403.07183` (82 papers), theme "LLM-assisted writing": 199 new rows;
   - the `c2` region, from `2311.16822` (84 papers), theme "language model collapse": 135 new rows.

   Four `survey-screen` "Screening" dispatches judged rows 1324–1657, and one "Reconciling" dispatch found no split group. `add-expand` added 15 papers and printed the `Expansion` line, whose two `targeted` parts I appended. Done when: met. `add-expand` exited 0 with every row judged (`1657 row(s): 197 yes, 1460 no, 0 unjudged`).
3. `any After every dispatch` (the 4 Screening agents and the Reconcile). I appended `Tokens`. The plain check failed on `g1.expansion-added` and `g1.expansion-line`. Both are the exemption the row names: a targeted expansion's rows not yet added, until `add-expand` runs. The check passed after it ran.
4. `3 Fetch and recluster`. `pool.py` printed `Pool: 293 papers in scope, 235 with an arXiv ID`, which I pasted. `cluster.py` still printed `no stable level: no level reaches 0.75`. Level 3 shows 0.75, rounded, and level 4 shows 0.57. It took the coarsest level, 3 clusters, which are now `c1` 117, `c2` 99 and `c3` 77 papers, stabilities 0.91, 0.87 and 0.88. Done when: the row's own outcome is "Still `no stable level`: take the coarsest level and halt (`H5`)". I recorded `H5` in `Halts` with `pending`, where it was found. I did not run `remap`, because the clusters had no names yet.
5. `3 Carry names over`: not run; it is for a later pass only.
6. `3 Write the sheets`. `sheets.py` exited 0. Done when: met.
7. `3 Name the clusters`. One `survey-pass` "Naming" dispatch. It wrote:
   - 3 Clusters rows: `recursive-training-theory` (c1, `high`), `llm-self-consuming-loops` (c2, `high`) and `ai-text-prevalence` (c3, `medium`), each `high` one with a central claim;
   - `Clustering`, with the action taken;
   - `Clustering rationale`;
   - `Clusters: 3 (2 high, 1 medium, 0 low); halted for review: H5; not yet reviewed`.

   It returned `STOP: H5`, which is the halt already recorded, and reported that the `expect` theme "mitigations of model collapse" has no cluster of its own at this level. Done when: every computed cluster is named once, and the check passes after `assign.py clusters`. Both are met. For the missing `expect` theme, see the `guess` below.
8. `any After every dispatch` (Naming). I appended `Tokens: Naming: 91385`.
9. `3 Write the clusters`. `assign.py clusters` wrote 293 `cluster` cells. I added Open work's `Clusters not yet reviewed by the user`. The check printed `OK`, with only the note `halt pending (H5)`. Done when: met.
10. `3 Rewrite the sheets`. `sheets.py` exited 0. Done when: met.
11. `3 Build the viewer`. `graph.py` wrote `graphs/model-collapse/graph.html`: 293 nodes, 3 clusters. Done when: met (exit 0).
12. `3 Cluster review` (on `H5`). It needs your decision, and no user is available, so I stopped here. Gate `G2` was not run: `docs/gates.md` says a pending halt holds every gate after the last one passed.

## Stalls, guesses, improvisations and tool failures

- `3 Targeted expansion` — `guess`. The theme phrase for each region. The docs say the main session "picks it from the phrases the region's titles share", as an exact phrase. For `c3`, the titles share LLM-written text in papers and reviews, and I chose "LLM-assisted writing" (39 matches). For `c2`, they share language models collapsing on synthetic text, and I chose "language model collapse" (6 matches). Another agent could have chosen "AI-generated text" or "synthetic text". Those match far more papers, mostly detection papers or papers that use synthetic data once.
- `3 Targeted expansion` — `minor`. I ran `add-expand` twice. The second run was only to capture the `targeted` part of the printed line, which the first command's filter had hidden. It was idempotent: no further papers were added, and no rejections were recorded twice.
- `3 Targeted expansion` — `minor`. The targeted region `2311.16822` added 0 papers: all 135 of its rows were judged out. The theme search "language model collapse" matched only 6 papers.
- `3 Fetch and recluster` — `guess`. The level-3 stability prints as 0.75, yet the script says "no level reaches 0.75". I read this as a rounded value below τ, and treated the halt as the script states it: still `no stable level`, so `H5`. The Naming agent flagged the same contradiction, and kept it in the `Clustering` line as printed.
- `3 Name the clusters` — `guess`, which matters for your decision. The Naming done-when says an `expect` theme with no cluster "goes back to the targeted-expansion rows, once". I did not run that expansion: the pass is already halted at `H5`, and "Cluster review" says that during such a halt only "the rows up to the viewer still run". The missing theme is also a direct effect of the 3-cluster level, which is the very thing you are asked to choose. A finer level may well give the mitigations their own cluster; the Naming agent puts them in `c2`'s weaker sub-cluster, stability 0.35. I added this expansion to the `H5` sentence as a row left undone. Another agent might have run the expansion before stopping.
- `3 Name the clusters` — `guess`, the agent's, which I kept. It rated `ai-text-prevalence` as `medium`, not `high`, and says `high` is defensible too. As `high`, it would need a central claim and, in step 4, a dissent search. It also says it drafted the central claims from titles on the naming sheet, not from abstracts.
- `—` — `minor`. The Naming agent suggested a roadmap item for the wording of `cluster.py` on rounded stability. `docs/roadmap.md` is absent on purpose, so I record it here instead: `cluster.py` prints "stability 0.75" next to "no level reaches 0.75" (`UNVERIFIED` whether this is a bug or only rounding).

## Halts and waivers

- `H5`, recorded in `Halts` as `pending`. The 2 thinnest regions were expanded and the pool reclustered, and `cluster.py` still prints `no stable level`. The coarsest level, 3 clusters, was taken. The halt leaves undone the targeted expansion for the `expect` theme "mitigations of model collapse", Gate `G2`, and steps 4 to 7.

  The decision needed: whether to go on at 3 clusters, or to choose another level with the viewer's slider (`graphs/model-collapse/graph.html`). Another level is logged as a manual override, then `cluster.py --level <N>` and `assign.py remap`.

  The figures behind it, at each level:

  | clusters | 3 | 4 | 5 | 7 | 8 | 10 | 12 | 15 | 18 | 22 |
  | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- |
  | stability | 0.75 | 0.57 | 0.62 | 0.54 | 0.61 | 0.55 | 0.55 | 0.58 | 0.54 | 0.55 |
  | random baseline | 0.44 | 0.39 | 0.45 | 0.45 | 0.41 | 0.45 | 0.37 | 0.33 | 0.32 | 0.28 |

  The baseline row is the null model's grid as printed, which differs slightly from the real one (6, 16). Its excess over random at level 3 is 0.30.
- No waivers.

## Dispatches

Each dispatch below used the brief form of `docs/dispatch.md`: topic, job, step, `Scope:`, and `Handed over:`.

- `survey-screen` "Screening", step 3, targeted, `Scope:` rows of `expand-screen.md`, handed nothing else:
  - 1324–1423: 74718 tokens, 21 tool uses, 107821 ms;
  - 1424–1523: 86824, 21, 122288 ms;
  - 1524–1623: 74886, 20, 100996 ms;
  - 1624–1657: 49396, 16, 59494 ms.
- `survey-screen` "Reconciling", step 3, rows 1324–1657, told that earlier rows on both sheets are precedent: 100966 tokens, 36 tool uses, 124135 ms.
- `survey-pass` "Naming". Handed over: the full rerun printout of `cluster.py`; the 2 regions expanded, by paper ID and theme, with what each added and that neither is thin now; the action taken for the `Clustering` line; and that `H5` is already recorded. 91385 tokens, 37 tool uses, 159446 ms.

## Reading

- `docs/tooling.md`, grepped for `--targeted`, to get the syntax of a targeted `expand collect`.
- `graphs/model-collapse/naming-sheet.md`, read whole after the first clustering. The targeted-expansion row reads it for each region's 5 most-cited papers and titles.
- `check --print Clusters`, and a `grep` of the survey for the 3 log lines Naming wrote, to check its report against the disk.
- I did not read git history or list `.git/`, and I read nothing outside this directory.

## Outside calls

None. I made no direct calls to Asta, WebSearch or WebFetch in this segment.
