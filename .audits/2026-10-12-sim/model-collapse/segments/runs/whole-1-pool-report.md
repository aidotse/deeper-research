# Runner report: pass of 2026-12-08, `model-collapse`, pause 2 (after Gate `G1`)

This segment ran from step 1 to Gate `G1`. It was cut off once by the account's usage limit, during the expansion Reconcile, and resumed on 2026-12-09.

## Rows run

1. `1 Orient`. One `survey-pass` "Orient" dispatch, with the recency window 2026-06-08 to 2026-12-08. It wrote these lines: `Orientation` (12 WebSearch and 16 Asta recency queries, 15 themes, the 2 seeds, 33 frontier candidates); `Recency window`; and `Errored queries: none`. It also wrote 81 pool rows, the rejections in `rejected.md`, and 7 Open work items under `Papers that could not enter the pool` (6 not in the local snapshot, 1 with no abstract). It reports that it stopped by its rule: two empty queries, after every part of the `Topic` had its own query. Done when: met. Every frontier candidate listed is in the pool, both seeds are in the pool, no query errored after its retry, and the check passed.
2. `any After every dispatch` (Orient). `pool.py` printed `Pool: 81 papers in scope, 74 with an arXiv ID`, and I pasted it. I appended `Tokens`. The plain check printed `OK`.
3. `2 Collect expansion candidates`. `expand.py collect` traversed backward and forward from all 35 start papers and searched all 15 themes. It appended 1323 rows to `expand-screen.md` and printed no not-found warning and no `STOP:`. Done when: met (exit 0).
4. `2 Screen expansion candidates`. 14 `survey-screen` "Screening" dispatches ran in parallel: 13 blocks of 100 rows and one of 23 (rows 1301–1323). All 14 returned. `expand.py verdicts` printed `1323 row(s): 180 yes, 1143 no, 0 unjudged`. Done when: met.
5. `any After every dispatch` (the 14 Screening agents). I appended 14 `Tokens` entries, and the plain check printed `OK`.
6. `2 Reconcile expansion verdicts`. The first dispatch stopped on the usage limit; see below. I re-dispatched it once. The second agent decided 7 split groups and changed 6 rows: 83, 931, 1039 and 1266 to in; 311 and 544 to out. Three groups are marked `undecided (in)`. The sheet then read 182 yes and 1141 no, and the 6 rows carry `reconciled:` reasons. I wrote its `Reconciliation` entry. Done when: met.
7. `any After every dispatch` (Reconcile). I wrote `Tokens` (the stopped entry and the new one), and the plain check printed `OK`.
8. `2 Add expansion candidates`. `assign.py add-expand` added 179 papers to the pool and recorded 1141 rejections. It reported no `no` for a pool paper. It also listed 3 in-scope candidates with no SPECTER2 embedding: `CorpusId:295054983`, `CorpusId:275692081` and `CorpusId:285608224`. I recorded them under Open work, and pasted its `Expansion` line. Done when: met (exit 0).
9. `2 Fetch pool data`. `pool.py` fetched 260 papers, with 0 unresolved and 0 without an embedding. I pasted `Pool: 260 papers in scope, 211 with an arXiv ID; metadata fetched 2026-12-08 to 2026-12-09`. The plain check printed `OK` with no unfetched paper. Done when: met.
10. `2 Collect fringe candidates`. `fringe.py collect` found 57 `hidden` and 60 `new` candidates, 117 unique, and wrote `fringe-screen.md`. Done when: met (exit 0).
11. `2 Screen fringe candidates`. 2 blind `survey-screen` "Screening" dispatches in parallel, rows 1–100 and 101–117. `fringe.py verdicts` printed `117 row(s): 16 yes, 101 no, 0 unjudged`. Done when: met.
12. `any After every dispatch` (fringe Screening). I appended `Tokens`, and the check printed `OK`.
13. `2 Reconcile fringe verdicts`. One blind `survey-screen` "Reconciling" dispatch. It compared against the expansion sheet and changed rows 65 (to in) and 88 (to `undecided (in)`), each to follow the expansion sheet's precedent. The sheet then read 18 yes and 99 no, which I confirmed on disk. I appended its entry to `Reconciliation` and wrote `Tokens`, and the check printed `OK`. Done when: met.
14. `2 Add fringe candidates`. `assign.py add-fringe` added 18 papers, 3 of them without an arXiv ID, and printed the `Fringe` line, which I pasted. Done when: met (exit 0).
15. `2 Fetch again`. `pool.py` printed `Pool: 278 papers in scope, 226 with an arXiv ID`, which replaced the earlier line. Done when: met.
16. `2 Gate G1`. `check --gate G1` printed `G1 passed`. I wrote `Gates: G0 2026-12-08, G1 2026-12-09`, and the plain check printed `OK` again. Done when: met.

## Stalls, guesses, improvisations and tool failures

- `2 Reconcile expansion verdicts` — `blocker`, the usage limit, not a halt. The first Reconciling agent was cut off after 16 tool uses. Its last words said it was about to read abstracts.
  - What I found on disk: the stopped agent left nothing. The sheet's totals were unchanged (180 yes, 1143 no). Its last write, at 22:17:19, was before my `Tokens` edit at 22:17:40, and the Reconcile was dispatched only after that edit. No row carried a reconciliation reason.
  - What I did instead: I recorded `Reconciling expansion stopped: 131447`, as `docs/dispatch.md` says for a stopped dispatch. I then gave the same brief to a new agent, telling it that nothing was on disk and that it should do the whole job.
