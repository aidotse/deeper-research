# Model collapse

## Topic

Model collapse: what happens when generative models are trained, generation after generation, on data that earlier
generative models produced. I want to understand when the model's distribution degrades (losing its tails, narrowing,
drifting), when it does not, and why. This covers the theory of recursive training, the experiments on language and
image models, and the proposed mitigations, such as keeping real data in the mix, curating or verifying synthetic data,
and detecting generated content before it enters a training set. It also covers measurements of how much of the text a
model might train on (the web, social media, papers, news) is already AI-generated, since they bear on whether collapse
matters at today's scale.

## Context

- The field disagrees on whether collapse is inevitable. Two seed papers stand for the two sides: `2305.17493` (the
  "curse of recursion", which argues that collapse follows from recursive training) and `2404.01413` (which argues that
  accumulating synthetic data alongside real data, rather than replacing it, avoids collapse). I want both sides
  represented, and the conditions under which each holds.
- The same phenomenon goes by several names: model collapse, self-consuming generative models, model autophagy, and
  recursive or iterative retraining. Searches should cover all of them.
- An open question I care about: does any of this matter at today's scale, given that web data is only partly generated,
  and is mixed with real data rather than replacing it?

## Coreset Spec

- **`Conditions`** — the conditions under which collapse is claimed to occur, or to be avoided: the data regime, the
  model family and the number of generations. Say what kind of evidence backs each claim.

## Dimensions

Use `n/a` where a dimension genuinely does not apply, rather than leaving it blank or guessing.

- **`evidence`** — values: `proven`, `derived`, `empirical`, or `position`. What kind of claim the paper's central
  result is: `proven` is a theorem with stated assumptions; `derived` is an approximation or limit argument that is not
  a proof of the general case; `empirical` is a measured result from experiments; `position` is a survey or position
  paper with no original result.

- **`regime`** — values: `replace`, `accumulate`, `curated`, `mixed`, or `n/a`. How each generation's training data is
  built, in the paper's main setting: `replace` trains each generation only on the previous one's outputs; `accumulate`
  adds synthetic data to the real data kept from before; `curated` filters, verifies or reweights the synthetic data
  before training; `mixed` compares several of these as its main result; `n/a` trains no generations, such as a single
  training run on a fixed mix of real and other data. This matters because the two sides of the debate mostly study
  different regimes.

- **`modality`** — values: `text`, `image`, `toy`, `multiple`, or `n/a`. What the main experiments or the theory model:
  `text` includes source code; `toy` is a simple statistical model such as Gaussians or linear regression, and
  `multiple` is more than one of the others.

## Clustering

- `expect`: mitigations of model collapse
- `exclude`: mode collapse in GANs, a failure within one training run, with no recursion over generations; neural
  collapse, the geometry of last-layer features; synthetic data used once for training, with no recursive loop, unless
  the study's main finding is how the trained model's distribution narrows, loses its tails or drifts, which is one
  generation of the loop and is in; feedback loops of predictive or recommender models (performative prediction), where
  a deployed model's outputs shape the data it later learns from but no generative model is trained on generated data;
  self-training for capability gains, where a model trains on its own filtered outputs to improve a skill such as
  reasoning, and the question is the gain rather than whether the model degrades over generations; detection,
  watermarking or curation of generated content that cites model collapse only as motivation, rather than testing its
  method as a defence against degradation across generations or as filtering of training data
