# Runner report: `model-collapse`, step 6

## 1. Rows run

1. `6 — Write the output` (main). Wrote `outputs/model-collapse.md` from the Clusters and Coreset sections, as printed by
    `uv run python -m deeper_research.check model-collapse --print Clusters` and `--print Coreset`. It has a legend, then
    the sections `Landscape`, `Assumptions`, `Gaps`, `Conditions` (the input's added target), `Questions` and `Reading`.
    - `done when`, part 1: `uv run python -m deeper_research.check model-collapse` passes. It printed `OK`, with
        `output: 25 cited IDs` and one note: the abstract-sourced `CorpusId:286833714` is cited, and is marked
        `[abstract-only]` at every citation.
    - `done when`, part 2: every claim matches the rows it cites. I checked this myself, in two ways. First, I checked
        each number and condition the output leans on against the evidence files: one file read in full (2505.19046), and
        21 more by Grep. The two `full-text` rows left out are 2610.09409 and 2503.02879. Their claims rest on the rows'
        cells alone. Every grepped detail matched its quote. Second, I re-read the draft against the rows. That re-read
        found and fixed about a dozen mismatches.
        Among them were a dissent row (2611.08892) cited as clean evidence of collapse, a wrong count ("four" rows that
        were five), a tension the rows did not back (dropped), "prevents" where the row says "can prevent", and a dropped
        condition (the power-law rate holds only inside the verifier's local basin). No independent agent reviewed this.
        The Step 7 audits (`faithfulness.md`) are what test it.
- `Open work` has no `Unbacked phrases` item, so no claim needed a full-text check with `deeper_research/fulltext.py show`.
    No row's evidence contradicted a claim, so no Verification dispatch was needed.
- Nothing was committed. The row does not ask for a commit, and the branch is `master`.

## 2. Stalls, guesses, improvisations and tool failures

- `6`, `guess`: the input's second seed, 2404.01413, is in the pool but not in the coreset. The input says "I want both
    sides represented". `check.py` fails an output that cites an ID outside the coreset, so the output cannot name it. I
    did not add it to the coreset, because no role fits it: the anchor is taken, it is not recent enough to be the
    frontier, and it supports the cluster's claim rather than dissenting. Instead, the legend describes it in words,
    without its ID, and says the accumulate side is argued from other rows (2505.19046, 2307.01850, 2311.16822). Another
    agent might have dispatched Selection and Verification to add it, for example as a second anchor.
- `6`, `guess`: the pass ran past four decided halts. Following `docs/process.md`, "When a pass ends", item 4, the
    legend says what is missing: nothing for the two `H3`s; a below-threshold level chosen by the user for `H5`; and no
    mitigations cluster for `H7`. The legend also names the four papers that could not enter the pool, and says the
    output precedes the coverage test. The docs do not say whether these last two belong in a legend.
- `6`, `guess`: the docs ask that `Assumptions` be ranked "by likelihood and feasibility", without defining either. I
    ranked by how much verified dissent bears against each assumption, and by how cheap a test would be. I stated this
    criterion in the output.
- `6`, `guess`: the input's open question on today's scale is in its `Context`, so it is not a target. I answered it
    briefly at the end of `Conditions`, since it turns on the data regime. Another agent might have left it out, or given
    it its own section.
- `6`, `guess`: the number of generations is part of the `Conditions` target, but some rows do not record it. In the
    `Conditions` table I wrote "not stated" for those rows, rather than reading the count from the full text.
- `6`, `minor`: my first version put the legend under a `## Legend` heading. The check failed twice on it: "output cites
    abstract-sourced papers but has no legend for [abstract-only] before its first section", and a stray-marker failure
    on line 8. `docs/formats.md` says only that the output "opens with a short legend". That the legend must sit before
    the first `##` heading is stated in `check.py`'s docstring, not in the spec. I turned the heading into a plain lead-in
    (`Legend:`).
- `6`, `minor`: `docs/formats.md` does not say that an output may cite only coreset IDs. I learned it from `check.py`
    while deciding how to cite (section 5).
- `6`, `minor`: `uv run mdformat outputs/model-collapse.md` failed: "Failed to spawn: mdformat". mdformat is available
    only through the pre-commit hook. A few lines of the output are longer than 120 characters; the hook will rewrap them
    at commit.
- `6`, `minor`: three tool refusals. Two came from the harness: "A variable in this command can't be checked before it
    runs", once for a `$?` and once for a shell loop over evidence files. One came from the pass's guard, which refused
    `sed` on `surveys/model-collapse.md` ("Read it with the Read tool"). Each time I used the Read or Grep tool instead.

## 3. Halts and waivers

- No new halt and no waiver in this run.
- The survey's `Halts` line already held four halts: `H3` twice, `H5` and `H7`. Each is decided, with no `pending`.
    `Waivers` is `none`.

## 4. Dispatches

None. Step 6 is run by the main session, and no row needed a Verification or Condition check dispatch.

## 5. Reading

Beyond the step 6 row, its section ("Step 6: write the output") and `docs/formats.md`'s output section, I read the
following, and why:

- `docs/process.md`, order of operations (lines 1–112): to find the row and its `done when`.
- `docs/process.md`, "When a pass ends": to learn what the legend must say once a pass continues past a halt.
- `docs/formats.md`, the survey and retrieval-log sections (lines 147–506) and `Coreset Spec`: for the output's
    sections, the default targets and the admissible forms of a gap.
- `inputs/model-collapse.md`: for the targets, the dimensions and the input's questions.
- The survey's `Open work` section, by `check.py --print "Open work"`: to check for `Unbacked phrases`, which step 6
    must settle. This is a third section, beyond the two step 6 says to read.
- The survey's `Halts` line (line 26) and `Gates` line, read directly: for the legend.
- A Grep of the survey for 2404.01413: to confirm the seed is in the pool.
- `graphs/model-collapse/evidence/`: one file in full (2505.19046), and Grep over 21 of the others, to check details,
    as step 6 asks.
- `deeper_research/check.py`, the output check and its regexes (about lines 59–108 and 636–695): to learn how it reads
    citations, `[abstract-only]` markers and absence claims.

I did not read git history and did not list `.git/`. I read no file outside this directory, apart from the harness's
saved copy of the `--print Coreset` output, which the tool wrote under `~/.claude/projects/` because the printout was too
long to show inline.

## 6. Outside calls

None: 0 Asta calls, 0 WebSearch, 0 WebFetch.
