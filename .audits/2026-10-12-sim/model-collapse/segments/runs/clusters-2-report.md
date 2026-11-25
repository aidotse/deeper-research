# Runner report: model-collapse, step 3 to Gate G2

The run stopped at a halt, `H3`, during step 3's targeted expansion. Gate `G2` did not run.

## Rows run

1. `3 Cluster` — `uv run python -m deeper_research.cluster model-collapse`. It exited 0 and wrote `clusters.json`. The
   chosen level is 3 clusters, at stability 0.70; the next finer level, 4 clusters, is at 0.74. The diagnostic is
   `no stable level`: no level reaches τ 0.75, and 18% of papers have fewer than 10 references. The excess over the null
   model is 0.31, so this is not `no structure`. Done when: met, since `no stable level` is acted on in the next rows.
2. `3 Targeted expansion` (on `no stable level`: the 2 thinnest regions).
   - `uv run python -m deeper_research.sheets model-collapse` exited 0.
   - Region `c3` (69 papers, first paper `2403.07183`):
     `expand collect --targeted 2403.07183,2406.07016,2404.01268,2403.16887,2412.18148 --query "AI-generated text"`.
     It appended rows 1459–1617.
   - Region `c2` (94 papers, first paper `2311.16822`):
     `expand collect --targeted 2311.16822,2311.09807,2412.14689,2407.12835,2502.15654 --query "language model collapse"`.
     It appended rows 1618–1714.
   - Screening: three `survey-screen` agents ran in parallel, on rows 1459–1558, 1559–1658 and 1659–1714. Every row
     is judged except row 1585.
   - The agent on rows 1559–1658 returned `STOP: H3`. Row 1585's abstract cell holds only the word "and", and the spec
     forbids judging a row with no abstract.
   - Done when (`add-expand` exits 0 with every new row judged): not met. The pass halted (`H3`).
3. `any After every dispatch` — I appended `Tokens` for the three dispatches. No pool rows were added, so there was no
   fetch. `deeper_research/check.py` exits 1. Its failures are all open work of the targeted expansion, pending
   `add-expand`: `g1.expansion-screened` (row 1585), `g1.expansion-added` and `g1.expansion-line`. It also notes that the
   `H3` halt is pending.
4. `any On a halt` — I recorded `H3` in `Halts` as `pending`. Done when: awaiting the user's decision.

Not run, because the halt left them undone: Reconcile expansion verdicts; Add expansion candidates (`add-expand`);
Fetch and recluster; Write the sheets; Name the clusters; Write the clusters; Rewrite the sheets; Build the viewer;
Gate `G2`.

## Stalls, guesses, improvisations and tool failures

- `Targeted expansion` — `blocker`. Row 1585 (`924945da8bf88764e347ecdb7eb09df6b1aac43b`, "ドリカムとmoonshot") was put
  on the sheet with the abstract "and". `deeper_research/expand.py collect` drops an abstract only when it has no letter,
  or when it opens with a reference list (`docs/tooling.md`, "Expansion candidates"). A one-word filler abstract passes
  that filter.
  - Why it blocks: the row may not be judged from its title. A sheet may not be edited by hand. Rerunning `collect` only
    appends new rows. And `add-expand` refuses while any row is unjudged.
  - What I did instead: I checked the row on disk, confirmed the agent's report, and recorded `H3` as `pending`.
    `docs/process.md` lists "a sheet row that may not be judged" under `H3`.
  - Likely fix (UNVERIFIED as a design choice): count an abstract with too few words as none in `screen.py`, then rerun
    `collect` so that the row is reclassified.
- `Targeted expansion` — `guess`. I picked each region's theme phrase from its titles: "AI-generated text" for `c3` and
  "language model collapse" for `c2`.
  - Why it is a guess: the rule says only "the phrases the region's titles share". Other phrases were possible, such as
    "LLM-generated" or "synthetic text". "LLM-assisted writing" was already a step-2 theme, so I did not reuse it.
  - "AI-generated text" is broad. It matched 1603 papers, of which `collect` keeps the 50 most-cited, and most of those
    were screened out as detection papers.
