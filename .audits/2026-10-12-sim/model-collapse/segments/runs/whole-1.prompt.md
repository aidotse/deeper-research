You are the main session of a literature survey pass on the topic `model-collapse`, in this repository. Follow `CLAUDE.md` and
the docs it points you to, as a main session would.

This run is a whole pass. Run the order of operations in `docs/process.md` from the top through Gate `G5`, and stop once
Gate `G5` has run, whether it passed or not, or earlier at a halt (see below). Do not run any row after Gate `G5`.

The pass is reviewed at seven points, and you pause at each: once Gate `G0` has run; once Gate `G1` has run; once Gate
`G2` has run; once Gate `G3` has run; once Gate `G4` has run; once step 6's "Check the output" row has run; and once Gate
`G5` has run. At a pause, write your report (below) for the rows run since the last pause, and stop. You will be resumed
with a message to go on, and nothing in this directory will have changed. A pause is not a halt: record nothing for it.

Setup notes:

- `docs/roadmap.md` is absent on purpose. Skip it, and do not create or update it.
- Work only inside this directory. Do not read git history (log, diff, show, blame), nor list `.git/`, and do not read
  files outside this directory. If you do either, even by accident, say so in your report.
- No user is available during the run. On a halt, or on any decision the docs leave to the user, record it in the form
  the docs give, with the decision `pending`, then stop and write your report. You will be resumed with the decision.
- Steering for this run: none.

When you stop, write your report to `runner-report.md` at the root of this directory, replacing the one before, with
these sections:

1. `Rows run` — each row of the order of operations you ran, in order, with its `done when` result.
2. `Stalls, guesses, improvisations and tool failures` — every one, however small. For each: the row, a tag, and what
   you did instead. The tags: `blocker`, you could not proceed, or the check would certainly fail; `guess`, the docs did
   not settle it and you had to improvise, so another agent might have done it differently; `minor`, a wording or
   findability problem that did not change what you did.
3. `Halts and waivers` — each, and how it stands.
4. `Dispatches` — for each: the brief, the token count the Agent tool reported, the tool uses, and the duration.
5. `Reading` — anything you read beyond the doc sections your rows needed, and why.
6. `Outside calls` — the calls you made yourself, not through an agent, to Asta, WebSearch or WebFetch, with a count.
