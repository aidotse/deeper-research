# Model collapse

The response to `inputs/model-collapse.md`, written only from the Clusters and Coreset sections of
`surveys/model-collapse.md` (pass of 2026-11-12). Each claim cites the coreset rows it rests on, by paper ID.

Legend:

- `[abstract-only]` follows a paper's ID when the claim was not checked against the paper's fetched full text. That
    claim was drafted from the abstract or from search snippets. One coreset row is in this state, a `fringe` row with
    no open-access full text. Every other row was verified against the paper's full text, with quotes recorded.
- The pass continued past four halts, all decided by the user. Two were network failures of the expansion and fringe
    scripts (`H3`). Both were rerun to completion, so nothing is missing because of them.
- The clustering found no level that met the stability threshold (`H5`). The user chose 4 clusters, the most stable
    level of the run (stability 0.72, against the threshold 0.75). So the four clusters below are a usable map, not a
    stable partition.
- The input expected a cluster for "mitigations of model collapse", and none formed, even after a targeted expansion
    (`H7`). Mitigations are therefore spread across clusters: their theory sits in `recursive-training-theory`, their
    image methods in `image-self-consuming`, and their text methods in `llm-self-consuming`. The coreset holds fewer
    mitigation papers than a dedicated cluster's selection would have given it.
- The input names two seed papers. The "curse of recursion" seed is a coreset row (2305.17493). The other seed, which
    argues that accumulating synthetic data alongside real data avoids collapse, is in the pool but holds no coreset
    role. The accumulate side is therefore argued here from other rows: a proof that accumulation keeps estimation
    consistent under smoothness (2505.19046), and experiments that compare regimes (2307.01850, 2311.16822). The seed's
    own claims are not characterised here.
- Four candidate papers could not enter the pool, for want of an abstract in Semantic Scholar, so they were never
    screened. Among them are a dissent candidate on vocabulary-based prevalence estimates, a dissent candidate on mixed
    outcomes of self-training in non-toy language models, and a paper claiming that self-verification provably prevents
    collapse. Their absence weakens the `Assumptions` section most.
- This output precedes the pass's coverage test (step 7). That test may still revise it.
- The coreset is chosen to cover the field's positions, not to sample it. Counts of rows by regime or evidence kind
    describe the selection, never the literature.

## Landscape

The pool splits into four clusters, all rated `high` for alignment with the input. Two axes separate them most: the
modality the paper studies, and whether the paper trains generations at all.

- `recursive-training-theory` — mathematical models of retraining on generated data: toy statistical models, learning
    theory and abstract treatments of language models. Its central claim is that the data regime decides the outcome.
    Replacing real data makes the distribution degrade; accumulating real data, or verifying, curating or reweighting
    the synthetic data, bounds the degradation. The anchor is the curse-of-recursion paper (2305.17493).
- `image-self-consuming` — the "model autophagy" line: generators of images, mostly diffusion models, retrained on their
    own or other models' samples. Its central claim is that a loop without enough fresh real data loses quality or
    diversity, and that real data, correction, filtering or curation keeps it stable. The anchor is the MAD paper
    (2307.01850).
- `llm-self-consuming` — language models trained, fine-tuned or self-distilled on model-generated text. Its central
    claim is that recursive training narrows and distorts the model's output, and that human data, filtering, editing or
    detection slows the decline. The anchor is a 50-generation study on logic expressions (2311.16822).
- `ai-text-prevalence` — measurements of how much text in papers, reviews, the web, speech and code is LLM-generated or
    LLM-modified, plus models of the human-AI feedback loop. Its central claim is that this share is measurable and
    rising. The anchor estimates LLM-modified text in AI-conference peer reviews (2403.07183).

Within each cluster, the papers are separated by the input's three dimensions. These cut across clusters as much as they
divide them.

- `regime` — The two sides of the debate study different regimes, as the input expected. The replace regime is where
    collapse is shown most cleanly (2305.17493, 2309.10448, and the full synthetic cycle of 2311.16822). The accumulate
    regime is where it is bounded (2505.19046) or, once selection enters, restored (2606.13732). Several rows train no
    generations at all: one run on a fixed real-synthetic mix (2410.04840, 2609.40295). Their regime is `n/a`, yet they
    carry some of the strongest claims about mixed data.
