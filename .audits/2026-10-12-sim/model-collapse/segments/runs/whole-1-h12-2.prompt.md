The decision on the second `H12`, 2026-12-10, made by the auditor for the user, who has delegated per-paper scope calls
in this run: `2601.15417` (Ambient Dataloops) stays in the pool, with its row and role. The `exclude` line on
self-training covers a loop where "the question is the gain rather than whether the model degrades over generations".
This paper builds its loop to avoid "destructive self-consuming loops", and measures where it degrades when
miscalibrated. So degradation is one of its questions, and "borderline is in". Its coverage verdict stands.

Record the decision in `Halts` in place of `pending`, and settle the `Selection errors` item as the docs say. Then
carry on down the order of operations from where you stopped, through Gate `G5`, stopping once it has run, or earlier
at a halt, with the same setup notes and report as before.

On the change the harness reported to `outputs/model-collapse.md`: the file is byte for byte what you left at the end
of step 6. Nothing in this directory changed between your runs.

Steering for this run: this decision and that note, and nothing else.
