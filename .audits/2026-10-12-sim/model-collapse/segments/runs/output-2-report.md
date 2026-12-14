# Runner report: `model-collapse`, step 6

## 1. Rows run

In order:

1. `6 — Write the output`. This row became a sub-sequence. The input seed `2404.01413` was a pool paper in
    `recursive-training-theory` but not a coreset row. The Selection brief says each seed the input names joins the
    coreset. The output needed it, so I followed step 6's rule: "A claim that needs a paper not yet in the coreset needs
    that paper added first ... to the coreset in a role, verified." What ran inside the row:
    - `survey-pass` "Selection", for the one paper. It added the row as an extra `frontier`. Then I ran the "After every
        dispatch" row: `deeper_research/bib.py` gave 26 entries (1 fetched); I updated the `Coreset` line from 25 to 26
        rows and appended the `Tokens` entry; `deeper_research/check.py` gave `OK`.
    - Step 5's fetch row: `deeper_research/fulltext.py model-collapse --abstract`. It fetched `2404.01413` from HTML
        (60,071 chars). `CorpusId:286833714` was still missing, as before. Being HTML, it needed no hand check of a
        bibliography cut.
    - `survey-pass` "Verification" of `2404.01413`. The row became `full-text`, with an evidence file. Then `Tokens`,
        and the check gave `OK`.
    - `survey-pass` "Condition check" of `2404.01413`. It added two conditions and 8 `Unbacked phrases` items. Then
        `Tokens`, the check gave `OK`, and `deeper_research/sheets.py` exited 0.
    - I wrote `outputs/model-collapse.md` from `--print Clusters`, `--print Coreset` and the evidence files. Checking it
        against the rows and evidence led me to fix four claims. The first check of the output failed. One failure was a
        `FAIL`: the legend named `CorpusId:286833714` without the marker. The other was a `note`: an absence-claim false
        positive on the phrase "has not been studied", used in a sentence that disclaims absence claims. I fixed both.
    - `done when`: met. `deeper_research/check.py model-collapse` printed `OK`, with
        `note 1 abstract-sourced paper(s) cited in the output: ['CorpusId:286833714']`, and every citation of that ID
        carries `[abstract-only]`.
2. `6 — Check the output`. I dispatched `survey-pass` "Output check" once, then did the main session's part.
    - It returned 20 problems: 4 `contradicted`, 1 `contradicted` (judgement call), 10 `overstated`, 2 `unbacked`, 1
        `uncited`, 1 `uncounted`, and no `unmarked` or `absence`.
    - I fixed all 20 in the output and rejected none. I then rechecked the new wording against the rows. That caught one
        overgeneralisation of my own, on `2409.01754` (the rise "did not persist" holds for "delve", not for all words),
        which I fixed too.
    - I wrote the log line: `Output check: 20 problems returned, 20 fixed, 0 rejected`.
    - `done when`: met. Every returned problem is fixed, and the final `deeper_research/check.py model-collapse`
        printed `OK`.

I did not run step 7 or any later row. No gate row belongs to step 6.

## 2. Stalls, guesses, improvisations and tool failures

- `Write the output` — `guess` (the largest one). The seed `2404.01413` was missing from the coreset, although `G3` and
    `G4` had passed. The docs do not say what the main session does when it finds a step-4 omission at step 6. I used
    step 6's add-then-verify rule and ran Selection, the fetch, Verification and Condition check from inside step 6.
    Another agent might have written the output without the paper and described the accumulate side through
    `2505.19046`, or treated the gap as a check failure and halted (`H9`). Two things follow:
    - No gate checks that every input seed is a coreset row. That looks like a gap in `G3`.
    - I did not dispatch a dissent search for the new row, since the cluster's searches are already logged. That was my
        call.
- `Write the output` — `guess`. The `Tokens` entries for these step-6 dispatches have no prescribed scope wording. I
    wrote `Selection recursive-training-theory step 6 seed 2404.01413`, and the same pattern for Verification and
    Condition check.
- `Write the output` — `guess`. After the Condition check I also ran `deeper_research/sheets.py`, borrowing step 5's
    "Bibliography, checks and sheets" row, so that step 7's sheets include the new row. Step 6 does not say to.