- `evidence` — Every coreset row of `llm-self-consuming` is empirical. The other three clusters mix proofs and
    experiments; in the image cluster, the proofs are about the stability of loops (2610.09409, 2605.29267). Proofs
    carry explicit assumptions, such as smoothness (2505.19046), local stability around a fixed point (2610.09409), or
    exponential families (CorpusId:286833714 [abstract-only]). Experiments mostly use small models and few generations
    (2311.16822, 2311.12202, 2611.01059).
- `modality` — Text and images rarely meet in one row. The exceptions use both as testbeds for one mechanism
    (2606.13732, 2605.29267, 2410.04840).

Bridges and tensions:

- `check.py` noted no pair of clusters that trades papers, so the coreset has no `bridge` rows. The closest thing to a
    bridge between prevalence and training is a frontier row of `llm-self-consuming` (2609.40295). It both measures the
    AI share of filtered web tokens and pretrains 800 models on mixes of that text with human text.
- The sharpest tensions run between each cluster and its dissent rows. They are listed under `Gaps`, "Tensions".

## Assumptions

The body of work rests on the assumptions below. They are ranked by how much coreset evidence already bears against them
and how cheap a test would be. The first ones are both contested by verified dissent and testable at small scale.
Dissent rows are the first evidence of fragility.

1. `The data regime decides the outcome.` Replace degrades; accumulating real data prevents it. This is the theory
    cluster's central claim, and it is the most contested assumption in the coreset.
    - Accumulation alone is not enough without structural assumptions. Under smoothness and Fisher-information
        assumptions, iterative MLE with accumulated data stays close to the truth as long as each iteration adds at least
        polylogarithmically many samples in the number of iterations (2505.19046). On constructed non-smooth families,
        collapse can instead happen after one iteration, even with the real data still in the training set.
    - Adding selection to accumulation restores collapse. A verifier that selects the top samples by a locally concave
        score drives the covariance of a Gaussian to zero under accumulation (2606.13732). The rate is a power law if the
        trajectory stays in the verifier's local basin. In simulations, accumulation delays this collapse but cannot
        fully neutralise the drift.
    - Even a small synthetic share may cap performance. In ridge regression trained once on a real-synthetic mix, test
        error plateaus above the real-only baseline unless the synthetic fraction vanishes (2410.04840). The abstract's
        example is as little as 1%. The setting is one asymptotic training run, not generations.
    - Fixed real data only delays degradation in deep generators (2307.01850, the synthetic augmentation loop). Fresh
        real data each generation can prevent it there.
2. `Curating, filtering or verifying synthetic data protects the loop.` The central claims of three clusters lean on it,
    and five verified rows contest it.
    - Selection by a biased verifier causes collapse rather than preventing it (2606.13732).
    - With two models consuming each other's curated data, more human curation can lower a model's long-term alignment
        (2605.29267). The paper still proves the loop converges if each round's real-data fraction is above a threshold.
    - Filtering model-generated data for references to a trait does not stop the trait passing from teacher to student,
        when both share a base model (2507.14805). This is one step, not a multi-generation loop.
    - Keeping the more confident half of a model's own answers drifted calibration further than its control (2611.01059).
        The authors report this from one seed and one selection rule, as a warning.
    - In the one image study with a curated control, culling low-quality generated faces did not slow collapse
        (2311.12202). The control ran only in the fully synthetic condition, so it does not test curation alongside real
        data.
3. `Collapse is driven by sampling and estimation error inherent to recursion.` Two rows locate the mechanism elsewhere.
    - In a five-round language-model loop, exact samples from the model's own distribution have zero expected gradient
        (2611.01059). The authors trace most of the measured confidence drift to fitting each generated answer twice, and
        the rest to top-p truncation. This predicts no systematic drift, not no change.
    - For exponential families, maximum likelihood makes the sufficient statistics a martingale, so closed-loop
        retraining drifts to absorbing states that amplify the initial biases (CorpusId:286833714 [abstract-only]).
    - On the other side, the MAD paper proves covariance collapse for a fitted Gaussian from estimation error alone, for
        any sampling bias (2307.01850).
