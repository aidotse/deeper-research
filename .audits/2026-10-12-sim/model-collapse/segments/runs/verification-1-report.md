# Runner report: `model-collapse`, step 5 for seven rows

Pass of 2026-11-12, run on 2026-11-30. Scope: the rows `2505.19046`, `2410.04840`, `2307.01850`, `2405.13977`,
`2609.40295`, `2503.02879` and `2506.08945`. The other 19 rows were left as they were. I stopped after the
"Bibliography, checks and sheets" row passed. Gate `G4` was not run.

## 1. Rows run

1. `Fetch the full texts`. Per the steering, I ran `uv run python -m deeper_research.fulltext model-collapse` with the
   seven IDs named, not `--abstract`.
   - Done when: exit 0, and every paper the script could not fetch is listed.
   - Result: met. All seven were fetched, and none was listed as unfetched. Six came from arXiv HTML; `2405.13977` came
     from its PDF.
2. `Characterise and verify`. I dispatched two `survey-pass` "Verification" agents in parallel, each owning two
   clusters in the Clusters table's order:
   - `recursive-training-theory` + `image-self-consuming`, for `2505.19046`, `2410.04840`, `2307.01850` and
     `2405.13977`;
   - `llm-self-consuming` + `ai-text-prevalence`, for `2609.40295`, `2503.02879` and `2506.08945`.
   - Done when: every row verified, corrected, or uncheckable.
   - Result: met, after one fix. All seven rows are now `source` `full-text`, each with an evidence file. None was
     uncheckable.
   - The fix: after both agents returned, `--status` showed one evidence quote for `2503.02879` that was not verbatim
     (`g4.evidence`). The plain check had passed, so it did not catch this. I resumed the agent that wrote the quote,
     and it fixed it. `--status` no longer names that row.
   - "After every dispatch" ran each time. The `bib` step ran once the coreset had changed. I wrote `Tokens`, the
     agents' `Corrections to existing rows: none`, and removed the seven rows from Open work's
     `Rows needing verification`. `deeper_research/check.py` printed `OK` after each dispatch.
   - Spot checks: I confirmed four quotes against the fetched texts. These were the `2506.08945` 29% claim, the
     `2609.40295` 41% claim, the `2505.19046` dissent quote, and that no `2405.13977` quote came from its uncut
     reference list.
3. `Replace uncheckable rows`.
   - Done when: the new rows have been through the fetch and verification rows again.
   - Result: nothing to do, since no row was uncheckable. No Selection was dispatched.
   - `H10`, counted over the seven rows as the steering says: 0 of 7 still `abstract`, so 0%. No halt.
4. `Bibliography, checks and sheets`. I ran `bib`, then `check`, then `sheets`. It ran once after the two agents
   returned, and again in full after the quote fix.
   - Done when: all three exit 0.
   - Result: met. `bib` printed `26 entries (0 fetched, 0 dropped)`. `check` printed `OK`, with `source:
     {'abstract': 19, 'full-text': 7}`. `sheets` rewrote `naming-sheet.md` and `fringe-sheet.md`.
   - I wrote `Coreset: 26 rows` from the check's row count.

## 2. Stalls, guesses, improvisations and tool failures

- `Fetch` — `minor`: the fetch printed about 149 KB of pypdf "fontTools is required…" warnings for the PDF paper. The
  harness saved them to a file, and I filtered them out to read the result lines.
- `Fetch` — `minor`: the permission check refused my compound command that also printed the exit code. I reran the
  fetch alone. Its exit status is inferred to be 0 because the tool reported no error, not read from a printed code.
- `Fetch` — `guess` (tool failure): for `2405.13977`, which came from the PDF, the fetch printed "no bibliography
  heading found, nothing cut". By hand, I found the reference list still in the file, from line 525 ("References") to
  about line 753. Its appendices (A to H) were not detected as headings, so they all sit under the section
  "6 Conclusion".
  - The docs say to check the first PDF-sourced paper by hand, but not what to do when the cut fails.
  - I did not halt on `H3`, because the script exited 0 and the text was otherwise usable. I did not edit the fetched
    file either, since it must stay verbatim.
  - Instead, I added a note to the Verification brief: never quote from lines 525–753. The brief's "Handed over" list
    does not provide for such a note.
  - `G4`'s verbatim test cannot catch a quote taken from a reference title. So this rests on the agent having followed
    the note, which I spot-checked.
- `Characterise and verify` — `minor`: the brief offers "which rows: all, or only those still `abstract`". I named the
  steered subset instead, and told each agent the other rows of its blocks were outside the run.
- `Characterise and verify` — `guess`: "After every dispatch" asks for the check after each dispatch. I ran the check
  for the first agent to return only once the second had also returned, because the second was still writing rows in
  the same file.
- `Characterise and verify` — `guess`: the plain check printed `OK` while `2503.02879` had a non-verbatim quote. The
  quote showed only in `--status`, because the plain check does not test `G4` requirements before `G4` is declared.
  - So the Verify row's `done when` cannot be confirmed by the plain check alone. I used `--status` to confirm it.
  - To fix it, I resumed the same agent with SendMessage. I did not dispatch a new agent, and I did not halt on `H9`.
  - The agent split the quote. It thinks the cause was "models" ending a part, where the text reads "models66" with a
    footnote marker glued to the word; or the "ć" in "Popović". It did not confirm which (`UNVERIFIED`).
