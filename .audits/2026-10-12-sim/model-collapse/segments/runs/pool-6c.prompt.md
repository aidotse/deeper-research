The user's decision on the pending halt `H3`, 2026-11-24: continue. The failure was passing load on the Graph API,
which refused with HTTP 429. Record the decision in the log's `Halts` line, in place of
`pending`, in the form the docs give. Then rerun the row "Collect fringe candidates", and carry on down the order of
operations as before, through Gate `G1`, stopping once it has run, whether it passed or not, or earlier at a halt.

Steering for this run: the decision above, and nothing else.

When you stop, rewrite `runner-report.md` with the same six sections, covering the whole run. Keep everything the earlier
report said that still holds.