- `Targeted expansion` — `guess`. The two thinnest regions were taken to be the two smallest clusters, as the text in
  "When stability fails" says. At 3 clusters those are `c3` (69 papers) and `c2` (94 papers), both far from thin.
- `Targeted expansion` — `guess`. I ran both regions' `collect` before screening, so that one round of Screening covered
  both. The order-of-operations row reads as if each region gets its own Screen and Add rows.
- `Targeted expansion` — `minor`. Two seed papers of the regions returned 0 backward references: `2403.16887` and
  `2407.12835`. I took this as a data property and not a failure.
- `Targeted expansion` — `minor`. Both `collect` runs hit Graph API 429s. They recovered by their own retries.
- `Cluster` — `minor`. My first attempts to capture the printout with `2>&1; echo EXIT=...` and `${PIPESTATUS}` were
  refused by the permission check. A later `echo "exit=$?"` on `check` was refused too. I reran each command bare.
- `Orientation of the run` — `minor`. The guard refused two of my commands:
  - `cat` of `inputs/model-collapse.md`. I used Read instead.
  - A redirect of the clustering printout into `graphs/model-collapse/`. I ran the command without the redirect.
- `Screening rows 1559–1658` — `minor` (as reported by the agent). The agent had one guard refusal, for a stray
  `| head -0`. It also mixed up two rows' reasons (1632 and 1633) and corrected them in a later batch. Neither verdict
  changed.
- `After every dispatch` — `guess`. I left the counts of in- and out-of-scope rows for this round out of the halt
  sentence. No script has printed them yet; `add-expand` will. The formats doc says log numbers come only from
  printouts.

## Halts and waivers

- `H3` — row 1585 of `expand-screen.md` cannot be judged, so the targeted expansion's `add-expand` cannot run. It is
  recorded in the survey's `Halts` line with the decision `pending`. Options for the user:
  - fix the collector's abstract filter and rerun `collect`;
  - authorise removing or reclassifying the row;
  - or decide otherwise.
- Waivers: none.

## Dispatches

| brief | tokens | tool uses | duration |
| -- | -- | -- | -- |
| `survey-screen` "Screening", rows 1459–1558 | 78323 | 23 | 118.4 s |
| `survey-screen` "Screening", rows 1559–1658 (`STOP: H3`) | 82147 | 23 | 135.9 s |
| `survey-screen` "Screening", rows 1659–1714 | 56657 | 20 | 78.7 s |

Each brief was the dispatch.md template: `Topic: model-collapse. Job: Screening (docs/dispatch.md, "Briefs"), step 3
(targeted expansion) of the pass of 2026-11-12. Scope: rows <a>–<b> of graphs/model-collapse/expand-screen.md.
Handed over: nothing else.` Each brief also told the agent to judge in batches as it went, to resolve every `maybe`, and
to re-read its rows at the end.

## Reading

- From `docs/dispatch.md`, I read the whole file, not just the sections my rows needed. I wanted the main-session rules
  and the Screening and Naming briefs.
- From `docs/gates.md`, I read lines 1–113, which is wider than the `G2` row alone. I wanted the rules on halts and
  gates.
- From `docs/formats.md`, I read the "1. Retrieval log" and "2. Clusters" sections. I needed the formats of `Tokens`,
  `Expansion`, `Halts` and `Clustering`, and the Clusters table for the Naming brief I expected to write.
- From `docs/tooling.md`, I read "Expansion candidates" and "Screening sheets", for the `--targeted` syntax.
- From `docs/process.md`, I read "Screening for scope", to check the STOP against the no-abstract rule.
- I did not read git history and did not list `.git/`. I read no file outside this directory, apart from the harness's
  own task notifications.

## Outside calls

None. I made no direct calls to Asta, WebSearch or WebFetch. The only network use was the repo's scripts
(`deeper_research/expand.py collect`, to the Graph API).
