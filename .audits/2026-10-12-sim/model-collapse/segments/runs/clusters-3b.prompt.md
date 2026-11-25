The user's decisions on the pending halts, 2026-11-25:

- `H5`: continue at 4 clusters, chosen with the viewer's slider. It is the most stable level of the latest run (0.72,
  against 0.66 at 3), and it splits `recursive-training-theory` into its theory papers and its papers on self-consuming
  image and diffusion models. Record it as a manual override, in the form the docs give.
- `H7`: continue without a cluster for "mitigations of model collapse". The theme is carried across clusters, its
  theory in one and its methods in another; say so in the `Clustering rationale`.

Record both decisions in the log's `Halts` line, in place of `pending`, in the form the docs give. Then carry on down the
order of operations from where the halts stopped the pass, through Gate `G2`, stopping once it has run, whether it
passed or not, or earlier at a halt.

Steering for this run: the decisions above, and nothing else.

When you stop, rewrite `runner-report.md` with the same six sections, covering the whole run.
