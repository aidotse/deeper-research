# Runner report: pass of 2026-12-08, `model-collapse`, stopped at halt `H7` (step 3, before Gate `G2`)

This segment began from your `H5` decision and ran back through step 3's rows to the viewer. It ends at a new halt, `H7`, which is `pending`. Gate `G2` was not run: a pending halt holds every gate after `G1`.

## Rows run

1. `any On a halt` (`H5`, the user's decision). In `Halts`, I replaced `pending` with your decision: continue at 3 clusters, the coarsest level and the most stable (0.749 against τ 0.75), with no manual override, 2026-12-09. In the `Clusters` line I wrote `halted for review: H5; reviewed by user 2026-12-09`, and I removed Open work's `Clusters not yet reviewed by the user`. The check printed `OK`.
2. `3 Targeted expansion` (an `expect` theme that Naming reported missing, once). This is the row `H5` had left undone. A missing theme has no papers to traverse from, so I ran `expand collect --query "mitigating model collapse"` without `--targeted`. It matched 18 papers: 9 were already in the pool, and 9 went on the sheet as rows 1658–1666.
   - One `survey-screen` "Screening" dispatch judged the 9 rows: 3 in, 6 out.
   - One "Reconciling" dispatch found one split group, which earlier rows decide as `in`, and changed no row.
   - `add-expand` added the 3 papers. I appended the new `targeted` part to `Expansion`.

   Done when: met. `add-expand` exited 0 with `1666 row(s): 200 yes, 1466 no, 0 unjudged`.
3. `any After every dispatch` (the Screening and Reconciling agents). I wrote `Tokens` and the `Reconciliation` entry.
4. `3 Fetch and recluster`. `pool.py` printed `Pool: 296 papers in scope, 237 with an arXiv ID`, which I pasted. `cluster.py` again chose 3 clusters, the coarsest level, with `no stable level`. Level 3 now scores 0.66 and level 4 scores 0.70. All 3 clusters matched the previous ones at 99–100%, with `changes: none`. `assign.py remap` updated 0 ids, then `assign.py clusters` wrote 4 cells.

   Done when: exit 0 for each. On `no stable level`, the level is the one you decided for `H5` (3), unchanged, so I did not halt on `H5` again; see the `guess` below. On the expected cluster, the outcome is the row's "An expected cluster still missing halts (`H7`)", which Naming confirmed.
5. `3 Name the clusters` (after the recluster). One `survey-pass` "Naming" dispatch. It rewrote `Clustering` from the new printout, with the actions taken, and the `Clustering rationale`. It kept the 3 clusters' names, definitions and ratings, since all matched and none was left unnamed. It returned `STOP: H7`: the 3 papers the theme search added went 2 to `recursive-training-theory` and 1 to `llm-self-consuming-loops`. Done when: every cluster is named, and the check passes after `assign.py clusters`. Both are met. `H7` is found here, as the row says.
6. `any After every dispatch` (Naming) and `any On a halt` (`H7`). I appended `Tokens: Naming rerun: 75172`. I recorded `H7` in `Halts` with `pending`, and set `Clusters` to `halted for review: H5, H7; reviewed by user 2026-12-09`. The check printed `OK`, with the note `halt pending (H7)`.
7. `3 Write the clusters`, `3 Rewrite the sheets` and `3 Build the viewer`. All ran and exited 0, after the recluster. `graph.html` was rebuilt with 296 nodes.
8. `3 Cluster review` (on `H7`). It needs your decision, so I stopped here. Gate `G2` was not run.

## Stalls, guesses, improvisations and tool failures

- `any On a halt` (`H5`) — `guess`. How to record your `H5` decision in the `Clusters` line. You decided after being shown the Clusters table and the viewer at the halt, which is the review that "Cluster review" describes. So I wrote `reviewed by user 2026-12-09`, and removed Open work's `Clusters not yet reviewed by the user`, which that heading's rule empties on review. Another agent could have kept `not yet reviewed`, on the reading that your decision covered only the level, not the names and ratings.
- `3 Targeted expansion` — `guess`. The search phrase for the expected theme. The input's `expect` line says "mitigations of model collapse", but it is searched as an exact phrase, so it has to be written as papers write it. I chose "mitigating model collapse", as in a pool title, which matched 18 papers. Other phrasings, such as "mitigate model collapse" or "prevent model collapse", would have reached other papers. Only one query runs per targeted expansion.
- `3 Fetch and recluster` — `guess`, which matters for your decision. The rerun again printed `no stable level`, so by the letter of the row it would halt on `H5` once more. I did not halt again: the level is unchanged (3, the coarsest), and your decision was to continue at it. But the stated reason for your decision no longer holds. Level 3 now scores 0.66, not 0.749. Level 4 scores higher, at 0.70, and τ − 0.05 would now choose 4. Cluster scores dropped from 0.87–0.91 to 0.75, 0.65 and 0.85. I wrote this into the `H7` sentence, and the Naming agent wrote it into the rationale.
- `3 Name the clusters` — `guess`. How to record `H7` in the `Clusters` line. The form `halted for review: no | <id>` shows a single id. I wrote `H5, H7`, and kept `reviewed by user 2026-12-09`, which refers to the `H5` review; the check accepts it.
- `3 Targeted expansion` — `minor`, a tool refusal. To keep the long `add-expand` printout out of my context, I first redirected it to a file in `graphs/model-collapse/`. The guard refused this, rightly: only the scripts write there. A `sed` filter then needed approval, which I did not ask for. Instead I ran `add-expand` once and read the last 1500 characters, which hold the new `targeted` part. That cut showed neither the `added N` line nor whether any candidate lacked an embedding. The Pool count, 293 to 296, confirms that all 3 were added.

## Halts and waivers

- `H5` — decided by you on 2026-12-09: continue at 3 clusters, with no manual override. Recorded in `Halts`.
- `H7` — `pending`. The `expect` theme "mitigations of model collapse" still has no cluster of its own after its one targeted expansion and a rerun. Its papers are split between `recursive-training-theory` (the theory of accumulation, verification and curation) and `llm-self-consuming-loops` (text-side remedies: synthesis without collapse, detection and filtering). It leaves undone Gate `G2` and steps 4 to 7.

  The decision needed is how the theme is handled. You could accept it as split across the two clusters and go on at 3. Or you could choose another level with the viewer's slider, which is a manual override: `cluster.py --level <N>`, then `assign.py remap`, then Naming for the unmatched clusters. On this rerun, the figures by level are:

  | clusters | 3 | 4 |
  | -- | -- | -- |
  | stability | 0.66 | 0.70 |

  The printout shows no finer level reaching τ.

  This is the first point at which the input's `expect` steering and the stability rule disagree in this pass.
- No waivers.

## Dispatches

Each dispatch below used the brief form of `docs/dispatch.md`: topic, job, step, `Scope:`, and `Handed over:`.

- `survey-screen` "Screening", step 3, targeted, rows 1658–1666, handed nothing else: 29768 tokens, 15 tool uses, 40138 ms.
- `survey-screen` "Reconciling", step 3, rows 1658–1666, told that earlier rows on both sheets are precedent: 62446 tokens, 19 tool uses, 73900 ms.
- `survey-pass` "Naming" after a recluster. Handed over:
  - the `cluster.py` printout from `level:` on, verbatim, with the match and `changes: none`;
  - the `remap` printout;
  - every targeted expansion so far, with what each added;
  - the `H5` decision and the action taken for the `Clustering` line;
  - that a still-missing theme is `H7`.

  75172 tokens, 22 tool uses, 118899 ms.

## Reading

- `deeper_research/gates.py`, grepped for the `Clusters` line's review wording, to see which form of `reviewed by user` / `not yet reviewed` the check accepts. This is code, not a doc. I read it because the form for recording a halt decision in that line was not settled by the docs.
- `grep` of the survey's `Clustering`, `Clusters` and `Halts` lines, to check the Naming agent's report against the disk.
- I did not read git history or list `.git/`, and I read nothing outside this directory.

## Outside calls

None. I made no direct calls to Asta, WebSearch or WebFetch in this segment.
