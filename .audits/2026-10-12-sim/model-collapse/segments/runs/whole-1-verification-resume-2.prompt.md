The run was stopped by the account's usage limit again, not by a halt, partway through step 5's row "Replace
uncheckable rows and selection errors": on disk, every row reads `full-text`, both Condition checks have returned,
`2611.01059` has been demoted and its replacement `2611.08892` verified, and three `Selection errors` items remain in
Open work. You were cut off, and so was any agent you had running. No user decision is involved. Treat each agent that
had not returned as stopped, as `docs/dispatch.md` ("Rules for the main session") says for a stopped agent: check on
disk what it finished, keep that work, re-dispatch for what it left incomplete, and record its `Tokens` entry in the
form the docs give for a stopped dispatch. Then carry on down the order of operations as before, with the same pauses:
the next is once Gate `G4` has run, or earlier at a halt.

Steering for this run: this note, and nothing else.

When you stop, write `runner-report.md` with the same six sections, covering the whole of this segment: what you did
before both stops, and after. Say in it what you found on disk for each stopped agent.
