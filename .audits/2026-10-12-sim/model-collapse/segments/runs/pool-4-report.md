# Runner report: `model-collapse`, steps 1–2 through Gate `G1`

Pass of 2026-11-12. The run went from step 1 (Orient) through Gate `G1`, which passed. It stopped there and did not start step 3. The run was split in two by the account's usage limit, which stopped the first round of expansion screening. The sections below cover both parts.

## 1. Rows run

1. `Orient` (step 1), `survey-pass` "Orient".
   - Done when: met.
   - All 11 frontier candidates and both input seeds are in the pool. I confirmed this with `jq` on `pool.json`: 13 of 13 keys present.
   - `Errored queries: none`. Orientation stopped by its rule, after two consecutive queries added no frontier candidate.
   - "After every dispatch": `pool.py` reported 72 papers; I pasted the `Pool` line and appended `Tokens`. `check.py` returned OK.
2. `Collect expansion candidates` (step 2), `expand collect`.
   - Done when: exit 0.
   - 1,273 rows were put on `expand-screen.md`. No seed or frontier candidate came back `not found`, and there was no `STOP: H14`.
3. `Screen expansion candidates`, `survey-screen` "Screening".
   - Done when: met. All 1,273 rows are `yes` or `no`, with no `maybe`.
   - Round 1 was 13 agents in parallel. All 13 died on the usage limit.
   - Round 2 was 13 fresh agents. Six of them took narrowed ranges (x26–x00), because rows x01–x25 of those blocks were already judged.
4. `Reconcile expansion verdicts`, one `survey-screen` "Reconciling" agent.
   - Done when: met. It flagged 8 split groups and re-judged 17 rows.
   - I wrote its `Reconciliation` entry.
5. `Add expansion candidates`, `assign add-expand`.
   - Done when: exit 0.
   - It added 141 papers to the pool and recorded 1,132 rejections. It reported no `no` for a pool paper, so `H12` did not arise.
   - I pasted the `Expansion` line as printed.
6. `Fetch pool data`, `pool.py`.
   - Done when: exit 0. 213 papers, none unresolved, none without an embedding.
   - I replaced the `Pool` line. `check.py` returned OK and noted no unfetched paper.
7. `Collect fringe candidates`, `fringe collect`.
   - Done when: exit 0. 117 unique candidates (hidden 57, new 60).
8. `Screen fringe candidates`, two blind `survey-screen` "Screening" agents (rows 1–59 and 60–117).
   - Done when: met. All 117 rows are judged, with no `maybe`.
9. `Reconcile fringe verdicts`, one blind `survey-screen` "Reconciling" agent.
   - Done when: met. It found 3 split groups. Each was already decided by the input and consistent with the expansion sheet, so it changed no rows.
10. `Add fringe candidates`, `assign add-fringe`.
    - Done when: exit 0. It added 22 papers, 9 of them without an arXiv ID.
    - I pasted the `Fringe` line.
11. `Fetch again`, `pool.py`.
    - The first run failed with an HTTP 429 traceback. The one rerun the spec allows succeeded: 235 papers, 194 with an arXiv ID, none unresolved, none without an embedding.
    - I replaced the `Pool` line. `check.py` returned OK.
12. `Gate G1`, `check --gate G1`.
    - Passed. I added `G1 2026-11-12` to `Gates`, and the plain check returned OK afterwards.

## 2. Stalls, guesses, improvisations and tool failures

- `Screen expansion candidates` — `blocker` (resolved).
  - All 13 first-round Screening agents died on the account's 5-hour usage limit.
  - The sheet kept the verdicts they had recorded: 150 rows, which were x01–x25 of six blocks.
  - After the reset, I listed the judged rows from `expand verdicts` and dispatched 13 fresh agents.
- `Screen expansion candidates` — `guess`.
  - For the six partly done blocks, I narrowed each new agent's `Scope:` line to the unjudged rows (for example `rows 26–100`), rather than handing over the original 100-row range.
  - I told each agent the earlier rows were not its own. The brief does not cover resuming a partly judged block.
  - As a result, rows x01–x25 of those six blocks were judged by agents whose reports are lost. They were not re-read by any agent except the reconciler.
- `Screen expansion candidates` — `guess`, about `Tokens`.
  - The 13 dead first-round agents returned no token counts, so they have no `Tokens` entries.
  - `Tokens` therefore understates the real spend.
- `Screen expansion candidates` — `minor`.
  - `expand verdicts | head` printed a `BrokenPipeError` traceback when `head` closed the pipe.
  - This is harmless and not an `H3`, but it looks like a crash.
- `Orient` "After every dispatch" — `minor`.
  - The pass's guard refused, as designed, my `sed` on the survey and my `grep` on `pool.json`.
  - Two Bash calls with shell loop variables were also refused by the harness ("A variable in this command can't be checked before it runs").
  - I switched to `check --print` and to a single `jq` expression.
- `Reconcile expansion verdicts` — `minor`.
  - The agent's prose said 9 scope questions were judged both ways, but its `Reconciliation` line lists 8. I logged the line as returned.
- `Reconcile expansion verdicts` — `guess`. I did not override this; it is a judgement call to flag.
  - Row 595 ("a little human data goes a long way") was reconciled out, as "synthetic data used once".
  - Its screener had judged it in because its finding bears directly on keeping real data in the mix, which the `Topic` names as a mitigation.
  - This may deserve the user's attention.