- `2 Collect expansion candidates` — `minor`, an improvisation. The tail of the printout did not show whether any start paper was missing, so I reran `expand.py collect` to see its first lines. The rerun was harmless: `expand.json` still has 1 round, and the sheet still has 1323 rows. A `--quiet` mode, or a summary of not-found start papers at the end of the printout, would have avoided this.
- `0`/`2` — `minor`. Two more commands were refused by the permission layer: an `echo $?`, and a shell `for` loop over `jq` to look up the titles of the 3 papers without embeddings. Instead I read exit status from the printouts, and recorded the 3 papers under Open work by ID only.
- `1 Orient` — `guess`, the agent's, which I kept. Orient left out `CorpusId:271448069` (Shumailov et al., *Nature* 2024) as the venue version of the seed `2305.17493`. Expansion's screening then added it as a separate pool paper. The check does not flag it, since Semantic Scholar treats the two as separate records with different titles. Another agent might have merged it into `2305.17493` under `Corrections to existing rows`. I did not merge it.
- `1 Orient` — `minor`, the agent's report. The guard refused piping `printf` into `assign.py reject`, so the agent recorded rejections one at a time. It also says it recorded clearly unrelated search hits as rejections in its first query, but not afterwards, so `rejected.md` is not uniform on noise.
- `1 Orient` — `guess`, which I passed on to Reconcile without acting on it. The agent flagged one scope question about pool papers that came from orientation: 2408.16333, 2510.03597, 2609.35512 and 2611.41683, which turn self-training into a correction signal, framed around model autophagy disorder (MAD). Reconciling covers sheet rows only, so this question had no row in the order of operations. These pool papers stay in.
- `2 Reconcile expansion verdicts` — `guess`, the agent's, which I kept. It changed rows 311 ("AI and the problem of knowledge collapse") and 544 from in to out. Wrong rejections leave no trace, so these are the riskiest changes. Both rest on group decisions it states in the `Reconciliation` line.
- `2 Reconcile fringe verdicts` — `guess`. The agent returned an `Open work:` item: the input does not settle whether chains of LLMs with no retraining are in scope. No Open work heading fits that item. Its `undecided (in)` marking in the `Reconciliation` line is where the format records such a gap, so I did not write it to Open work.
- `2 Add expansion candidates` — `guess`. Orient wrote each Open work item with its own repeated `Papers that could not enter the pool` heading. `docs/formats.md` ("A new item is appended after the heading's last") reads to me as one heading with several items, but it is ambiguous. I followed the form already on disk; the check accepts it.
- `2 Fetch pool data` — `minor`. `pool.py` printed `Pool table: 243 row(s) updated` for a 260-paper pool, and 53 updated on the second run. I took these to be rows whose cells changed. The check found no unfetched paper.
- `—` — `minor`. The pass is dated 2026-12-08, but its rows from the Reconcile on ran on 2026-12-09. So `G1`, `Fringe` and the `Pool` dates read 2026-12-09, while the recency window still ends on 2026-12-08, the day its queries ran.

## Halts and waivers

None. `Halts` and `Waivers` both still read `none`. The usage-limit stop is not a halt, and I recorded nothing for it apart from the `stopped` `Tokens` entry.

## Dispatches

Each dispatch below used the brief form of `docs/dispatch.md`: topic, job, step, `Scope:`, and `Handed over:`.

- `survey-pass` "Orient": the recency window 2026-06-08 to 2026-12-08. 232641 tokens, 135 tool uses, 3840527 ms.
- `survey-screen` "Screening", expansion, `Scope: rows <a>–<b>`, handed nothing else:
  - 1–100: 73567 tokens, 18 tool uses, 103559 ms
  - 101–200: 78431, 21, 108280 ms
  - 201–300: 84024, 23, 107917 ms
  - 301–400: 78768, 24, 112082 ms
  - 401–500: 83753, 22, 120283 ms
  - 501–600: 85802, 21, 123540 ms
  - 601–700: 86366, 22, 133747 ms
  - 701–800: 88453, 21, 137851 ms
  - 801–900: 85004, 22, 130264 ms
  - 901–1000: 92126, 22, 140590 ms
  - 1001–1100: 86418, 23, 134825 ms
  - 1101–1200: 91563, 23, 120437 ms
  - 1201–1300: 90712, 22, 120046 ms
  - 1301–1323: 46036, 15, 49870 ms
- `survey-screen` "Reconciling", expansion, rows 1–1323, stopped by the usage limit: 131447 tokens, 16 tool uses, 84659 ms. It left nothing on disk.
- `survey-screen` "Reconciling", expansion, rows 1–1323, the re-dispatch. Its brief added that the earlier agent had stopped with nothing on disk. 168150 tokens, 60 tool uses, 228706 ms.
- `survey-screen` "Screening", fringe, blind, rows 1–100: 88411 tokens, 22 tool uses, 132144 ms.
- `survey-screen` "Screening", fringe, blind, rows 101–117: 40246 tokens, 13 tool uses, 41779 ms.
- `survey-screen` "Reconciling", fringe, blind, rows 1–117, told that the expansion sheet is precedent: 75380 tokens, 31 tool uses, 103112 ms.

## Reading

- `surveys/model-collapse.md`, lines 30–89, with the Read tool, to place the `Expansion` line. That range also showed the first Pool rows.
- `check --print "Open work"`, twice, to check Orient's items and to find where to append mine.
- `jq` on `graphs/model-collapse/expand.json`, for `keys` and `.rounds | length` only, to confirm that the rerun of `collect` added no round.
- No other docs this segment. I did not read git history or list `.git/`. `git status --short` showed only the untracked pass files. I read nothing outside this directory.

## Outside calls

None. I made no direct calls to Asta, WebSearch or WebFetch. The Orient agent made all of them in this segment.
