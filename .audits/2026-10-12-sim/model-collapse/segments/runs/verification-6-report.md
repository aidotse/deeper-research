# Runner report: `model-collapse`, step 5, ten rows

Pass of 2026-11-12, run on 2026-12-02. Scope: step 5, from "Fetch the full texts" through "Bibliography, checks and
sheets", for the ten steered rows. Gate `G4` was not run.

## 1. Rows run

1. `5 — Fetch the full texts`: ran `uv run python -m deeper_research.fulltext model-collapse <the ten IDs>`, as the
    steering asked, instead of `--abstract`. Done when: exit 0. All ten were fetched, so no row is uncheckable. Nine came
    from arXiv HTML. One, `2405.13977`, came from PDF, so I checked its bibliography cut by hand. The cut covered lines
    522-750 and kept the text from "A PLE as Bayesian and Frequentest Estimation". The `[bibliography removed]` marker
    (line 525 of the file) sits right after the Conclusion, and the appendix follows. A search for reference-style lines
    ("arXiv preprint", "In Proceedings", "Advances in Neural") found none in that paper, or in the other nine. So no
    line range was handed over.
2. `5 — Characterise and verify`: three `survey-pass` "Verification" dispatches, run in parallel (section 4). Done when:
    every row verified, corrected or uncheckable. All 10 rows are now `full-text`, each with an evidence file.
    Corrections: none, since all ten were `abstract` drafts. Uncheckable: none.
3. `any — After every dispatch`, run once, after all three agents had returned. I ran `deeper_research/bib.py` (26
    entries) and then `deeper_research/check.py`, which printed `OK`. No pool rows were added, so neither `pool.py` nor
    `assign late` ran. I appended three `Tokens` entries and wrote `Corrections to existing rows: none`. I removed the
    ten verified rows from Open work's `Rows needing verification`; the other 16 are untouched. I also spot-checked the
    disk against the agents' reports. All ten rows say `full-text`, the ten evidence files exist, and the
    `image-self-consuming` block matches what its agent reported.
4. `5 — Replace uncheckable rows`: not needed, since no row was uncheckable. `H10`, counted over the ten rows as the
    steering asked: 0 of 10 still `abstract` (0%). That is under 20%, so the halt does not trigger.
5. `5 — Bibliography, checks and sheets`: ran `bib` (26 entries), then `check` (`OK`), then `sheets`, which wrote
    `naming-sheet.md` and `fringe-sheet.md`. All three exited 0, so the row is done. I wrote `Coreset: 26 rows` from the
    check's row count.

## 2. Stalls, guesses, improvisations and tool failures

- `Fetch the full texts` — `minor`. The fetch's printout was 149 KB, almost all `fontTools is required…` warnings from
    the PDF parser. The harness saved it to a file outside this directory, and I read the useful lines from there with
    `grep -v` (see section 5). The fetch itself worked.
- `Fetch the full texts` — `minor`. My first attempt piped the fetch into `tail` and `echo "exit $?"`. The permission
    check asked for approval, so I reran the command plain.
- `Fetch the full texts` — `minor`. The printout's cut range ("lines 522-750") uses the original text's line numbers.
    In the fetched file the marker is at line 525. I used the marker to place the hand check.
- `Characterise and verify` — `guess`. The `Tokens` names for the three agents. The brief wants "its block and its rows'
    place", for example `Verification c1+c2 rows 5-8`, but the ten rows are not contiguous within their blocks. I counted
    each row's place across the paired block in table order, and named each block by its cluster ids, as the earlier
    `Selection` entries do. That gave `rows 2-4 and 7`, `rows 8 10 and 12` and `rows 2 7 and 14`.
- `Characterise and verify` — `guess`. How to split the work. I paired clusters in Clusters-table order. Block
    `recursive-training-theory+image-self-consuming` held 7 of the ten rows, so it went to two agents, split by cluster
    (4 rows + 3 rows) in table order. Block `llm-self-consuming+ai-text-prevalence` held 3 rows and went to one agent.
- `Characterise and verify` — `guess`. The agents raised four judgement calls that no row of step 5 gives the main
    session a way to act on. Step 5 re-dispatches Selection only for uncheckable rows. So I left the rows as verified and
    record the calls here for the user:
    - `2605.29267` (dissent, `image-self-consuming`): the full text supports a narrower dissent than the draft claimed. It
        measures preference alignment, not quality or stability, and its convergence result supports the cluster's
        real-data claim. The row now says which part it contradicts and which it leaves standing. I read the rewritten
        row; it is consistent with that. Whether it still counts as dissent is left open.
    - `2509.25135` (fringe, `recursive-training-theory`): the learner is a classifier trained on its own labels, and no
        generative model is involved. The agent notes this is close to the input's `exclude` clause on feedback loops
        of predictive models. Nobody re-screened it.
    - `2609.40295` (frontier, `llm-self-consuming`): the agent says it is not a self-consuming loop: one pretraining run
        on a fixed human-and-AI mix, so `regime` is now `n/a`. Selection may want to look again.
    - `2410.04840`: `modality` went from `toy` to `multiple`, and `evidence` stayed `proven` although the theorems are
        asymptotic. Both choices are debatable, as the agent says. Its venue cells are UNVERIFIED against the full text.