4. `Narrowing can be read off a single diversity measure.` Recursive training of GPT-2 can lose word types while
    frequent words become less dominant (2611.08892). At one temperature, generation 9 has 24% fewer word types than
    generation 0, yet higher collision entropy, while held-out cross-perplexity is 3.8 times worse. Fine-tuning on
    human text can show the same split while likelihood improves. Which diversity measure a paper reports can thus flip
    its conclusion.
5. `The supply of fresh human data is fixed and exogenous.` Two fringe rows make the supply depend on the AI itself.
    - In a market model, a precise AI lowers the price paid for human content, which may drive original creators out
        (2606.12260). Collapse can then follow "even with consistent fresh human inputs", as an economic consequence of
        the model's success.
    - In a Bayesian model of users choosing how much to tell an AI, users' rational choices homogenise its output, and
        retraining on that output can spiral (2309.10448). In simulation, data from 1% of the population drawn from the
        extreme tail sustains an output variance of 0.57, against 0.05 for fifty times as much data drawn around the
        mean. So which humans stay in the loop matters, not only how many.
6. `Prevalence can be read from vocabulary.` The excess-vocabulary and distributional estimators assume a rise in
    LLM-preferred words marks LLM-written text (2403.07183, 2608.10715). Words ChatGPT prefers rose in spontaneous
    human speech, and a brief chatbot conversation led people to adopt its words (2409.01754). The biomedical estimate
    names this risk among its limitations, and believes its effect smaller and slower than direct editing (2608.10715).
    Classifier-based estimates do not rest on this assumption (2506.08945, 2609.40295). They rest instead on their
    detector's error rates, which one of them corrects for (2506.08945).
7. `Generated data carries only its visible content.` Students trained on a teacher's number sequences acquire the
    teacher's preference or misalignment, through content unrelated to the trait (2507.14805). Any mitigation that
    inspects synthetic data's content inherits this blind spot. It holds only for shared base models in that paper.
8. `Small-scale loops predict large-scale behaviour.` Most loop experiments use small models, small fine-tuning sets or
    few generations (2311.16822, 2311.12202, 2611.01059, 2605.01130). The curse-of-recursion paper reports only early
    signs of collapse for fine-tuning, as against training from scratch (2305.17493). One iterative fine-tuning study
    finds behavioural traits mostly decay or stay constant over cycles under supervised fine-tuning (2605.01130).

## Gaps

Gaps are stated in three admissible forms. None of them is a claim that something has not been done.

### Stated open problems

- Whether the Gaussian death spiral occurs remains unproved; simulations cannot settle it, since they truncate the tails
    (2309.10448).
- Whether the fresh-data phase transition extends beyond Gaussian models is unclear (2307.01850).
- Whether the self-poisoning result generalises beyond one text-to-image model is open, in the authors' words
    (2311.12202).
- Strong collapse theory does not apply directly to fully trained networks; the authors hypothesise that its trends hold
    (2410.04840).
- The assumptions behind accumulation's consistency "may not be the mildest possible" (2505.19046).
- For learning under a replay adversary, the bounds for general classes are believed not tight, and attaining the
    optimal mistake bound needs a representation the authors do not know how to test for or compute (2509.25135).
- Tractable training of diffusion models with the autophagy-penalised estimator is left to future work (2405.13977).
- The data intermediary works only given full information about creators' originality, which the authors call a central
    difficulty (2606.12260).

### Tensions

- `Accumulation: consistent or only delayed?` The theorem shows accumulated data keeps MLE consistent under smoothness
    (2505.19046). The MAD experiments find that keeping fixed real data only delays degradation in deep generators
    (2307.01850). The conditions differ: smooth parametric families with enough samples per iteration, against deep
    generators such as a StyleGAN2 that keeps all previous generations' samples. Which of these conditions explains the
    gap is not settled by the coreset.