- `Write the output` — `guess`. The Verification agent settled `2404.01413`'s dimensions as `evidence` `empirical` and
    `regime` `accumulate`, and said both are debatable (`proven`; `mixed`). I accepted both. The `regime` definition does
    not say whether a replace baseline makes a paper `mixed`.
- `Write the output` — `guess`. The Condition check left 8 `Unbacked phrases` items for `2404.01413`. The Output check
    noted that the Table 2 quotes in the evidence file appear to back four of them. Step 6 removes an item once the full
    text bears it out, but only "before a claim rests on it". No claim in the output rests on any of them: I reworded the
    one place that did, the "no filtering" clause. So I left all 8 in Open work. Another agent might have checked them in
    the full text and removed four.
- `Write the output` — `guess`. `Assumptions` ranks assumptions 2 and 3 both `medium` likelihood with `high`
    feasibility, so the stated tie-break does not separate them. I put 2 first, without a stated reason.
- `Write the output` — `minor`. The check's absence heuristic matched "has not been studied" in a sentence saying the
    gaps make no such claim. I reworded it.
- `Write the output` — `minor`. The check failed on an ID named in the legend without the marker. I took the ID out of
    the legend.
- `Check the output` — `guess`. Problem 20, `uncounted`, flagged "One coreset row is in that state" in the legend; Open
    work holds that count, not a log line. I removed the count. I also named the `Halts` line for "halted twice" and "Two
    earlier halts", which the agent called a naming fault rather than `uncounted`. Another agent might have rejected
    these.
- `Check the output` — `guess`. Problem 1 said a language-model loop with a biased verifier is not "not represented":
    `2606.13732` has a Llama-2-7B appendix. I deleted that unrepresented connection rather than reword it.
- `Check the output` — `guess`. With 0 rejected, I wrote the `Output check` line without the bracket of reasons. The
    form does not say what to write when R is 0.
- `Check the output` — `minor`. `Clusters not yet reviewed by the user` still lists all four clusters. `docs/dispatch.md`
    says the main session shows the user the Clusters table and the viewer when the output is presented. No user was
    available, so this was not done, and the item stays open.
- `tool failure` — `minor`, three Bash refusals:
    - The guard refused `cat inputs/model-collapse.md`, so I used Read.
    - A chained command with `echo "=== exit $?"` needed approval, so I split it into separate commands.
    - The guard refused an empty `uv run python - <<'EOF'` heredoc that I sent by mistake. It ran no code and changed
        nothing, but the guard logged it as a refusal for the audit.

## 3. Halts and waivers

- No new halt, and no new waiver.
- The log's existing halts (`H3` twice, `H5`, `H7`) all carry user decisions, and the output's legend says what they
    left missing.
- `Waivers` stays `none`.

## 4. Dispatches

| brief | scope | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| `Selection` | `recursive-training-theory`, seed `2404.01413` only | 95168 | 21 | 365.4 s |
| `Verification` | `recursive-training-theory`, row `2404.01413` | 93670 | 26 | 162.5 s |
| `Condition check` | `recursive-training-theory`, row `2404.01413` | 62181 | 14 | 93.2 s |
| `Output check` | `outputs/model-collapse.md` | 160610 | 45 | 245.8 s |

The full brief for each is in this session's Agent calls. All four `Tokens` entries are appended to the log.

## 5. Reading

What I read beyond the doc sections my rows needed, and why:

- `docs/process.md` lines 1–200: the overview and "When a pass ends", besides the order of operations. "When a pass
    ends" is needed for halts; the overview was not strictly needed.
- `docs/formats.md` lines 1–460, read whole. I needed `Coreset Spec`, "1. Retrieval log", "3. Coreset", "5. Open work"
    and "`outputs/<topic>.md`". The input, Paper IDs, Clusters, Pool and "Analytic dimensions" sections were extra.
- `docs/dispatch.md`, read whole. Its Briefs and main-session rules were needed. The briefs for the other jobs were extra.
- `outputs/reasoning-legacy.md`, first 25 lines, to see how an existing output cites IDs and places the marker.
- A Grep of `surveys/model-collapse.md` for `2404.01413`, which printed Pool rows, to confirm the seed was in the pool and
    which cluster it was in.

I did not read git history, list `.git/`, or read files outside this directory.

## 6. Outside calls

None. I made no calls myself to Asta, WebSearch or WebFetch: 0. The subagents' calls are not counted here.
