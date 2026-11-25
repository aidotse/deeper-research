# Runner report: `model-collapse`, step 3 to Gate `G2`

## Rows run

1. `3 Cluster` — `uv run python -m deeper_research.cluster model-collapse`. It exited 0 and printed `diagnostics: none`, choosing level 4 (stability 0.77, τ 0.75). The `done when` was met on its face: exit 0, no `STOP: H8`, and no `no structure`. But the printout showed holdout cutoffs `9999-04-01, 9999-01-01, 9998-10-01`. I traced these to a script defect, recorded it as `H3` with the decision `pending`, and stopped.
2. `any: On a halt` — I recorded the `H3` in the log's `Halts` line as `pending`. Then I ran the plain check, `uv run python -m deeper_research.check model-collapse`. It printed `OK`, with the note `halt pending (H3)`.

Not run: `Targeted expansion` (the clustering gave no diagnostic that would call for one anyway), `Fetch and recluster`, `Write the sheets`, `Name the clusters`, `Write the clusters`, `Rewrite the sheets`, `Build the viewer`, `Cluster review`, and `Gate G2`. Gate `G2` was not run. A pending halt fails `--gate` anyway (`docs/gates.md`, "Halts and waivers").

## Stalls, guesses, improvisations and tool failures

- `Cluster` — `blocker`. The defect is at `deeper_research/cluster.py:765`. It gives every paper with no `date` the date `"{year or 9999}-07-01"`. Three pool papers have neither a date nor a year in `pool.json`: `CorpusId:285608224`, `CorpusId:295054983` and `CorpusId:296124129`. Their placeholder, `9999-07-01`, becomes `latest`. The cutoffs then land at 3, 6 and 9 months before 9999-07-01.
  - Why this matters: each holdout rerun keeps 277 of the 280 papers. In effect the holdout becomes a seed rerun, not a look back in time. Holdout ARI makes up half of the stability score.
  - At level 4, holdout ARI is 0.79 and resampling ARI is 0.75, which gives 0.77. That is only 0.02 above τ. With real cutoffs (about 2026-08, 2026-05 and 2026-02, in a pool heavy with 2026 papers), the chosen level could easily differ. It might be 3 clusters, or `no stable level`.
  - What I did instead: the script has no option to set the cutoffs, and no fetch can date the three papers. Editing the code is not one of a pass's allowed actions (`docs/dispatch.md`: use the repo's scripts and nothing else). So I halted under `H3`, "writes what the spec forbids, and no allowed action repairs it".
  - Possible fixes for the user to decide between: date undated papers from the latest real date, or leave them out of `latest` and the cutoffs. Then rerun `cluster.py`.
- `Cluster` — `guess`. Classing this as `H3`, rather than noting it and going on, is my judgement. The halt list does not name a wrong-but-exit-0 clustering. Another agent might have carried on to Naming and flagged the problem in the `Clustering rationale`.
- `On a halt` — `guess`. `H4`–`H8` say that the rows up to the viewer still run after the halt, so the user can see named clusters. `H3` says nothing like that. I stopped before Naming, because naming a clustering that a fixed script would probably change would waste a dispatch. Another agent might have run on to the viewer.
- `Cluster` — `minor`. The diagnostics read `none: ... -> proceed` even though the holdout cutoffs were plainly impossible. The script does not check its own cutoffs against the pool's real date range.
- `Plan` — `minor`. My first `cat` of `inputs/model-collapse.md` was refused by the guard (`deeper_research/guard.py`). I read the file with Read instead. My first `--print Log` was a usage error, because the section is named `Retrieval log`. I also skipped a `tee` that needed approval.

## Halts and waivers

- `H3` — `deeper_research/cluster.py` computed its holdout cutoffs from the placeholder year 9999. The decision is `pending`, recorded in the `Halts` line of the `### Pass 2026-11-12` entry. The two earlier `H3` halts were already decided before this run.
- Waivers: none.

## Dispatches

None.

## Reading

- `docs/process.md`: the "Order of operations" table, "When a pass ends", and "Step 3: cluster" through "Returning to step 3". The part from "Late papers" on is more than step 3's rows strictly needed. It came in the same read.
- `docs/dispatch.md`, whole. The main session reads it before dispatching.
- `docs/gates.md`, whole.
- `docs/tooling.md`: its intro, "Clustering", "Sheets" and "Graph viewer".
- `inputs/model-collapse.md`.
- The survey's `Retrieval log`, `Clusters` and `Open work`, through `check.py --print`.
- `deeper_research/cluster.py`, lines 755–784, and its `--help`. I read these to diagnose the impossible cutoffs. That is beyond the docs, but it was needed to show that the cause is a script defect and that no option repairs it.
- `jq` queries on `graphs/model-collapse/pool.json` (dates and years) and `clusters.json` (per-level holdout and resampling ARIs), one field at a time.
- I did not read git history or `.git/`, and nothing outside this directory.

## Outside calls

None: 0 Asta, 0 WebSearch, 0 WebFetch.
