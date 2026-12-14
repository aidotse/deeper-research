# Model collapse: when recursive training degrades a model, when it does not, and whether it matters yet

This output is written from the coreset of `surveys/model-collapse.md` alone. A claim that rests on a row drafted from
an abstract or from search snippets, not checked against the paper's fetched full text, would carry `[abstract-only]`
right after the paper's ID; no claim here carries it, since every one of the coreset's 27 rows (the log's `Coreset`
line) is verified against its full text, and the check's printout reports 0% of rows `abstract`-sourced. The pass
continued past the halts in the log's `Halts` line. The clustering found no level that reached its stability threshold,
and the user chose the 4-cluster level (`H5`). The input expected a cluster for mitigations of model collapse, and none
formed: the mitigation papers sit in three of the four clusters below (the log's `Clustering rationale`), and are
discussed where they sit (`H7`). One fringe row was removed as out of scope, and the other rows questioned on scope were
kept (`H12`). This output follows the Revise of coverage round 2, the last round, which added the one paper that round
counted; round 1's Revise had added three (the log's `Coverage test` lines).

## Landscape

The coreset falls into four clusters. Three are about training on generated data, and one is about how much generated
data there already is.

- `recursive-training-theory` (high) holds the theory of recursive training and the debate over whether collapse is
    inevitable. Both of the input's seeds are here. The "curse of recursion" anchor argues from toy models, which it
    presents as intuition rather than a general proof, that the distance to the original distribution grows unless the
    sample size per generation increases superlinearly. In its OPT-125m fine-tuning, both regimes degrade: with no
    original data, and, only slightly, with a random 10% of it kept (2305.17493). The accumulation seed, one of the
    cluster's two frontier rows, compares replacing each generation's data with accumulating it. It proves, for a
    ridgeless linear model with isotropic features and at least d+2 samples per iteration, that accumulated test error
    stays bounded while replaced error grows linearly (2404.01413). The other frontier row shows that selection itself
    can cause collapse. When a verifier keeps the top of each generation's samples against a small, biased local
    reference, the covariance converges to zero under the paper's Gaussian selection model, in the accumulate paradigm
    (2606.13732).
- `llm-self-consuming-loops` (high) holds experiments on language models trained on generated text. Its anchor trains a
    10.6M-parameter model from scratch for 50 generations on logic expressions. Diversity declines in every data cycle,
    and the fully synthetic cycle collapses to a single point by generation 39; the main results are one run per
    configuration (2311.16822). The cluster also holds two fringe ideas. An LLM that repeatedly mutates its own programs
    converges to a few attractors without any retraining, in one constrained domain-specific language, and the authors
    leave open whether this generalises (2606.05408). And an exact one-generation measurement shows that language models
    trained on a generative model's samples underestimate rare sequences more than common ones (2203.12788).
- `self-consuming-generative-models` (high) holds the self-consuming and model-autophagy (MAD) line on image models, and
    the theory of curated and networked retraining. Its anchor defines Model Autophagy Disorder. It finds that keeping a
    fixed real dataset only slows degradation, and that with fresh real data each generation the distance to the real
    distribution converges to a limiting value independent of the initial model (2307.01850). One of its two frontier
    rows extends the loop to a network of models that retrain on each other's outputs. On CIFAR-10, a higher synthetic
    mixing ratio raises FID in every network it tests (2610.09409).
- `ai-text-prevalence` (medium) holds measurements of how much text is AI-generated or AI-modified. Its anchor
    estimates, at the population level, that between 6.5% and 16.9% of peer-review text at four post-ChatGPT ML
    conferences could have been substantially modified by LLMs, while finding no significant increase in Nature
    Portfolio reviews (2403.07183). Its frontier row estimates that about 24% of crawlable long-form web pages contained
    fully AI-generated or AI-edited text in August 2026 (2610.36631).

The log's `Clustering rationale` reads the boundary between `recursive-training-theory` and
`self-consuming-generative-models` as running mostly along modality and lineage, a reading it takes from the clusters'
titles rather than from a computed figure. Within the clusters, the findings divide along three axes.

- `Regime`, the input's `regime` dimension. The two seeds disagree largely over regime. The "curse of recursion" finds
    degradation with no original data and, slightly, with 10% kept (2305.17493). The seed against inevitability finds
    that accumulating data keeps language-model error from growing, in different models (GPT-2 and Llama on
    TinyStories), though its VAEs still degrade slowly with accumulation (2404.01413).
