# Runner report: pass of 2026-12-08, `model-collapse`, pause 4 (after Gate `G3`)

This segment ran step 4, from `Set up the coreset blocks` through Gate `G3`, which passed.

## Rows run

1. `4 Set up the coreset blocks`. I wrote one `###` block per cluster, in the Clusters table's order: `recursive-training-theory`, `llm-self-consuming-loops`, `ai-text-prevalence` and `self-consuming-generative-models`. Each has the 13-column header: the nine standard columns, then `evidence`, `regime` and `modality`, then `source`. Done when: met. The blocks match the Clusters table, and the check printed `OK`.
2. `4 Select per cluster: anchor, frontier, dissent`. Two `survey-pass` "Selection" dispatches ran in parallel, with blocks paired in table order:
   - Block A, `recursive-training-theory` and `llm-self-consuming-loops`: 9 rows. It covered both seeds; `2404.01413` went in as an extra `frontier`.
   - Block B, `ai-text-prevalence` and `self-consuming-generative-models`: 6 rows.

   Every `high` cluster has 2 partial dissents, and no role is empty. Neither agent found a dissent paper outside the pool. Done when: met. After `bib.py`, which wrote 15 entries, the check printed `OK`.
3. `any After every dispatch` (both Selection agents). I checked the 15 rows on disk against both reports, and ran `bib.py` (exit 0). From the agents' returns, I wrote:
   - `Dissent searches`: one entry per `high` cluster, 3 in all;
   - 15 Open work `Rows needing verification` items;
   - 2 `Tokens` entries.

   The check printed `OK`. It noted that the `recursive-training-theory` anchor is not the in-degree leader, "fine if deliberate"; it is deliberate, see below.
4. `4 Bridges`: not run. The check notes no pair of clusters trading papers without a bridge. No cluster is marked `(internally divided)`.
5. `4 Rewrite the sheets`. `sheets.py` exited 0. Done when: met.
6. `4 Fringe`. One `survey-pass` "Fringe selection" dispatch added 9 `fringe` rows, each in its computed cluster's block, and their 9 `Rows needing verification` items. By block:

   | block | fringe rows |
   | -- | -- |
   | `recursive-training-theory` | 1 |
   | `llm-self-consuming-loops` | 2 |
   | `ai-text-prevalence` | 4 |
   | `self-consuming-generative-models` | 2 |

   Done when: met. After `bib.py` (24 entries), the check printed `OK`: 24 rows, 24 unique IDs, all `abstract`.
7. `any After every dispatch` (Fringe selection). `bib.py` and the check, as above, and `Tokens`. The coreset now has 24 rows; Open work holds 24 `Rows needing verification` items.
8. `4 Gate G3`. `check --gate G3` printed `G3 passed`. I wrote `Gates: ... G3 2026-12-09`, and the plain check printed `OK` again. Done when: met.

The coreset now has 24 rows, all `source` `abstract`:

| cluster | anchor | frontier | dissent | fringe |
| -- | -- | -- | -- | -- |
| `recursive-training-theory` | 1 | 2 | 2 | 1 |
| `llm-self-consuming-loops` | 1 | 1 | 2 | 2 |
| `ai-text-prevalence` | 1 | 1 | 0 | 4 |
| `self-consuming-generative-models` | 1 | 1 | 2 | 2 |

## Stalls, guesses, improvisations and tool failures

- `4 Select per cluster` (block A) — `guess`. Two records of one paper. `CorpusId:271448069` (Shumailov et al., *Nature* 2024) and the seed `2305.17493` (its arXiv preprint) are two pool rows; Orient had flagged this at step 1. The agent treated them as one paper: an anchor row under the arXiv ID, with `Nature 2024` as its venue. It asked me to merge the *Nature* record into the arXiv one in the pool, with a `Corrections to existing rows` entry.

  I did not merge. No script performs a merge, and the Pool table is "never written by hand" (`docs/formats.md`), so it would have to be a hand edit. The check does not flag the pair, because the titles differ and Semantic Scholar has no shared arXiv ID. So the pool still counts the paper twice, and the check notes the anchor is not the in-degree leader. Another agent might have made the merge by hand.