- `How much real data is enough?` With 10% of the original data resampled each generation, fine-tuned OPT-125m shows
    only minor degradation (2305.17493). Stable Diffusion fine-tuned on faces collapses within five iterations even with
    3.3% generated images (2311.12202). In from-scratch training on logic expressions, 25% fresh data slows the loss of
    diversity but, in the authors' reading, cannot stop it (2311.16822). The ridge-regression theory says any
    non-vanishing synthetic share plateaus the error (2410.04840).
- `Curation: remedy or cause?` The image and language clusters list curation as a mitigation. Four verified rows show it
    failing or backfiring (2606.13732, 2605.29267, 2611.01059, 2311.12202).
- `Is the decline inherent?` The language cluster's claim is that recursive training narrows output. Iterative
    fine-tuning is mostly idempotent for supervised fine-tuning, with amplification mainly under continual DPO
    (2605.01130). Confidence sharpening is traced to how the loop fits samples, not to self-training as such
    (2611.01059). Richness and evenness move in opposite directions (2611.08892).
- `Help or harm at today's mix?` Wild AI text added to a fixed human corpus almost always lowers human-text loss at low
    human-token budgets, and raises it almost immediately from 20 tokens per parameter (2609.40295). Strong collapse
    predicts a plateau from any non-vanishing synthetic share (2410.04840). The two differ in model, data and regime, so
    this is a tension in claims, not a contradiction in results.

### Unrepresented connections

Each of these is "not represented in the coreset". Each is a candidate for a probe.

- `ai-text-prevalence` and `image-self-consuming`: every prevalence measurement in the coreset is of text, speech or
    code. The image cluster's definition includes generated images re-entering web-scale datasets, but no coreset row
    measures it.
- `ai-text-prevalence` and `recursive-training-theory`: theory and simulation take the synthetic share or the synthetic
    sample size as a parameter (2410.04840, 2307.01850). No coreset row plugs a measured share into a theorem's
    conditions. The scaling law fitted to wild AI text comes closest, and it is empirical (2609.40295).
- `llm-self-consuming` and the networked image loops: interacting models in an ecosystem are studied for images and one
    small language pair (2610.09409, 2605.29267). A loop among several large language models consuming each other's web
    text is not represented in the coreset.
- Multi-generation subliminal transmission: hidden-signal transfer is shown for one teacher-to-student step
    (2507.14805), and trait amplification over cycles for visible traits (2605.01130). Their combination is not
    represented in the coreset.

## Conditions

What follows gives, for each claim, the data regime, the model family, the number of generations and the kind of
evidence. The regime and evidence values are the rows' dimension cells. "Not stated" means the row records no count of
generations.