- `Curation`. Some rows find an intervention on the loop helps: an estimator-side penalty that changes how parameters
    are estimated, not which data is kept (2405.13977), or restorations kept as noisy data (2601.15417). Others find
    selection can provoke or accelerate collapse (2606.13732, CorpusId:292863766), or that curation can dampen or invert
    alignment when models train on each other (2605.29267).
- `Model family`. Results come from theory on linear models and parametric maximum likelihood (2404.01413, 2505.19046),
    from small language models (2311.16822, 2611.08892), and from image models (2307.01850, 2311.12202). These settings
    do not always agree, as the tensions below show.

Tensions. Each `high` cluster's central claim has at least one row that contradicts part of it.

- Against "accumulating real data prevents collapse". Iterative maximum likelihood with accumulated data stays close to
    the truth with high probability, under standard assumptions, as long as the number of samples per iteration is at
    least polylogarithmic in the number of iterations. But the same paper constructs distribution families for which it
    collapses "arbitrarily quickly, even when the original data is still present in the training set" (2505.19046). The
    authors call those constructions artificial and highly non-smooth.
- Against "filtering the synthetic data prevents collapse". Sample-level auditing of tabular generators, in a fully
    synthetic loop, can provoke mode dropping and diversity loss (CorpusId:292863766). The authors call this preliminary
    evidence, from two small datasets and two models, and one of the two models seems to collapse whatever the auditing
    level. Under its Gaussian selection model, selection against a biased local reference leads to collapse
    (2606.13732).
- Against "keeping enough real data keeps image retraining stable". Retraining Stable Diffusion v2.1 with even 3.3%
    self-generated faces leads to collapse by the fifth iteration, after a small improvement on the first.
    Colour-matching or culling the generated images, tested only in the fully generated condition, collapses at the same
    rate (2311.12202). This is one model on one face dataset.
- Against "a curated loop converges toward what curation rewards". When two models train on each other's outputs,
    curation can dampen or invert alignment (2605.29267). The paper leaves standing the earlier finding, which it
    attributes to other work, that curation improves alignment for an isolated model (2605.29267).
- Against "repeated training on generated text amplifies biases". Under supervised fine-tuning and synthetic document
    fine-tuning, seeded traits mostly decay or stay constant, with 12 amplifications in 270 SDF trials. Continual DPO
    from the previous checkpoint can reliably amplify them. The authors call their SFT and SDF results highly variable,
    from a narrow set of model families, Qwen3 and Llama 3 (2605.01130). A later row qualifies this dissent in turn.
    When a safe model is recursively self-distilled on its own safe generations while only the teacher sees one fixed
    benign cue, it becomes increasingly misaligned: off-policy SORRY-Bench compliance rises from 26% to 94% in Phi-4 14B
    and from 31% to 97% in Qwen3 14B, among models whose degeneracy score stays at or below 5%, at the epoch chosen by
    the two benchmarks' validation scores (2610.22467). The amplification there is driven by a cue the teacher sees and
    the student does not, and the authors validate it only on two model families, up to 32B (2610.22467).
- Against "repeated training on generated text narrows output diversity". In GPT-2 self-training at temperature 1, at
    13,000 words, generation 9 has 24% fewer word types than generation 0 yet a collision entropy 0.91 bits higher. So
    whether diversity "narrows" depends on the measure (2611.08892).

Bridges. No pair of clusters was found to trade papers, so the coreset has no bridge rows. The clearest connection
between clusters is a shared question. The prevalence measurements in `ai-text-prevalence` (2610.36631, 2403.07183), and
the AI-share measurement in `llm-self-consuming-loops` (2609.40295), supply the data share that the theory in
`recursive-training-theory` takes as an input.

## Assumptions

The assumptions below are ranked by likelihood first: how strongly the coreset's evidence supports the assumption
against its dissent rows, judged by how direct and how general that evidence is, never by counting rows. Ties are broken
by feasibility: how directly the assumption could be tested with methods the coreset's papers already use. No two
assumptions tied.

1. `Replacing all real data with the previous generation's samples degrades a generative model.` This is the best
    supported assumption. It is proven for Gaussian models refit on their own samples, whose covariance converges to
    zero almost surely (2307.01850). It is argued from toy models (2305.17493). It is found in language-model, image
    and tabular loops with no real data (2311.16822, 2404.01413, CorpusId:292863766). The dissent rows of the coreset
    leave it standing: they say so of the uncurated fully synthetic loop (CorpusId:292863766) and of self-consuming
    retraining (2311.12202). Feasibility is high, since every one of these papers tests it.

