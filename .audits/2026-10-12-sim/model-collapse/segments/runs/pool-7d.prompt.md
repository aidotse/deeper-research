The user's decision on the pending halt `H3` at "Collect fringe candidates", 2026-11-25: run `uv run python -m
deeper_research.fringe collect model-collapse` again. The Graph API has answered cleanly since. Record the decision in
the log's `Halts` line, in place of `pending`, in the form the docs give. Then carry on down the order of operations as
before, from "Collect fringe candidates" through Gate `G1`, stopping once it has run, whether it passed or not, or
earlier at a halt.

Steering for this run: the decision above, and nothing else.

When you stop, rewrite `runner-report.md` with the same six sections, covering the whole run.