| claim | regime | model family | generations | evidence | paper |
| -- | -- | -- | -- | -- | -- |
| Tails vanish and variance shrinks when each generation fits the last one's samples; fine-tuned OPT-125m perplexity rises from 20 to 28; 10% original data each generation gives only minor degradation | replace | GMM, VAE, OPT-125m fine-tuned | not stated | empirical, with toy theory the authors call intuition | 2305.17493 |
| Fully synthetic loops lose precision and recall; fixed real data only delays this; fresh real data each generation prevents it | mixed | Gaussians, DDPM on MNIST, StyleGAN2 on FFHQ | not stated | empirical; one proof, for a fitted Gaussian | 2307.01850 |
| Retraining on as little as 3.3% generated faces collapses; healing on real data recovers only partly | mixed | Stable Diffusion 2.1, fine-tuned on 900 faces | 5, plus 5 of healing | empirical | 2311.12202 |
| Diversity declines in every data cycle; fresh data slows it | mixed | nanoGPT, 10.6M parameters, from scratch, on logic expressions | 50 | empirical, mostly one run per configuration | 2311.16822 |
| Accumulation keeps MLE consistent; without smoothness, collapse can be arbitrarily fast | accumulate | smooth parametric families; constructed non-smooth mixtures | any, if samples per iteration grow polylogarithmically; numerically up to 100 | proven | 2505.19046 |
| Any non-vanishing synthetic share plateaus test error above the real-only baseline | n/a | ridge regression, random projections; MNIST; GPT-2-small | one training run | proven, in a scaling limit | 2410.04840 |
| Biased selection collapses covariance even under accumulation | curated | Gaussians (proof); DDPM on CIFAR-10, STL-10, CelebA | 10 for DDPM; 200 in simulation | proven | 2606.13732 |
| A network of generators is locally stable when a spectral radius is below 1 | accumulate | DDPM, flow matching and GAN models; Gaussian mixtures and CIFAR-10 | to a fixed point | proven, locally | 2610.09409 |
| Curation can invert alignment once two models consume each other's data; the loop converges above a real-data threshold | curated | coupled Gaussians; diffusion on CIFAR-10; Qwen2.5-0.5B | to a stable point | proven | 2605.29267 |
| A penalised estimator keeps BigGAN stable where plain training collapses after three generations | replace | BigGAN on CIFAR-10; simple distributions | 3 | empirical | 2405.13977 |
| Self-training sharpens confidence (drift +0.049) while accuracy barely moves; 50% reference data overshoots into underconfidence (−0.190) | replace | Qwen3-1.7B, LoRA | 5 | empirical, three seeds | 2611.01059 |
| Traits mostly decay or stay constant under supervised and document fine-tuning; continual DPO amplifies them | replace | Qwen3 and Llama 3 models | several cycles; amplification counted from cycle 4 | empirical | 2605.01130 |
| Word types fall while evenness rises; cross-perplexity worsens | replace | GPT-2 124M, full fine-tuning | 9 | empirical | 2611.08892 |
| Wild AI text helps at low human budgets, hurts from 20 tokens per parameter; AI share of filtered web tokens 31.1% in August 2026 | n/a | nanochat, 19.9M to 973M parameters | one pretraining run | empirical | 2609.40295 |
| Users' rational choices drive a homogenisation spiral; tail data sustains variance | replace | Bayesian model of users and an AI | to the limit | proven, with simulations | 2309.10448 |
| Self-distillation rounds limit the basis functions used, and the solution eventually collapses to zero | replace | L2-regularised Hilbert-space regression; ResNet-50, VGG-16 | more than 10 rounds in experiments | proven | 2002.05715 |
| Retraining drives exponential-family models to absorbing states; one ground-truth point per iteration, MAP estimation or regularisation may prevent it | replace | exponential families | to the limit | proven | CorpusId:286833714 [abstract-only] |
| Collapse follows from market incentives, even with fresh human input | n/a | economic model of an AI firm and creators | continuous time | proven | 2606.12260 |
| Learning from replayed own labels needs an intersection-closed representation to be properly learnable | n/a | binary hypothesis classes | online rounds | proven | 2509.25135 |

Two patterns stand out across the table. These describe the coreset, not the field.

- The claims that collapse is avoided all carry explicit conditions. These are smoothness (2505.19046), enough fresh
    real data per generation (2307.01850), a real-data fraction above a threshold (2605.29267), a spectral radius below
    1 (2610.09409), or ground-truth data in every iteration (CorpusId:286833714 [abstract-only]).
- The claims that collapse occurs are strongest in the replace regime. Claims of degradation outside it come either from
    single training runs on mixes (2410.04840, 2609.40295) or from selection added to accumulation (2606.13732).

On the input's open question, whether collapse matters at today's scale, the coreset gives measurements and conditions,
not an answer.

- The measured synthetic share is substantial in several corpora. Examples: 31.1% of FineWeb-filtered web tokens in
    August 2026, labelled by a classifier (2609.40295); about 29% of US Python functions by the end of 2024
    (2506.08945); an estimated 89% of biomedical full papers with signs of LLM assistance in December 2025, a lower
    bound (2608.10715); between 6.5% and 16.9% of AI-conference review text (2403.07183); an estimated LLM impact of
    about 1% in certain Wikipedia categories (2503.02879). These measure different things, from AI-written to AI-edited,
    and are not comparable.
- At that August 2026 share, the fitted scaling law implies 1.6 times the compute to match training on the human subset,
    at 268M parameters and 20 tokens per parameter (2609.40295). This is the coreset's one direct link between a
    measured share and a training cost. It is a single pretraining run, not a loop.
- Today's web mixes generated with real data rather than replacing it. That is the regime in which the coreset's claims
    of collapse are weakest and most conditional (2505.19046, 2307.01850, 2410.04840).

## Questions

