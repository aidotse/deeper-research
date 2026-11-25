# Segment `clusters`

Step 3: clustering, targeted expansion, naming, and `--gate G2` (`docs/audits.md`, "Segments"). Starting state:
checkpoint `sim-checkpoint-model-collapse-pool` (commit `0ec407d`): the survey through step 2, `G0` and `G1` passed, a
pool of 280 papers, 227 with an arXiv ID. From this segment on, every iteration meets the same papers, so a difference
between iterations comes from a fix or from the agents' variability. A targeted expansion still retrieves, through
Semantic Scholar. Spot checks (`docs/audits.md`, "Spot checks per segment"): every cluster's name and definition,
against the papers in its section of the naming sheet.

Watch (from `simulation.md`, "Inherited, by segment"): the guesses the tabletop found on `H6` at naming, on the scope of
a targeted expansion, and on telling whether a region is still thin; the viewer, never rendered in a browser; the
input's `expect`, which may trigger `H7`. Also `W3`, the per-brief reading lists; and Semantic Scholar's 429s (`E66`),
should a targeted expansion meet them.

## Iteration 1

### Run

- `Runner` — headless `claude -p`, session `74eaab0c-560e-4fba-a78b-788df36ba1ca`. Prompt: `runs/clusters-1.prompt.md`,
  `pool`'s prompt with the steps and gate changed to step 3 and `G2`. Steering: none.
- `From` — checkpoint `sim-checkpoint-model-collapse-pool` (`0ec407d`); the code and docs at `8e80909`.
- `Outcome` — 29 turns, 148 s, $1.06; no dispatch. `cluster.py` exited 0 choosing level 4 (stability 0.77), but printed
  holdout cutoffs `9999-04-01, 9999-01-01, 9998-10-01`. The runner traced them to the code, recorded `H3` `pending`, and
  stopped before Naming. Report: `runs/clusters-1-report.md`.
- `Collected` — `runner.sh collect`: nothing written outside the topic's files.
- `Guards` — 1 refusal (`runs/clusters-1-guard.jsonl`): the runner's `cat` of the input (`shell-read`).

### Findings

- `E72` — `blocker`, a defect in the harness's code that no gate or diagnostic caught. `deeper_research/cluster.py` dated
  a paper with neither a date nor a year `9999-07-01`, and took the pool's latest date from all papers, so three such
  records made the latest date 9999-07-01 and every holdout kept 277 of 280 papers. Half the stability score then
  measured almost nothing, and the run chose level 4 at 0.77, just above τ. `match.py` and `recursive.py` had copied the
  same line. Rerun with the fix (below), the cutoffs are 2026-08-23, 2026-05-23 and 2026-02-23, and no level reaches
  τ: 3 clusters at 0.70, 4 at 0.74, the diagnostic `no stable level`, which calls for a targeted expansion and, if still
  unstable, `H5`. The defect had hidden that.
- `E73` — `minor`. The runner chose `H3` for a script that exited 0 with output the spec forbids, and judged that another
  agent might have gone on. `H3`'s "writes what the spec forbids, and no allowed action repairs it" covers it, and the
  fix removes the occasion.
- `E74` — `minor`. The runner stopped at the halt, before Naming, and noted that `H4`–`H8` run on to the viewer while
  `H3` says nothing. "How a halt works" settles it: the agent that meets the condition stops its job; only the
  clustering halts say otherwise.
- `E75` — `minor`. The runner's own slips: a usage error on `check.py --print Log` (the section is `Retrieval log`).

The three undated records (`CorpusId:285608224`, `CorpusId:295054983`, `CorpusId:296124129`) are thin Semantic Scholar
records with no year, venue or, for one, authors. Each is another record of an arXiv paper: `295054983` of `2507.03933`,
already in the pool (expansion rows 820 and 1085); `296124129` of `2602.14029` (a WebSearch, 2026-11-25), not in the
pool under that ID; `285608224` shares its first words with `2511.12804`, in the pool, but whether it is the same work is
`UNVERIFIED`. The "another record" check matches by ID or title, and these titles differ. `E54`'s ruling (a retitled
version is a paper of its own) lets them stand.

Spot checks: none; no cluster was named.

### Fixes

- `E72` — decided by the user, 2026-11-25, on the auditor's recommendation: the cutoffs count back from the newest dated
  paper, and a paper with neither a date nor a year is left out of every holdout. `deeper_research/cluster.py`:
  `paper_dates`, `newest` and `holdout_cutoffs`, which `match.py` and `recursive.py` now use instead of their copies.
  `docs/process.md`, step 3, the `time holdout` bullet, says so. Tests: 5 in `tests/test_cluster_dates.py`.
  The independent review found the cutoffs could still move on a paper with a year alone, later than every real date
  (S2 often gives a forthcoming venue's year with no date); fixed: the cutoffs count from real publication dates only,
  per subset in `match.py` and `recursive.py` too. Also fixed: two blank lines `ruff format` wanted, and a NOTE that gave
  the wrong reason when no paper has a date. Left as is: `match.py history` takes its snapshot cuts by count over all
  papers, undated ones included (an experiment, as before the change); undated papers count in the 30% rule's
  denominator, as "of the pool" says. Tests: 6 in `tests/test_cluster_dates.py`; 244 pass. Commit `78e1994`.
- `E73`–`E75` — no change.
- Docs, before → after: `docs/process.md` 87472 → 87715 B.

### Result

Not converged: `E72` is `blocker`. Next: iteration 2 from the same checkpoint, on the fixed code, which will meet the
`no stable level` diagnostic the defect hid.