- `After every dispatch` — `minor` (tool failure): the guard refused a `sed -i` I used to remove the seven IDs from
  `Rows needing verification`. I made the same change with Edit.
- `After every dispatch` — `guess`: `docs/formats.md` says "verification removes the ones it verifies" from
  `Rows needing verification`. Parallel agents may not write Open work, so I made the removals myself, from their
  `Open work:` lines.
- `After every dispatch` — `guess`: the resumed fix run reported `subagent_tokens` 126531. Its first run had reported
  121967, so the count looks cumulative over the agent's whole transcript. I appended it to `Tokens` as reported, as
  `Verification llm-self-consuming+ai-text-prevalence quote fix 2503.02879: 126531`, so `Tokens` may double-count that
  agent's earlier context.
- `Characterise and verify` — `minor`: both agents put an inline `[abstract-only]` note in a `full-text` row's `result`
  cell, for a figure found only in the paper's abstract. These are `2609.40295` (the 41%) and `2410.04840` (the "as
  little as 1%").
  - That marker is defined for outputs, not survey cells. The check did not object, and the abstract is part of the
    fetched full text. I left the notes as they are.
- `Characterise and verify` — `minor`: the clusters 3–4 agent wrote "None of this block's rows is still
  `abstract`-sourced". That is true of its three rows only; the other rows of those blocks are still `abstract`. Its
  writes on disk were correct.
- Judgement calls flagged by the agents, for review:
  - `2609.40295`: `regime` is `accumulate`; `n/a` is defensible.
  - `2506.08945`: `modality` is `text`, for Python code.
  - `2410.04840`: `evidence` stays `proven`, though it is borderline with `derived`.
  - `2410.04840` and `2405.13977`: `modality` changed from `toy` to `multiple`.
  - `2405.13977`: the agent corrected its method name to "Autophagy Penalized Likelihood Estimation (PLE)".
  - The venues of `2505.19046`, `2410.04840` and `2307.01850` are not stated in the fetched texts, and were left
    unchanged (`UNVERIFIED`).
  - `2307.01850`'s ICLR 2024 version may differ from the arXiv v1 that was fetched (`UNVERIFIED`).
- Later `G4` row — `blocker`: `--status` shows `g4.h10: 73% of rows are abstract, over 20%, but Halts does not record
  H10`.
  - The steering counts `H10` over these seven rows, which gives 0%, so I recorded no halt. But `G4` counts over all 26
    rows, and will certainly fail until `H10` is recorded or the other rows are verified.
  - This is outside this run.
- Setup — `minor`: the session-start hook warned "no Asta MCP server is configured", yet Asta tools were listed as
  available. I made no Asta call myself. Whether the agents used Asta is not in their reports.
- Setup — `minor`: `CLAUDE.md` names `tests/gates/`, which does not exist in this directory. This run did not need it.

## 3. Halts and waivers

- No new halt. `H10` over the seven rows is 0 of 7, so it was not raised. `H9` was not raised either, because the
  responsible agent fixed the one failure.
- The `Halts` line already holds an earlier `H3` (the network failures of `expand.py collect` at step 2). I did not
  touch it.
- `Waivers`: `none`, unchanged.

## 4. Dispatches

| dispatch | brief | tokens | tool uses | duration |
| -- | -- | -- | -- | -- |
| Verification `recursive-training-theory`+`image-self-consuming` | `survey-pass` "Verification", four rows, with the note on `2405.13977`'s uncut reference list (lines 525–753) | 152164 | 54 | 274 s (4 min 34 s) |
| Verification `llm-self-consuming`+`ai-text-prevalence` | `survey-pass` "Verification", three rows | 121967 | 44 | 224 s (3 min 44 s) |
| The same agent, resumed | fix the non-verbatim quote of `2503.02879` (line 11 of its evidence file), change nothing else | 126531 (looks cumulative; see section 2) | 4 | 33 s |

Both briefs followed the form in `docs/dispatch.md`: `Topic`, `Job`, `Scope`, and `Handed over`. They handed over that
no paper failed to fetch, and the `Dimensions` line (`declared in the input`). Both told the agent to write each row as
it finished, and to return `Log:` and `Open work:` lines rather than write them.

## 5. Reading

- `docs/process.md`, lines 1–35: the "Overview", read along with the order of operations. My rows did not need it.
- `docs/gates.md`, read whole. Only `G4` and "Halts and waivers" were strictly needed.
- `docs/dispatch.md`, read whole, since the index says to read it before dispatching.
- `docs/formats.md`: "1. Retrieval log" and "5. Open work", read whole. `docs/tooling.md`: "Full text".
- I did not read `docs/verification.md`, since the agents follow it. I did not read `.claude/agents/`.
- No git history was read, `.git/` was not listed, and nothing outside this directory was read.

## 6. Outside calls

None. I made no Asta, WebSearch or WebFetch call myself: 0 calls. The full-text fetch ran through
`deeper_research/fulltext.py`.
