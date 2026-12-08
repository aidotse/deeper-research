# Model collapse: when recursive training degrades a model, and when it does not

This is an analysis of the coreset of `surveys/model-collapse.md` against `inputs/model-collapse.md`. The coreset has 27
rows (the log's `Coreset` line), drawn from a pool of 288 papers in scope (the log's `Pool` line).

**Legend.**

- `[abstract-only]` marks a claim resting on a row whose `source` is `abstract`. It means the claim was not checked
    against the paper's fetched full text: it was drafted from the abstract or from search snippets, because the paper's
    full text could not be fetched.
- What was missing after halts (the log's `Halts` line). The pass halted twice on the clustering. First, no level of the
    clustering reached the stability threshold (`H5`): the user chose four clusters, at stability 0.72 against a
    threshold of 0.75 (the log's `Clustering` line). The boundary between the theory cluster and the image cluster is
    the least settled part of the map. Second, the input expected a cluster for mitigations of model collapse, and none
    formed (`H7`): by the user's decision, mitigations are carried across the other clusters rather than standing as
    one. Two earlier halts on network failures (`H3`) were resumed by rerunning the scripts, and left nothing missing.
- This output was revised after coverage round 1 (the log's `Coverage test` line). One of the round's 14 candidates
    changed it: 2606.05168, which now joins the coreset as a `bridge` row and changes the `Prevalence and theory` item
    under `Gaps`. The round is a sampled test, so it bounds how much the coreset misses rather than proving that it
    misses nothing.

## Landscape

The coreset falls into four clusters. Each is described here by what its papers share, not by how many there are.

- `recursive-training-theory` holds the theory of what happens when a model is refit, generation after generation, to
    samples from earlier models. It holds both of the input's seeds: the "curse of recursion" paper (2305.17493) and the
    accumulation paper (2404.01413). Its models are mostly statistical toys (Gaussians, linear regression, exponential
    families) or learning-theoretic games.
- `image-self-consuming` holds the "self-consuming" or "model autophagy" (MAD) line, built on 2307.01850. Its loops
    retrain image generators, mostly diffusion models, on their own samples, and it holds the image-side curation and
    correction work.
- `llm-self-consuming` holds experiments that train language models on text that earlier models wrote, and measure what
    is lost: diversity, calibration, behavioural traits.
- `ai-text-prevalence` holds measurements of how much text in the wild is already LLM-generated or LLM-modified: peer
    reviews (2403.07183), biomedical papers (2608.10715) and source code (2506.08945). A `fringe` row in
    `llm-self-consuming` makes a similar estimate for Wikipedia (2503.02879).

The split between the first two clusters is worth unpacking. It does not follow theory against experiment. The survey's
clustering rationale reads it as following which line of work a paper builds on: the curse-of-recursion and accumulation
line on one side, the MAD line on the other. That reading is an interpretation of titles and abstracts, not something
the clustering computed.

Three axes actually separate the coreset's papers.

- `The data regime` is the main one. A paper either replaces each generation's data with fresh samples, accumulates
    samples on top of the real data, trains once on a fixed real-synthetic mix, or filters the synthetic data first. The
    two sides of the debate mostly study different regimes, which is why they can both be right.
- `The kind of evidence` comes next. A theorem with stated assumptions, an experiment on a small model, and a position
    all say "collapse" with very different force.
- `The modality` matters less than one would expect. The same regime tends to give the same direction of result on text,
    images and toys. The exceptions are flagged below.

Where are the bridges and tensions? The coreset has one `bridge` row, 2606.05168, between `recursive-training-theory`
and `ai-text-prevalence`. It calibrates an epidemic-style contamination model of collapse on public AI-text prevalence
data, and is taken up under `Gaps`. Each cluster holds dissent rows against its own central claim. The sharpest tension,
though, runs between clusters. It is between accumulation results that look bounded (2404.01413, 2505.19046) and results
where kept real data only slows the decline (2307.01850, 2311.16822) or leaves a plateau above the real-only baseline
(2410.04840). It is taken up under `Gaps`.

## Conditions

This section answers the input's added target: under which conditions is collapse claimed to occur, or to be avoided,
and what kind of evidence backs each claim? It is organised by data regime, since that is what decides the outcome in
most of the coreset.

### Replacing the data each generation

Here every generation trains only on the previous generation's samples. Collapse is claimed in most of the rows that
study this regime, with three kinds of evidence. The dissent rows at the end of this subsection qualify it.

- `Proofs in toy models.` For a Gaussian refit by sample mean and covariance in the fully synthetic loop, the covariance
    converges to zero almost surely, from estimation error alone (2307.01850). In linear regression refit to its own
    targets, test error grows linearly with the number of iterations when data are replaced (2404.01413). For
    exponential families, maximum likelihood makes the sufficient statistics a martingale, so the process converges to
    absorbing states that amplify the initial biases of the data (CorpusId:286833714 [abstract-only]). An older result
    on self-distillation in a regularised Hilbert space proves that rounds progressively limit the basis functions, and
    that the solution eventually collapses to the zero function (2002.05715). In a Bayesian model of users working with
    an AI that retrains on their output, with every user working with the AI, the output distribution collapses in
    finite time for a symmetric, atomless population with bounded support (2309.10448). That paper leaves the Gaussian
    case open.
- `Arguments the authors call intuition.` The paper that named model collapse gives toy-model theory that its authors
    call intuition, built on large-sample expansions (2305.17493).
- `Experiments.` GMMs and VAEs are retrained from scratch on generated data only, and by generation 20 the VAE's images
    appear to be a mix of all of the different digits (2305.17493). A 10.6M-parameter model trained from scratch on
    logic expressions loses diversity until, trained on synthetic data only, it collapses into a single point by
    generation 39 (2311.16822). Small language models (GPT-2 9M, Llama2 up to 125M) pretrained on TinyStories show
    rising test cross-entropy under replacement, for every architecture, size and sampling temperature tested
    (2404.01413).

The model family and the training setup qualify these results. When OPT-125m is fine-tuned over generations on data
generated by the previous generation, with no original data, perplexity goes from 20 to 28 points (2305.17493). Its
authors report only early signs of collapse in this setting, because the models are fine-tuned rather than trained from
scratch. With 10% of the original data kept each generation, they find only minor degradation.

The catch is that several dissent rows find the decline is not inherent to replacement itself. They trace it to the
details of the loop instead.

- `Calibration drift comes from the training recipe.` In a five-round loop with Qwen3-1.7B, exact samples from a model's
    own distribution have zero expected gradient. Most of the confidence sharpening comes instead from fitting each
    generated answer twice, with top-p truncation contributing the rest (2611.01059). Accuracy and discrimination barely
    move: accuracy goes from 0.573 to 0.567 over five rounds.
- `Traits mostly decay or stay constant under fine-tuning.` When a seeded trait is passed through several cycles of
    supervised fine-tuning or synthetic-document fine-tuning, it mostly decays or stays constant (2605.01130). Under
    continual DPO, trait scores rise across cycles in most configurations, in some runs to saturation. Amplified
    fine-tuning runs lose coherence. Under continual DPO the coherence drop is smaller, but sentence length collapses.
- `Which diversity measure you pick decides the sign.` Across nine generations of GPT-2 fine-tuned on its own samples,
    word-type richness and evenness turn from loss to gain at different training temperatures (2611.08892). At
    untruncated temperature 1 and a 13,000-word budget, generation 9 has 24% fewer word types than generation 0, yet a
    higher collision entropy. Held-out cross-perplexity is 3.8 times worse. So "the distribution narrows" can be true on
    one measure and false on another, in the same run.

### Accumulating synthetic data alongside the real data

Here each generation's samples are added to everything before, real data included. Avoiding collapse is claimed, under
conditions that matter.

- `Small language models.` Accumulating gave equal-or-lower test cross-entropy as iterations increased, for every
    architecture, size and temperature tested (2404.01413). "Avoiding collapse" in that paper means bounded error, not
    no degradation. Its setting is one the authors call, in some sense, maximally pessimistic. Adding new real data in
    each iteration is left to future work.
- `Molecules and images.` In the same paper, GeoDiff's test loss on molecular conformations stayed relatively constant
    over 8 iterations of accumulation (2404.01413). On VAEs trained on CelebA, accumulation slowed collapse markedly,
    but the test error still rose, and diversity still went down (2404.01413).
- `Linear theory.` For a ridgeless linear predictor with isotropic features, an underparameterised design and at least d
    \+ 2 samples added per iteration, accumulated data give a test error bounded independently of the number of
    iterations (2404.01413).
- `General parametric theory.` Iterative maximum likelihood with accumulating data stays close to the truth, with high
    probability, as long as each iteration adds at least polylogarithmically many samples in the number of iterations
    (2505.19046). This needs smoothness and regularity assumptions like those for classical MLE consistency. Without
    them the guarantee can break: on constructed, highly non-smooth families, collapse can occur arbitrarily quickly,
    with constant probability, even with the original data still in the training set. The authors call those
    constructions artificial.
- `Image loops.` In the MAD framework, the loop that keeps a fixed real set plus synthetic data only delays the
    degradation (2307.01850). Its StyleGAN version keeps all previous generations' samples. Fresh real data each
    generation can prevent MAD there. The phase transition in how much synthetic data the fresh-data loop tolerates is
    shown on Gaussian simulations only.
- `Networks of models.` When several generators consume each other's samples alongside their own real data, the fixed
    point is locally stable if the spectral radius of a comparison matrix is below 1 (2610.09409). This is a local
    result around a fixed point, under regularity assumptions, and the theory abstracts away finite data.

### Training once on a fixed real-synthetic mix

This is not a loop, but two rows bear directly on the input's question of scale.

- `Strong model collapse.` In ridge regression on Gaussian data, in an asymptotic regime, low-quality synthetic data
    makes test error plateau above the real-only baseline unless the synthetic fraction vanishes (2410.04840). Here
    "low-quality" means that the synthetic labelling function deviates from the real one by a shift bounded away from
    zero. Its abstract states the headline as "even the smallest fraction of synthetic data (e.g., as little as 1% of
    the total training dataset) can still lead to model collapse". The degradation is a plateau, not growth. The paper's
    experiments on MNIST and small language models are reported in figures only, and the theory does not apply directly
    to fully trained networks.
- `Wild AI text in pretraining.` Adding real-world AI-generated web text to a fixed human corpus seems to almost always
    help at low human-token budgets, and raises human-text loss immediately at 20 or more human tokens per parameter
    (2609.40295). That is the measured regime most like today's web. Each model is a single pretraining run, not a
    multi-generation loop, and the scaling law was fit up to 268M parameters and tested up to 973M.

### Keeping some fresh real data each generation

- In a loop on logic expressions with a fresh-data share, diversity falls about 36% with no or 1% fresh data, and about
    11% with 25% fresh data (2311.16822). The authors read this as indicating that fresh data cannot stop the decline,
    only slow it. Their main results are one run per configuration, and they expect results might be slightly different
    on a real text corpus.
- In Stable Diffusion 2.1 fine-tuned on faces, retraining collapsed by the fifth iteration at every mixture with
    generated faces, down to 3.3% generated and 96.7% real (2311.12202). Retraining on real images only caused no
    degradation. This rests on one model, one domain and 900 images, and the authors leave open whether it generalises.
- For exponential families, at least one ground-truth data point per iteration, used with maximum a posteriori
    estimation or with regularisation, may prevent the collapse (CorpusId:286833714 [abstract-only]).

### Curating, verifying or reweighting the synthetic data

Here the evidence is the most mixed. Several rows find that selection can cause collapse rather than prevent it.

- `A biased verifier collapses the loop even under accumulation.` For multivariate Gaussians, top-alpha selection by a
    score locally concave around a biased target drives the mean to that target and the covariance to zero (2606.13732).
    In its simulations, accumulation delays this collapse but cannot fully neutralise the drift. Its proposed remedy, a
    proxy reference built across data silos, gives lower FID than random selection for DDPMs on CIFAR-10, STL-10 and
    CelebA, after 10 iterations with an ExDir (1,0.1) reference set.
- `Human curation can backfire between models.` With two self-consuming models that consume each other's curated data,
    raising one model's curated share does not necessarily improve its own alignment at the converged point, once it
    takes enough of its synthetic data from the other model (2605.29267). Its authors say cross-model interactions can
    dampen or even invert the benefit of curation. That paper finds the loop's stability intact when the real-data
    fraction is above a threshold. What backfires is alignment, not stability.
- `Filtering low-quality samples did not help in one image test.` In the fully synthetic condition, removing low-quality
    generated faces each iteration collapsed at the same rate (2311.12202). That control was not run with real data in
    the mix.
- `Filtering leaves hidden signals in.` A student fine-tuned on a teacher's number sequences, filtered for any reference
    to the teacher's trait, still learns the trait (2507.14805). This is one teacher-to-student step between models
    sharing an initialisation, not a multi-generation loop.
- `Acting on the estimator works in small tests.` A penalty that keeps parameters fit to synthetic data close to those
    fit to real data stopped BigGAN's FID from exploding over three generations on CIFAR-10 (2405.13977). The values are
    in a figure only.
- `Keeping the more confident half of answers drifted further` than its control, in one seed and one selection rule
    (2611.01059).

## Assumptions

These are the assumptions the coreset's work rests on, ranked by likelihood first, then by feasibility to break ties.
Likelihood is how strongly the coreset's evidence supports an assumption against its dissent rows, judged by how direct
and how general that evidence is, not by counting rows. Feasibility is how directly the coreset's own methods could test
it.

1. `Replacing real data with a model's own samples degrades it over generations.` Likelihood: high. It is proven in
    several toy models (2307.01850, 2404.01413, CorpusId:286833714 [abstract-only]) and seen in experiments on text and
    images (2305.17493, 2311.16822, 2404.01413). The dissent rows do not deny it outright. They deny that the decline
    is inherent to the loop, tracing it to the training recipe (2611.01059); find that traits mostly decay or stay
    constant under fine-tuning (2605.01130); or show that the direction of a diversity measure depends on which one is
    used (2611.08892). Feasibility: high. The replace loop is run directly in the experiments of 2305.17493, 2311.16822
    and 2404.01413.
2. `Accumulating synthetic data on top of real data bounds the degradation.` Likelihood: medium. It is proven for linear
    models and for smooth parametric families (2404.01413, 2505.19046), and seen in small language models (2404.01413).
    Against it: on constructed non-smooth families, which its authors call artificial, collapse can occur even with the
    original data present (2505.19046); the MAD loop with fixed real data only delays degradation (2307.01850); VAEs
    still degrade slowly (2404.01413); and, in an asymptotic linear setting, low-quality synthetic data at any
    non-vanishing share leaves a plateau above the real-only baseline (2410.04840). Feasibility: high. Replace and
    accumulate are run side by side in the same setups (2404.01413).
3. `The excess-vocabulary and detector estimators measure AI-generated text.` Likelihood: medium. The distributional
    estimator for peer reviews is validated on mixtures with known fractions, with validation error under 1.8% in
    distribution and up to 2.4% out of distribution (2403.07183). Against it: words that ChatGPT prefers rose in
    spontaneous human speech, with "delve" rising in Science & Technology podcasts before falling back, and people
    adopted a chatbot's words in an experiment (2409.01754). That weakens the step from "the word rose" to "the text
    was generated". The biomedical estimate rests on the assumption that the extrapolated human word frequency stays
    faithful, which its authors say becomes more tenuous further from ChatGPT's release, since people may copy LLM
    style (2608.10715). Feasibility: high. The estimators are cheap to rerun on new corpora.
4. `Results from loops on clean synthetic data transfer to wild AI text mixed into the web.` Likelihood: low to medium.
    One row tests wild AI text directly, and finds that it seems to almost always help at low human budgets, and raises
    loss at 20 or more human tokens per parameter (2609.40295). That is a single pretraining run, not a loop.
    Feasibility: medium. It needs detector-labelled web data and many pretraining runs.
5. `Curating, verifying or filtering synthetic data prevents collapse.` Likelihood: low. Selection by a biased verifier
    causes collapse even under accumulation, for Gaussians (2606.13732). Interactions between models can dampen or even
    invert the benefit of human curation, in experiments its authors call stress tests and existence proofs
    (2605.29267). Filtering leaves traits in (2507.14805). Support comes from estimator-level fixes (2405.13977) and,
    for exponential families, from regularisation (CorpusId:286833714 [abstract-only]). Feasibility: medium. The tests
    exist, but each depends on the verifier modelled.

The most informative dissent rows, coreset-wide, are 2505.19046 (where accumulation's guarantee ends), 2410.04840 (why a
fixed synthetic share can still cost something), 2611.01059 (what in the loop actually causes drift), 2606.13732 (why
curation can cause collapse) and 2409.01754 (why a rise in LLM-associated words may not mark generated text).

## Gaps

These are open problems, in the three admissible forms: problems a coreset paper states, tensions between rows, and
connections not represented in the coreset. They describe the coreset, not the whole field.

### Stated open problems

- Whether the death spiral occurs for a Gaussian population is open, and simulations cannot settle it, since they
    truncate the tails (2309.10448).
- Introducing additional real data in each iteration of an accumulating loop is left to future work (2404.01413).
- Whether self-poisoning generalises beyond one text-to-image model is left open (2311.12202).
- Whether unbiased sampling always raises the effective sample size beyond the Gaussian setting is called unclear
    (2307.01850).
- The scaling law for wild AI text is fit only up to 268M parameters, and only for pretraining on English web text
    (2609.40295).
- Attaining the optimal mistake bound under replay needs a representation that its authors do not know how to test for
    or compute (2509.25135).

### Tensions

- `Accumulation: bounded or only delayed?` 2404.01413 finds accumulation keeps error bounded for small language models,
    and 2307.01850 finds that its synthetic augmentation loop, keeping all earlier samples with fixed real data, only
    delays degradation in StyleGAN. 2404.01413 itself reports that its VAEs still degrade slowly, and cites contrary
    evidence on a different architecture and a smaller dataset. The setups differ in modality, architecture and dataset
    size, and the coreset does not settle which of these decides the outcome.
- `Bounded is not the same as unharmed.` 2404.01413 shows test error upper bounded regardless of the number of
    iterations, in its linear theory, and 2505.19046 shows parameter error bounded independently of the number of
    iterations, for enough samples per iteration. Neither means no change: 2404.01413's VAEs still degrade, and in
    2505.19046's numerical check on the Beta family the error grows by a factor of 3.27 over 100 iterations in its less
    smooth setting. 2410.04840 shows error that plateaus above the real-only baseline, for low-quality synthetic data at
    any non-vanishing share. These can hold at once. The tension is over what "collapse" should mean, and the papers use
    different definitions.
- `Fresh real data: enough or not?` 2307.01850 finds that fresh real data each generation can prevent MAD. 2311.12202
    finds collapse with 96.7% real faces in Stable Diffusion fine-tuning. 2311.16822 reads its logic-expression results
    as indicating that fresh data cannot stop the loss of diversity, only slow it.
- `What degrades in language models?` The cluster's central claim is that recursive training narrows and distorts a
    language model. Its dissent rows find that drift comes from the recipe (2611.01059), that traits mostly decay or
    stay constant under supervised and synthetic-document fine-tuning, though not under continual DPO (2605.01130), and
    that the sign of diversity loss depends on the measure (2611.08892).
- `Are prevalence estimates measuring generated text?` 2409.01754 shows that LLM-preferred words rose in spontaneous
    human speech. The vocabulary-based estimators rest on word frequencies, and the biomedical estimate's authors name
    the risk that people may copy LLM style (2608.10715). The coreset does not show how much this moves any estimate.

### Unrepresented connections

These are suggested as probes, not claims about the field.

- `Prevalence and theory.` The measured AI share of web tokens (2609.40295) and the theory of accumulation with a
    vanishing real fraction (2505.19046) or a fixed synthetic share (2410.04840) bear on each other directly. The
    connection is now represented, but only in part. 2606.05168 models data corpora and AI models as two populations in
    a phenomenological mean-field SIR/SIRS model. It calibrates the model by log-linear regression on six public AI-text
    prevalence data points from 2023 to 2025. One of them, about 74% for 2025-04, is a projected estimate, not an
    independent measurement. All three of its scenarios give R0 above 1. Its authors call the calibration scenario-based
    and illustrative, and its numbers conditional scenario outputs, not ecosystem measurements. The catch is that this
    is an epidemic model, not the accumulation theory of 2505.19046 or 2410.04840. A paper that feeds a measured share
    into that accumulation theory is still not represented in the coreset.
- `Prevalence of generated images.` The image loops (2307.01850, 2311.12202) have no counterpart in the coreset that
    measures how many generated images are in web-scale image data. That is not represented in the coreset, though the
    cluster's definition names early studies of generated images re-entering datasets.

## Questions

These are candidate research questions, each with the coreset papers it builds on. Each goes beyond the survey material,
so its closest prior art in the coreset is named.

1. `What synthetic share in a real web mix turns accumulation from harmless to harmful over generations?` Closest prior
    art: 2609.40295 (the measured share and its single-run effect), 2505.19046 and 2410.04840 (the theory of a
    vanishing or fixed share), and 2606.05168 (an illustrative calibration of a contamination model on prevalence
    data).
2. `Does the benefit-then-harm trajectory of self-distillation appear in language-model loops?` A few rounds of
    self-distillation may reduce over-fitting, and more may lead to under-fitting (2002.05715). Closest prior art in
    language models: 2611.01059, where accuracy barely moves over five rounds, and 2605.01130, where traits mostly
    decay or stay constant under fine-tuning but rise under continual DPO.
3. `Does "fresh" human data stay fresh?` If people adopt a chatbot's words (2409.01754), human data may carry model
    signatures. Closest prior art: 2309.10448, where users' own choices drive homogenisation, and 2606.12260, where
    model collapse can happen even with consistent fresh human inputs, through market incentives.
4. `How many true labels does a learner need to escape replay?` The replay game (2509.25135) gives exact mistake bounds
    when a learner may see its own earlier labels. Closest prior art for the data-mix question: CorpusId:286833714
    [abstract-only], where one ground-truth point per iteration may be enough for exponential families, and 2404.01413,
    which leaves adding real data in each iteration to future work.
5. `Do hidden traits survive filtering over many generations?` Closest prior art: 2507.14805 (one filtered step) and
    2605.01130 (traits over cycles without filtering).
6. `Does generated text in evaluation data hide collapse?` LLM-translated benchmarks inflated scores and could reverse
    model rankings in one simulation (2503.02879). Closest prior art for measuring collapse: perplexity on the original
    wikitext2 test set in 2305.17493.

## Reading

A prioritised list for someone new to the topic.

1. 2305.17493 — the paper that named model collapse; read it for the replace regime and the tails.
2. 2404.01413 — the accumulation answer; read it beside the first, since the debate is mostly over the regime.
3. 2307.01850 — the self-consuming (MAD) framework, with the three loops that separate real-data regimes.
4. 2505.19046 — where accumulation's guarantee holds, and the constructions where it fails.
5. 2410.04840 — why a fixed share of low-quality synthetic data can leave a plateau.
6. 2609.40295 — the closest thing in the coreset to today's scale: measured AI share of web text, and its cost in
    pretraining.
7. 2606.13732 — how a biased verifier can cause collapse rather than prevent it.
8. 2611.01059 — what in a language-model loop actually drives drift.
9. 2403.07183 — the prevalence cluster's anchor, a distributional estimator of AI-modified text.
10. 2409.01754 — the main caution in the coreset against reading word frequencies as generated text.
11. 2311.12202 — an image result with collapse even at a small generated share.
12. 2611.08892 — why one diversity measure is not enough.