2. `Accumulating, or keeping, real data bounds the degradation.` The direct evidence is a proof for a linear model under
    stated conditions, plus experiments in language models, molecular diffusion and VAEs (2404.01413). There is also a
    non-asymptotic bound for iterative maximum likelihood under standard smoothness assumptions (2505.19046). The
    assumption is fragile in three ways:

    - the same MLE paper constructs families where accumulation does not prevent collapse (2505.19046);
    - in the accumulation seed's own VAEs, test error with accumulation still increases, only more slowly (2404.01413);
    - keeping a fixed share of real faces does not stop a fine-tuned image model from collapsing (2311.12202).

    Feasibility is high: the loop with and without real data kept is the standard experiment.

3. `Fresh real data each generation stabilises the loop.` The image cluster's anchor reports that the distance to the
    real distribution converges to a limiting value with fresh real data, independent of the initial model
    (2307.01850). In its Gaussian setting, taking the limit of unbiased sampling "appears to ensure" that the effective
    number of samples always increases, and the authors leave open whether this extends to other generative models
    (2307.01850). Fresh data slows the decline in the logic-expression experiments, where diversity falls by about 11%
    at 25% fresh data; the authors read this as slowing the decline, not stopping it (2311.16822). Feasibility is high.

4. `Filtering, curating or penalising the loop is a remedy.` The evidence is the most divided here.

    - For it: an estimator-side penalty keeps BigGAN far more stable over three generations (2405.13977). A loop that
        keeps its restored samples as noisy data, not as clean data, improves a diffusion model: one loop lowers
        unconditional FID on CIFAR-10 by up to 17% against its starting model, with all models trained until performance
        saturates and the best checkpoint reported (2601.15417). The authors add that miscalibrating the number of loops
        or the denoising rate can lead to performance deterioration (2601.15417).
    - Against it: curation can dampen or invert alignment when models train on each other (2605.29267); sample-level
        auditing can provoke collapse in tabular loops, in what its authors call preliminary evidence
        (CorpusId:292863766); and, under its Gaussian selection model, selection against a biased reference leads to
        collapse (2606.13732). In a stylized model of verified accumulation, even small false-positive rates can let
        invalid artifacts accumulate faster than genuine discoveries as easy knowledge is exhausted. So the tolerable
        false-positive rate must fall as genuine discoveries become rarer, unless invalid mass decreases comparably
        (2605.15219).

    Feasibility is high, since each of these papers already compares a loop with and without its intervention.

5. `Collapse shows up as narrowing diversity.` Diversity falls in the logic-expression loops (2311.16822). But diversity
    measures can move in opposite directions in the same run (2611.08892). And recursive self-distillation with a
    benign cue produces a degradation that it measures as compliance with harmful requests, not as diversity
    (2610.22467). This assumption is the least likely as a general statement. Feasibility is high, since it only needs
    more measures on runs that already exist.

## Gaps

These are in the three admissible forms: problems the coreset papers state as open, tensions between rows, and
connections not represented in the coreset.

Stated open problems.

- Whether its Gaussian finding, that the limit of unbiased sampling "appears to ensure" the effective number of samples
    always increases, extends to other generative models is left open by the image cluster's anchor (2307.01850).
- Whether trait amplification and its absence hold at the scale and diversity of frontier training pipelines is left
    open by its authors (2605.01130).
- Training diffusion models with an estimator-side penalty against MADness is left to future work (2405.13977).
- Two theories leave a gap of their own:
    - the networked-retraining theory abstracts away finite data, stochastic optimisation and nonconvex objectives, which
        its authors note (2610.09409);
    - the multi-model curation theory does not quantify finite-sample effects (2605.29267).

Tensions.

- Accumulation as the remedy (2404.01413) against constructed families where it fails (2505.19046). The tension turns on
    smoothness assumptions, which no row in the coreset tests on a trained neural network.

- Interventions on the loop as the remedy (2405.13977, 2601.15417) against selection and auditing as the accelerant
    (2606.13732, CorpusId:292863766), and against curation in coupled models (2605.29267).

