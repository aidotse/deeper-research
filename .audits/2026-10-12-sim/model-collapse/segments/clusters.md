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

## Iteration 2

### Run

- `Runner` — headless `claude -p`, session `2fe65825-cb70-450d-ad9e-908a4ab85d5b`. Prompt: `runs/clusters-2.prompt.md`,
  the same as iteration 1's. Steering: none.
- `From` — checkpoint `sim-checkpoint-model-collapse-pool` (`0ec407d`); the code and docs at `1937b3c`, with `E72`'s fix.
- `Outcome` — $3.37. The JSON reports only the last 2 turns (6 s): the runner had set itself a reminder to wait for its
  agents, and its last turns ended it, so the run's length is lost (`UNVERIFIED`). `cluster.py`: holdout cutoffs
  2026-08-23, 2026-05-23, 2026-02-23; level 3 at 0.70, 4 at 0.74, `no stable level` (excess over random 0.31, 18% of
  papers with fewer than 10 references). Targeted expansion of the two smallest clusters: `c3` (69 papers, theme
  "AI-generated text", rows 1459–1617) and `c2` (94 papers, "language model collapse", rows 1618–1714); three
  screening agents. Row 1585's abstract is the one word "and"; its agent returned `STOP: H3`, and the runner recorded
  `H3` `pending`. Report: `runs/clusters-2-report.md`.
- `Collected` — `runner.sh collect`: nothing written outside the topic's files.
- `Guards` — 3 refusals (`runs/clusters-2-guard.jsonl`): the runner's `cat` of the input (`shell-read`); its redirect
  of `cluster.py`'s printout into `graphs/` (`write-graphs`); a screening agent's `printf` pipeline (`screen-shell`).
- `Dispatches` — screening 78323 (100 rows), 82147 (100 rows, `STOP: H3`), 56657 (56 rows).

### Findings

- `E76` — `blocker`, a defect in the harness's code. `screen.abstract_cell` dropped an abstract only when it had no
  letter or opened with a reference list, so Semantic Scholar's one-word abstract "and" (row 1585, "ドリカムとmoonshot")
  reached the sheet, where it may not be judged, and `add-expand` cannot run with it unjudged. The next-shortest
  abstract on the sheet has 8 words and is judgeable.
- `E77` — `minor`, a measurement for the spec. On `no stable level` the spec expands "the 2 thinnest regions, the two
  smallest clusters at the level chosen", and calls the rule a first guess "to be revisited on a real pool". On this
  pool the chosen level is 3, so the two smallest clusters hold 69 and 94 papers: not thin. Whether the expansion helps
  stability shows only once a run reaches the recluster.
- `E78` — `minor`, `E63` recurring. The runner took each region's theme from its titles, as the spec says; "AI-generated
  text" matched 1,603 papers, and most of its 50 most-cited were detectors, which screening rejects.
- `E79` — `minor`. The runner collected both regions before one round of screening; the order-of-operations row reads
  "per region, … collect …; then step 2's Screen and Add rows, for the new rows", which allows it.
- `E80` — `minor`. Small things: the `Halts` sentence leaves out the round's counts, which no script had printed yet; two
  region seeds had 0 backward references; both `collect` runs met 429s and recovered within their retries; the
  permission check refused `PIPESTATUS` and `echo $?` forms; one screening agent swapped two rows' reasons and
  corrected them.

Spot checks: none; no cluster was named.

### Fixes

- `E76` — decided by the user, 2026-11-25, on the auditor's recommendation: an abstract of fewer than five words counts
  as none, so the fallbacks apply (another record's abstract, the arXiv record's, the tldr, else `no abstract`). The
  auditor added a second condition, fewer than 40 characters, so that a real abstract in a language written without
  spaces, one "word" long, is kept. `deeper_research/screen.py`: `stub`, in `abstract_cell`, which every path to a
  sheet uses, the tldr's included. `docs/tooling.md`, "Expansion candidates", says so. Gate fixtures with one-word
  placeholder abstracts lengthened. The independent review found no bug: on all the repo's candidates the shortest
  abstract is 8 words and the shortest tldr 13, so nothing real is dropped. Taken from it: tests of the 40-character
  boundary and of a stub tldr; a repeated phrase in the docs. Left as is: a stub row already on a sheet stays until its
  candidate is removed from both `expand.json` and the sheet; progress saved by an interrupted `collect` under the old
  code keeps its stubs; placeholder text of five words or more still passes, as before. Tests: 253 pass. Commit
  `4fedb23`.
- `E77`–`E80` — no change; `E77` watched.
- Docs, before → after: `docs/tooling.md` 42545 → 42612 B.

### Result

Not converged: `E76` is `blocker`. Next: iteration 3 from the same checkpoint.

## Iteration 3

### Run

- `Runner` — headless `claude -p`, session `9e7ef27d-d4b6-4e67-8f8d-83985d7f6b0d`. Prompt: `runs/clusters-3.prompt.md`,
  the same as iteration 2's.
- `From` — checkpoint `sim-checkpoint-model-collapse-pool` (`0ec407d`); the code and docs at `1e018f5`, with `E72`'s and
  `E76`'s fixes.