- `4 Select per cluster` (block A) — `guess`, the agent's. Ranking the `llm-self-consuming-loops` frontier. None of the cluster's frontier candidates is on the naming sheet's top-5 rate list. So the agent ranked them by hand, from `pool.json`'s `date`, `citations` and `fetched` fields. It chose `2609.40295` over `2606.28438`, on 1 citation against 2. It also notes that `2609.40295` has no recursive loop (`regime` `n/a`), which makes it an odd frontier for this cluster. This is a tooling gap: `sheets.py` gives rates for the top 5 only.
- `4 Select per cluster` (block B) — `guess`, the agent's. The `ai-text-prevalence` frontier. All 4 frontier candidates in the cluster have 0 citations. The tie-break by lowest ID would pick `2607.09705`, an essay with no result. The agent took the lowest-ID candidate that reports a measurement, `2610.36631`, and the row says so.
- `4 Select per cluster` (block B) — `guess`, the agent's. It flagged `2404.03242`, which substitutes generated images into training once, as possibly covered by the input's `exclude` on single-use synthetic data. That paper stays in the pool and was not selected. I did not re-screen it.
- `4 Select per cluster` — `minor`. Several cells were drafted from Asta snippets, and a few dimension values are uncertain; the agents list them. Verification re-derives every cell.
- `4 Fringe` — `guess`, the agent's. It kept 9 `fringe` rows, within the 5 to 10 the gate asks for. Two of them, `2510.04226` and `2608.19437`, both measure diversity across model releases. It kept both because their ideas differ and their trends are opposite. A stricter reading of "an idea no other row has" would keep one.
- `4 Fringe` — `minor`. The agent did not run `bib.py`, since its brief names no bib file, so I ran it. `bib.py` met HTTP 429 from the arXiv API and fell back to the abstract pages, as its spec says. It exited 0.
- `any After every dispatch` — `minor`. The Selection agents returned their `Rows needing verification` items as a list on one line. I wrote one Open work bullet per row, in the form already in the file.

## Halts and waivers

None new. `H5` and `H7` stand as you decided them on 2026-12-09. No halt is pending, and there are no waivers.

## Dispatches

Each dispatch below used the brief form of `docs/dispatch.md`: topic, job, step, `Scope:`, and `Handed over:`.

- `survey-pass` "Selection", `recursive-training-theory` and `llm-self-consuming-loops`. Handed over:
  - the 2 clusters with their `high` alignments;
  - the check's lines for them;
  - the 33 frontier candidates, pasted;
  - the 2 seeds, both in `recursive-training-theory`;
  - the `Dimensions` line;
  - the input's `exclude` lines, verbatim;
  - a note on the two Shumailov records.

  176265 tokens, 46 tool uses, 1420066 ms.
- `survey-pass` "Selection", `ai-text-prevalence` (`medium`) and `self-consuming-generative-models` (`high`). Handed over the same, except no seeds and no note. 166741 tokens, 48 tool uses, 1305336 ms.
- `survey-pass` "Fringe selection". Handed over: the path of `fringe-sheet.md`, and the `Dimensions` line. 125893 tokens, 37 tool uses, 478113 ms.

## Reading

- `grep` of the Pool table for the 2 seeds' clusters, to hand each to the right Selection block.
- `check --print Coreset`, cut to 4 columns, to check both Selection reports against the disk.
- The end of `surveys/model-collapse.md` (its Open work), with the Read tool, to place the new items.
- I did not read git history or list `.git/`, and I read nothing outside this directory.

## Outside calls

None. I made no direct calls to Asta, WebSearch or WebFetch in this segment.