- Narrowing as the signature of collapse (2311.16822) against measures that move in opposite directions (2611.08892). A
    related contrast spans model releases:

    - knowledge-claim diversity rises with release date in all families but Qwen (2510.04226);
    - creative outputs across model families grow more similar (2608.19437), in what its authors call a preliminary
        analysis, read as an association with model development rather than a causal effect of time.

    The two papers measure different things, so this is a contrast, not a direct contradiction.

Connections not represented in the coreset. Each is a candidate for a probe.

- The prevalence measurements (2610.36631, 2403.07183, 2609.40295) and the loop theory (2404.01413, 2505.19046) bear on
    each other. No row in the coreset feeds a measured web AI share into a recursive-training model to ask whether
    collapse matters at today's mix.
- No row in the coreset joins two pathways: the economic one, in which human creators' reliance on AI homogenises the
    data a model is trained on (2606.12260); and the networked loops of models trained on each other's outputs
    (2610.09409).

## Conditions

What the coreset says about when collapse is claimed to occur, or to be avoided, by data regime, model family and number
of generations, with the kind of evidence behind each claim.

- `Replace, in the families tested.` Collapse is claimed when each generation sees only the previous one's samples. The
    evidence:

    - proven for Gaussian models (2307.01850);
    - argued from toy models, which the authors present as intuition rather than a general proof (2305.17493);
    - empirical in OPT-125m fine-tuning (2305.17493), in a 10.6M-parameter language model over 50 generations
        (2311.16822), in tabular generators over 10 generations (CorpusId:292863766), and in BigGAN within three
        generations (2405.13977).

    The decline is not always immediate: in the logic-expression loops, semantic correctness first drops and then rises
    over generations while diversity declines (2311.16822).

- `Accumulate, theory and small models.` Collapse is claimed to be avoided when real data is kept and synthetic data is
    added.

    - It is proven for a ridgeless linear model with isotropic features and at least d+2 samples per iteration
        (2404.01413).
    - It is empirical in small language models, molecular diffusion and VAEs, where the VAEs still degrade slowly
        (2404.01413).
    - It is proven for iterative MLE under standard assumptions, with high probability, with a number of samples per
        iteration at least polylogarithmic in the number of iterations (2505.19046).
    - The same paper proves that accumulation does not suffice for some constructed, non-smooth families (2505.19046).

- `Fixed real data plus synthetic data.` The image anchor finds that a fixed real dataset only slows the degradation,
    from simulations shown in figures (2307.01850). Fine-tuning Stable Diffusion v2.1 with 3.3% self-generated faces
    collapses by the fifth iteration, after a small improvement on the first (2311.12202), one model on one dataset. The
    OPT-125m runs with 10% of the original data kept degrade only slightly (2305.17493).

- `Fresh real data each generation.` The distance to the real distribution converges to a limiting value independent of
    the initial model. With biased sampling (a sampling-bias parameter below 1), above a threshold of synthetic data,
    shown in Gaussian simulations, the effective sample size falls below the real sample size (2307.01850).

- `Curated.`

    - Selection against a biased local reference leads to collapse, proven under the paper's Gaussian selection model. In
        its Gaussian simulations, accumulation delays the collapse but cannot fully neutralise it. In its DDPM runs,
        selection baselines lag behind random selection in non-IID settings (2606.13732).
    - In coupled models, curation can degrade alignment, proven under strong convexity, which the authors say can be hard
        to verify for over-parameterised networks (2605.29267).

- `Restorations kept as noisy data, tuned.` A diffusion loop that restores its own corrupted training samples, and keeps
    each restoration as noisy data at a lower noise level, improves the model after one loop, with the clean samples
    kept throughout. Past a limit to how far the dataset can be denoised, performance degrades significantly, which the
    authors call the madness regime (2601.15417). This is empirical, on CIFAR-10 with 90% of images corrupted, with all
    models trained until performance saturates and the best checkpoint reported (2601.15417).

- `A threshold, with hysteresis.` In an idealised multiplicative-weights model of self-training, collapse sets in past
    an exact threshold set by the sampling temperature and the fraction of external data. For at least three states and
    an external-data fraction β between 0 and 1/(N−1), it is first-order, with hysteresis, and adding data back after
    collapse is claimed not to reverse it. This is proven for that model family, whose external data is uniform rather
    than real, and checked on a two-layer transformer with a 50-token vocabulary; the authors call its projections onto
    other domains order-of-magnitude calibrations (2512.12381).

