The run was stopped by the account's usage limit, not by a halt, while your Verification agents were running: you
were cut off mid-dispatch, and so were they. No user decision is involved. Treat each agent that had not returned as
stopped, as `docs/dispatch.md` ("Rules for the main session") says for a stopped agent: check on disk what it finished,
keep that work, re-dispatch for the rows it left incomplete, and record its `Tokens` entry in the form the docs give for
a stopped dispatch. Then carry on down the order of operations as before, through Gate `G4`, stopping once it has run,
whether it passed or not, or earlier at a halt.

Steering for this run: this note, and nothing else.

When you stop, write `runner-report.md` with the same six sections, covering the whole run: what you did before the
stop, and after. Say in it what you found on disk for each stopped agent.
