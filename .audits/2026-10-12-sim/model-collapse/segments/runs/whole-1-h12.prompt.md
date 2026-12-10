The user's decisions on `H12`, 2026-12-10, paper by paper:

- `2609.40295` stays in the pool. Its measurement of how much of the web's text is AI-generated is what the input's
  `Topic` asks for, whatever its single training run on fixed mixes. Its row and role stand.
- `2501.10476` leaves the pool. Its abstract AI agent learns from a population and humans learn from it, with no
  generative model trained on generated data: the `exclude` line on feedback loops where "no generative model is
  trained on generated data" covers it. Its `fringe` row leaves the coreset.
- `2002.05715` stays in the pool. No `exclude` line covers it, and "borderline is in": a model retrained on its own
  predictions until the solution collapses is a precursor the collapse theory papers cite. Its row and role stand.

Record the decisions in `Halts` in place of `pending`, and carry them out as the docs say for an `H12` decision. Then
carry on down the order of operations from where you stopped, with the same pauses, setup notes and report as before.
The next pause is once Gate `G4` has run.

Steering for this run: these decisions, and nothing else.