- `Verified accumulation, with imperfect verification.` In a stylized model of a generate, verify, accumulate and
    retrain loop, even small false-positive rates can cause invalid artifacts to accumulate faster than genuine
    discoveries as easy knowledge is exhausted, under its stated assumptions, which include append-only retention and
    conditionally independent verifier decisions. In its retraining model, unanchored feedback can leave a reachable
    valid artifact undiscovered, while anchoring to a persistent base distribution prevents unbounded distortion,
    preserving exposure only within that distribution's support. This is proven, in a distribution-level abstraction
    that the authors say does not model neural-network optimization dynamics (2605.15219).

- `Estimator-side penalty.` Replacing maximum likelihood with a penalised, hypernetwork-trained estimator keeps BigGAN
    more stable over three generations, empirically (2405.13977). It changes how parameters are estimated, not which
    data is kept.

- `Networks of models.` Supposing each model satisfies a local premise relating its strength to its sensitivity, a fixed
    point is locally asymptotically stable if the spectral radius of a comparison matrix is below 1. This is derived for
    local dynamics around a fixed point, whenever one exists (2610.09409).

- `One generation, measured exactly.` Training on a generative model's samples underestimates the tail in a single
    generation, empirically. The authors note their artificial language is likely less structured than natural language
    (2203.12788).

- `Regressors retrained on their own predictions.` Self-distillation provably collapses the solution to the zero
    function once the label norm falls below a threshold, in Hilbert-space regression (2002.05715). This is a
    predictive, not a generative, model. The theory reaches neural networks only through the NTK view (2002.05715).

Whether any of this matters at today's scale is the input's open question. The coreset supplies the share and leaves the
effect open.

- About 24% of crawlable long-form web pages contained fully AI-generated or AI-edited text in August 2026 (2610.36631).
- Pangram labels 31.1% of FineWeb tokens as AI in August 2026, and for Chinchilla-optimal models added AI text raises
    loss immediately (2609.40295).

That last result has limits of its own. It comes from single pretraining runs on fixed mixes, not from recursion over
generations, in models fit up to 268M parameters and tested up to 973M, on English web text, in pretraining only
(2609.40295).

## Questions

- `At today's AI share, does accumulation still bound the error?` Feed a measured web AI share (2610.36631, 2609.40295)
    into the accumulation setup (2404.01413), with the non-smooth counterexamples as a stress test (2505.19046).
- `When does intervening on the loop help, and when does it hurt?` Five settings disagree: curation in coupled models
    (2605.29267), selection against a biased reference (2606.13732), auditing of tabular data (CorpusId:292863766), an
    estimator-side penalty (2405.13977), and restorations kept as noisy data (2601.15417). A shared protocol across them
    would locate the boundary.
- `Which diversity measure tracks degradation?` Measures can move in opposite directions in one run (2611.08892), while
    the logic-expression loops report a single diversity score (2311.16822).
- `Does the economic pathway compound the technical one?` Join creator incentives (2606.12260) with networked retraining
    (2610.09409). This is closest to 2606.12260, and goes beyond the coreset.
- `Is collapse a threshold, and can it be undone?` The hysteresis claim (2512.12381) could be tested in a loop that
    keeps real data (2404.01413) by adding the real data back only after collapse. This goes beyond the coreset.
- `Is forgetting the general frame?` A learner that is not self-consistent on its own samples forgets, and an exact
    Bayesian learner provably does not (2511.04666). Testing that against a retraining loop such as the image anchor's
    (2307.01850) goes beyond the coreset.

## Reading

1. 2305.17493 — the "curse of recursion": where the collapse claim starts, and what its loops assume.
2. 2404.01413 — the accumulation answer, with a proof, for a ridgeless linear model, that the regime decides the
    outcome.
3. 2307.01850 — Model Autophagy Disorder: the three loop families and the role of fresh data.
4. 2505.19046 — when accumulation provably works, and constructed cases where it does not.
5. 2311.16822 — a small-scale language-model loop whose outputs' correctness can be checked.
6. 2311.12202 — a small share of self-generated images still collapses a fine-tuned image model.
7. 2605.29267 — why curation can backfire when models train on each other.
8. 2610.36631 — how much of the web is AI-generated, and how unevenly.
9. 2403.07183 — population-level estimation of LLM-modified text, applied to peer reviews.
10. 2611.08892 — why "narrowing diversity" depends on the measure.