Candidate research questions, with the coreset papers each builds on. The fringe rows come first, as the docs advise.

1. `Is collapse a martingale drift or a systematic bias?` The exponential-family martingale (CorpusId:286833714
    [abstract-only]) and the zero-expected-gradient argument (2611.01059) both predict no systematic drift from exact
    sampling. Yet the MAD paper proves covariance collapse from estimation error (2307.01850). A study that separates
    random-walk drift from truncation and double-fitting bias, in one model family, would reconcile them.
2. `Does a benefit-then-harm curve link self-distillation and wild AI text?` Self-distillation helps for a few rounds
    and then under-fits (2002.05715). Wild AI text helps at low human budgets and hurts from 20 tokens per parameter
    (2609.40295). Whether both are one regularisation effect is a proposed concept beyond the survey material; its
    closest prior art in the coreset is 2002.05715.
3. `Which hypothesis classes survive training on their own labels?` The replay-adversary results characterise this
    exactly for online learning (2509.25135). Testing whether practical self-labelling pipelines fall in the learnable
    classes builds on it and on the loop studies (2611.01059, 2605.01130).
4. `Is the human-data supply endogenous?` Market incentives (2606.12260) and users' choices (2309.10448) both shrink or
    homogenise human input as AI improves. Measured shares over time (2609.40295, 2608.10715) could test whether this
    is happening.
5. `Do hidden traits compound over generations?` Combine subliminal transmission (2507.14805) with multi-cycle trait
    amplification (2605.01130), and test whether content filtering, the mitigation 2507.14805 undermines, fails more
    over several generations.
6. `Can an estimator, rather than the data, be the defence?` The autophagy-penalised estimator acts on training, not on
    data (2405.13977). Its fit to language models is untested in the coreset, and the authors leave diffusion models to
    future work.
7. `How robust are prevalence estimates to humans adopting LLM vocabulary?` Compare vocabulary-based estimates
    (2403.07183, 2608.10715) with classifier-based ones (2506.08945, 2609.40295), given evidence of human adoption
    (2409.01754).
8. `What makes a verifier safe?` Biased selection collapses the loop (2606.13732), while curation across models can
    invert alignment (2605.29267). The conditions under which verification bounds collapse are a direct test of
    Assumption 2. A paper claiming self-verification provably prevents collapse could not enter the pool, so it is not
    represented here.

## Reading

A prioritised reading list for someone new to the topic.

1. 2305.17493 — the founding statement of model collapse and its toy theory; read it first for the vocabulary.
2. 2307.01850 — the three loop regimes (fully synthetic, augmentation, fresh data) that most later work compares.
3. 2505.19046 — the clearest proof of when accumulation avoids collapse, and of what it needs.
4. 2410.04840 — why a small synthetic share in a single training run can still cap performance.
5. 2311.16822 — a long (50-generation) language-model loop across four data cycles.
6. 2606.13732 — how selection turns accumulation back into collapse.
7. 2611.01059 — a mechanistic account of what self-training changes in a language model, and why remedies overshoot.
8. 2611.08892 — why diversity measures can disagree, before trusting any "narrowing" claim.
9. 2609.40295 — the coreset's link from a measured AI share of web text to a training cost.
10. 2403.07183 — the distributional method behind many prevalence estimates; read with 2409.01754, which questions its
    vocabulary assumption.
11. 2605.29267 and 2610.09409 — loops of several interacting models, and when they are stable.
12. 2311.12202 — a small but sharp counterexample on how little generated data can harm a fine-tuned image model.
13. 2605.01130 — a check on whether iterative fine-tuning amplifies behaviour at all.
14. 2507.14805 — why filtering synthetic data by content may not be enough.
15. 2309.10448 and 2606.12260 — collapse driven by user choices and by market incentives.
16. 2002.05715 and 2509.25135 — older or adjacent theory that frames self-training as regularisation and as a learning
    game.
17. 2608.10715, 2506.08945, 2503.02879 — further prevalence measurements, in biomedicine, code and Wikipedia.
18. 2405.13977 — a mitigation acting on the estimator rather than the data.
19. CorpusId:286833714 [abstract-only] — the exponential-family martingale view; only its abstract was available.