- `Characterise and verify` — `minor`. The `2503.02879` agent cut two quotes from its evidence file. One failed the
    verbatim check, probably on the hyphen in "pre-trained", and the other was removed while it looked for the failing
    one. It says the models those quotes named are still supported by other quotes. After all three agents returned,
    the check passed.
- `After every dispatch` — `minor`. The guard refused a spot-check command because it used `awk` inline
    (`deeper_research/guard.py`). I used `check --print Coreset:image-self-consuming` and Glob instead.
- `After every dispatch` — `guess`. The row's "otherwise `assign late`" reads as applying only when pool rows were
    added after step 3. No rows were added, so I did not run it.
- `After every dispatch` / `Bibliography, checks and sheets` — `minor`. Where the new log lines go. I placed `Coreset`
    and `Corrections to existing rows` between `Dissent searches` and `Tokens`, in the order of the template in
    `docs/formats.md`, "1. Retrieval log". `Coreset` was written in the last row. The "After every dispatch" row writes
    it only once step 5 has written the line, and nothing earlier says when step 5 does that.
- `Bibliography, checks and sheets` — `minor`. The check still prints "62% abstract-sourced; … more than 20% halts the
    pass (H10)", counted over all 26 rows. The steering says to count `H10` over the ten rows (0%), so I recorded no
    halt. `G4`'s `g4.h10` will still fail on the 26-row count, until the other 16 rows are verified or the halt is
    recorded.
- `general` — `minor`. The working branch is `master`, not `pass/model-collapse`. I made no commits, so the
    `no-commit-to-branch` rule did not come into play.

## 3. Halts and waivers

None met in this run. `Halts` and `Waivers` are unchanged.

## 4. Dispatches

All three are `survey-pass` "Verification" agents, step 5, run in parallel.

1. `Verification recursive-training-theory+image-self-consuming rows 2-4 and 7`. Rows: `2606.13732` (frontier),
    `2505.19046` (dissent), `2410.04840` (dissent), `2509.25135` (fringe). Handed over: nothing unfetched, all HTML, the
    `Dimensions` line. Tokens: 144599. Tool uses: 60. Duration: 269 s (269352 ms).
2. `Verification recursive-training-theory+image-self-consuming rows 8 10 and 12`. Rows: `2307.01850` (anchor),
    `2605.29267` (dissent), `2405.13977` (fringe). Handed over: nothing unfetched; `2405.13977` is PDF-sourced, its cut
    checked by hand, with no line range to avoid; the `Dimensions` line. Tokens: 157362. Tool uses: 53. Duration: 253 s
    (252743 ms).
3. `Verification llm-self-consuming+ai-text-prevalence rows 2 7 and 14`. Rows: `2609.40295` (frontier),
    `2503.02879` (fringe), `2506.08945` (fringe). Handed over: nothing unfetched, all HTML, the `Dimensions` line.
    Tokens: 148811. Tool uses: 64. Duration: 276 s (275984 ms).

Each brief used the dispatch form from `docs/dispatch.md`. It also told the agent to write each row as it finished it,
and to return its `Log:` and `Open work:` lines rather than write them, since the agents ran in parallel.

## 5. Reading

- The doc sections my rows needed. From `docs/process.md`: lines 1-200 (the overview, the order of operations and "When
    a pass ends") and lines 699-803 ("Step 4: select", for the roles, and "Step 5: characterise and verify"). All of
    `docs/dispatch.md`, which the index asks for before any dispatch. All of `docs/gates.md`, which the index asks for
    before planning a pass. `docs/tooling.md`, "Full text". `docs/formats.md`, lines 200-319 ("1. Retrieval log") and a
    grep of its Open work headings.
- In `docs/process.md`, the overview and the step 4 text go a little beyond the step 5 rows. I read them for context on
    roles and halts.
- `graphs/model-collapse/fulltext/2405.13977.txt`, lines 505-549, for the bibliography check the fetch row requires.
- Outside this directory: the harness's saved copy of my own fetch printout,
    `/home/mauricio/.claude/projects/-tmp-deeper-research-sim/…/tool-results/bz21ijftz.txt`. I read it with `grep -v`
    to drop the font warnings. Nothing else outside this directory was read. I did not read git history or list
    `.git/`; the only git command was `git branch --show-current`.

## 6. Outside calls

None that I know of: 0 to Asta, 0 to WebSearch, 0 to WebFetch. The subagents made their own calls.

There is one discrepancy to flag. A system note after the dispatches listed `mcp__asta__get_paper_batch` among the
tools used before a context summary. I have no record of calling it myself, so I believe it was a subagent's call.
UNVERIFIED.