- `Screen fringe candidates` — `minor`.
  - The rows 60–117 agent reported 19 in scope, but the sheet holds 14 `yes` in its range: 22 in total, with the other agent's 8.
  - Every `yes` row it named is on the sheet, and no row is unjudged. So I read this as a miscount in its prose, not lost writes, and I took the sheet as the record.
- `Reconcile fringe verdicts` — `guess`.
  - Its `Reconciliation` entries use "-> in only when …" and "-> in when … out when …" rather than the plain `in | out | undecided (in)` of `docs/formats.md`.
  - I pasted them as returned, since no rows changed and the check accepts the line.
- `Fetch again` — tool failure, `minor`.
  - `pool.py` raised `HTTPError 429` after its own retries. Per `H3`, I ran it once more and it succeeded, so there was no halt.
- `Add expansion candidates` — `minor`.
  - I read only the tail of `add-expand`'s output. Any list of in-scope candidates without an ID or embedding, which would go to Open work, would have been above it.
  - The next `pool.py` run reported `unresolved: 0` and `no embedding: 0`, and `G1` passed, so I believe none exists. I did not see the full printout.
- `Orient` — noted, no action.
  - The agent added `2505.08803`, which may be a second record of `CorpusId:282047062`. That record is not in the pool.
  - Three papers went to Open work: one with no abstract, and two Springer chapters not in Semantic Scholar.
- `Collect expansion candidates` — noted, no action.
  - The generic themes `"data accumulation"` (2,379 matches) and `"AI-generated content"` (4,432 matches) brought in many off-topic rows. Screening rejected them, at a token cost.

## 3. Halts and waivers

- `Halts`: none. The usage-limit stop was an interruption of the run, not a pass halt, so it is not in the log.
- `Waivers`: none.

## 4. Dispatches

Durations are from the harness, converted to minutes and seconds.

| dispatch | tokens | tool uses | duration |
| -- | -- | -- | -- |
| Orient | 156,881 | 65 | 16m 22s |
| Screening expand 1–100 (round 1, died on usage limit) | not reported | n/a | n/a |
| Screening expand 101–200 (round 1, died) | not reported | n/a | n/a |
| Screening expand 201–300 (round 1, died) | not reported | n/a | n/a |
| Screening expand 301–400 (round 1, died) | not reported | n/a | n/a |
| Screening expand 401–500 (round 1, died) | not reported | n/a | n/a |
| Screening expand 501–600 (round 1, died) | not reported | n/a | n/a |
| Screening expand 601–700 (round 1, died) | not reported | n/a | n/a |
| Screening expand 701–800 (round 1, died) | not reported | n/a | n/a |
| Screening expand 801–900 (round 1, died) | not reported | n/a | n/a |
| Screening expand 901–1000 (round 1, died) | not reported | n/a | n/a |
| Screening expand 1001–1100 (round 1, died) | not reported | n/a | n/a |
| Screening expand 1101–1200 (round 1, died) | not reported | n/a | n/a |
| Screening expand 1201–1273 (round 1, died) | not reported | n/a | n/a |
| Screening expand 26–100 | 64,484 | 20 | 1m 45s |
| Screening expand 126–200 | 63,474 | 22 | 1m 47s |
| Screening expand 226–300 | 65,128 | 19 | 1m 41s |
| Screening expand 326–400 | 71,701 | 19 | 2m 05s |
| Screening expand 426–500 | 73,558 | 19 | 1m 58s |
| Screening expand 526–600 | 68,548 | 17 | 1m 57s |
| Screening expand 601–700 | 79,364 | 23 | 2m 20s |
| Screening expand 701–800 | 80,029 | 20 | 2m 18s |
| Screening expand 801–900 | 88,966 | 21 | 2m 33s |
| Screening expand 901–1000 | 84,588 | 23 | 2m 18s |
| Screening expand 1001–1100 | 78,137 | 21 | 2m 01s |
| Screening expand 1101–1200 | 83,423 | 22 | 2m 12s |
| Screening expand 1201–1273 | 68,452 | 19 | 1m 32s |
| Reconciling expand, rows 1–1273 | 180,325 | 84 | 5m 12s |
| Screening fringe 1–59 (blind) | 63,292 | 21 | 1m 37s |
| Screening fringe 60–117 (blind) | 61,718 | 22 | 1m 41s |
| Reconciling fringe, rows 1–117 (blind) | 63,405 | 26 | 1m 36s |

Every brief followed the template in `docs/dispatch.md` ("Briefs"): `Topic`, `Job`, `Scope`, `Handed over`, plus an instruction to write as it goes. Orient was handed the recency window 2026-05-12 to 2026-11-12. The Screening agents were handed nothing beyond their scope; the six narrowed agents were also told that the earlier rows of their block were not theirs. The fringe Reconciling agent was told that the expansion sheet is precedent.

## 5. Reading

- `docs/tooling.md`, "Expansion candidates", "Screening sheets", "Guards", "Pool metadata" and "Fringe candidates". These are main-session context for the scripts I ran, read while the screeners worked. "Guards" goes slightly beyond what my rows needed.
- `docs/gates.md`, "The gates" through "Halts and waivers". The docs index says to read it before planning a pass.
- `docs/process.md`, from the start through "Fringe routes", which includes "Overview" and "When a pass ends".
- I did not read git history, `.git/`, or any file outside this directory.

## 6. Outside calls

None by me: 0 Asta, 0 WebSearch, 0 WebFetch. Every outside call went through the Orient agent or through the repo's scripts.
