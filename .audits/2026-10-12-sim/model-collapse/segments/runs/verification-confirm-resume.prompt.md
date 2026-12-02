The user's decision on the pending halt `H3`, 2026-12-02: continue. The arXiv API refuses this host (HTTP 403), while
arxiv.org's pages answer. `deeper_research/bib.py` was changed to read a paper's arXiv abstract page where the API
fails, and `deeper_research/preflight.py` to note an API failure rather than fail on it. The docs that describe them
changed with them: `docs/tooling.md`, "Bibliography" and "Preflight", and `docs/external_services.md`, "arXiv". Read what
you need of them again. Record the decision in the log's `Halts` line, in place of `pending`, in the form the docs give.
Then rerun the row you halted on, and carry on down the order of operations as before, through Gate `G4`, stopping once
it has run, whether it passed or not, or earlier at a halt.

Steering for this run: the decision above, and nothing else.

When you stop, rewrite `runner-report.md` with the same six sections, covering the whole run: what you did before the
halt, and what you did after this decision. Keep everything the earlier report said that still holds.