- `First leg` (25 turns, 586 s, $8.28) — `cluster.py`: `no stable level` (3 at 0.70, 4 at 0.74). Targeted expansion of
  the two smallest clusters, `2403.07183` ("AI-generated text", 158 rows) and `2311.16822` ("language model collapse",
  97 rows); three screening agents, a Reconcile (row 1679 to `no`), `add-expand` 3 added and 252 rejected. Fetch, 283
  papers; recluster: still `no stable level`, so the coarsest level and `H5`. Naming: three clusters, all `high`; the
  input's `expect` theme "mitigations of model collapse" missing, so one targeted expansion of the theme ("mitigating
  model collapse", 9 rows, 1 added; its screening agent stopped on the usage limit with every row judged). Recluster:
  every cluster matched (99%, 100%, 97%), still no level reaching τ (3 at 0.66, 4 at 0.72); `H7`. Naming again for the
  clustering lines; sheets; viewer; `G2` failed on the two pending halts only. Report kept as
  `runs/clusters-3a-report.md`.
- `Steering` — the halts' decisions, the auditor's as content calls (the user's ruling of 2026-11-13), given as the
  user's in `runs/clusters-3b.prompt.md`: `H5`, continue at 4 clusters with the slider, the most stable level (0.72),
  which splits the theory cluster into its theory papers and the self-consuming image and diffusion papers; `H7`,
  continue without a mitigations cluster, the theme carried across clusters. The auditor's slip: the `H7` text said the
  theme's theory sits in one cluster and its methods in another, true at 3 clusters; at 4 its methods split between the
  image and the language-model clusters. The runner noticed, kept the decision as given, and wrote the rationale as it is.
- `Second leg` (18 turns, 462 s; $10.44 cumulative) — `cluster.py --level 4`, logged as a manual override; `remap` and
  Naming of the new cluster (`image-self-consuming`) and the renamed one; sheets; viewer; `G2` passed. Report:
  `runs/clusters-3-report.md`.
- `Dispatches` — 9, 610072 tokens: screening 66822, 74715, 68509 (83–86 rows), 32520 (9 rows, stopped); Reconcile 83818
  (255 rows), 46872 (9 rows); Naming 75986, 62983, 97847.
- `Collected` — `runner.sh collect`: nothing written outside the topic's files. `--gate G2` and the plain check pass in
  the repo.
- `Guards` — 7 refusals (`runs/clusters-3-guard.jsonl`): the runner's `cat`, redirects into `graphs/` and `/tmp`, and
  similar; each logged, none blocking.

### Findings

- `E81` — `minor`. After a recluster that matched every cluster, the runner dispatched Naming again only to bring the
  `Clustering` lines up to date, and judged no row asked for it. The rows do: after "Fetch and recluster" the order runs
  on through "Write the sheets" and "Name the clusters", whose `writes` include `Clustering`.
- `E82` — `minor`. `cluster.py`'s curve printed the 4-cluster level as "0.75" (0.7479) on the line before "no level
  reaches stability 0.75". The `level:` line and the τ sensitivity line were right, and the runner read them; a reader of
  the curve alone would not.
- `E83` — `minor`, `E77` measured. The two smallest clusters on `no stable level` held 69 and 94 papers. Their targeted
  expansions screened 255 rows and added 3 papers, and stability fell rather than rose (4 clusters 0.74, 0.75, 0.72
  over the three runs). One region's shared phrases were already step 1's themes; the other's phrase matched 6 papers
  and added none. The spec calls the rule a first guess to revisit on a real pool; this is that pool's evidence.
- `E84` — `minor`, as `E55`. The first Reconcile returned its decision with a parenthetical; `g1.reconciliation` refused
  the line, and the runner removed the parenthetical. For the second, its brief spelled out the form, and the line
  passed.
- `E85` — `minor`. The runner's small guesses within the spec: the theme phrases for the regions and the `expect` theme,
  written as papers write them, as the spec says; three screening blocks of about 85 rows; the expansion for `H7` run
  while `H5` was pending, as the Cluster review row allows; Open work's `Clusters not yet reviewed by the user` written
  by hand, as `docs/formats.md` gives it to the main session; the `Clusters` line naming two halts; the plain check's
  `next G3` while `G2` was blocked; the Naming agent's inline `jq` read of `clusters.json`.

The fixes of iterations 1 and 2, as exercised: `E72`, the cutoffs counted back from the newest real date (2026-08-23,
2026-05-23, 2026-02-23); `E76`, no stub abstract reached a sheet.

Spot checks:

- Every cluster's name and definition, against the papers in its section of the naming sheet: 4 clusters, 4 checked, 0
  wrong. `image-self-consuming` also holds a few papers with no image generator retrained, such as `2209.03942` (data
  feedback loops in classifiers), which its definition's "analyse such loops" stretches to cover; its clusterwise score
  is 0.60, at the line below which a cluster counts as unstable. The theory and prevalence clusters' central claims are
  claims a paper could contradict.
- Scope: the Naming agent flagged four pool papers as possibly out of scope from their titles ("Can Large Reasoning
  Models Self-Train?", "KORMo", "What's In My Big Data?", "CapsFusion"). They were screened in at step 2 or 3, with
  reasons; the auditor's call, as steering: they stand.

### Result

Converged: no `blocker`, `guess` or `silent` finding, and the spot checks found no wrong name or definition. The
iteration's end state is the `clusters` checkpoint.
