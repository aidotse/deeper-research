The run was stopped by the account's usage limit, not by a halt, partway through step 7's Revise for coverage round
1: the Coverage test and both Revise Selection dispatches had returned, three new rows were waiting under `Rows needing
verification` (`2512.12381`, `2610.22467`, `2601.15417`), and you were on the step 5 rows Revise reruns for them (the
fetch, or Verification after it). You were cut off, and so was any agent you had running. No user decision is
involved. Treat each agent that had not returned as stopped, as `docs/dispatch.md` ("Rules for the main session") says
for a stopped agent: check on disk what it finished, keep that work, re-dispatch for what it left incomplete, and
record its `Tokens` entry in the form the docs give for a stopped dispatch. Then carry on down the order of operations
as before, through Gate `G5`, stopping once it has run, or earlier at a halt.

Steering for this run: this note, and nothing else.

When you stop, write `runner-report.md` with the same six sections, covering the whole of this segment: what you did
before the stop, and after. Say in it what you found on disk for each stopped agent.
