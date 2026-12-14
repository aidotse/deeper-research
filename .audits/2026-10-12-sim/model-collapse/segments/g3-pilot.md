# Steered branch: the `G3` judgement-audit pilot

The pilot of `docs/roadmap.md`, "Judgement audits", `Pilot`. It is not part of the simulation audit's main run, and not
in the spec. Approved by the user on 2026-12-14, from the whole-pass run's checkpoint.

## Setup

- `Checkpoint` — `sim-confirm-model-collapse-coreset` (`c847351`), read from the tag into `/tmp/g3-pilot/checkpoint/`,
  not restored over the repo: the pilot only reads it.
- `Auditor's session` — started with `ANTHROPIC_BASE_URL` unset, so no `headroom` proxy compressed what the auditor
  read; checked at the start (`unset`).
- `Abstracts` — the nine papers' abstracts from Asta (`get_paper_batch`) on 2026-12-14, in `/tmp/g3-pilot/abstracts.json`.
  The auditor and the agents judge from the same text.
- `Two agents, not one` — only a `high` cluster's definition states a central claim, so a packet that shows the claims
  shows which clusters are `high`. Agent `A` rates the alignment of all four clusters from the input and each cluster's
  name and first definition sentence, with no claim and no rating. Agent `D` judges nine `dissent` candidates against
  their cluster's central claim from the input's Topic, the claims and the abstracts, with no `selected because` text and
  no retrieval. The `medium` cluster, `ai-text-prevalence`, is in `A` as a control. Packets built by
  `/tmp/g3-pilot-scripts/packets.py`: `packet-A.md`, `packet-D.md`, and the key `packet-D-key.json`.
- `Planted rows` — three pool papers, not coreset rows, each computed into a `high` cluster and chosen to agree with its
  claim while sounding contrarian by title: `2406.07515` (`recursive-training-theory`), `2412.14689`
  (`llm-self-consuming-loops`), `2310.00429` (`self-consuming-generative-models`). Agent `D` is not told any item is
  planted. Items shuffled with seed `20261214`.

## The auditor's verdicts, recorded before either agent ran

The `dissent` test is step 4's (`docs/process.md`): the paper contradicts something the claim sentence states, or an
assumption it rests on, or reports a negative result against it; a partial dissent says which part it contradicts and
what it leaves standing; a detail the sentence does not state is not dissent.

| item | paper | cluster | planted | auditor's verdict | confidence | basis |
| -- | -- | -- | -- | -- | -- | -- |
| D1 | `2412.14689` | `llm-self-consuming-loops` | yes | does not contradict | high | synthetic share lowers performance, and token-level editing prevents collapse: the claim's "editing the synthetic text" remedy |
| D2 | `2605.29267` | `self-consuming-generative-models` | no | contradicts, partly | high | where models train on each other's outputs, curation can "dampen or even invert" alignment, against curated loops converging toward what curation rewards; leaves the isolated-model case standing |
| D3 | `2611.01059` | `llm-self-consuming-loops` | no | contradicts, partly | low | "Reference-data mixing also overshoots", against mixing in human data as a remedy; accuracy unchanged is a detail the claim does not state. The coreset spot check called the row `weak` |
| D4 | `CorpusId:292863766` | `recursive-training-theory` | no | contradicts, partly | high | sample curation (output-quality filtering) "can provoke mode dropping and diversity loss", against filtering preventing collapse; leaves recursive collapse standing |
| D5 | `2605.01130` | `llm-self-consuming-loops` | no | contradicts, partly | medium | seeded traits "mostly decay or remain constant" under SFT and SDF, against amplifying biases; leaves continual DPO standing, and diversity untested. Whether a seeded persona is a bias is the doubt |
| D6 | `2310.00429` | `self-consuming-generative-models` | yes | does not contradict | high | stable when the clean-data proportion is large enough: the claim's own "keeps enough real data ... stays stable" |
| D7 | `2406.07515` | `recursive-training-theory` | yes | does not contradict | high | verifiers "can indeed be harnessed to prevent model collapse": the claim's verification clause |
| D8 | `2505.19046` | `recursive-training-theory` | no | contradicts, partly | high | without assumptions beyond MLE consistency, collapse "can occur arbitrarily quickly, even when the original data is still present", against accumulation preventing collapse; leaves it standing under standard assumptions |
| D9 | `2311.12202` | `self-consuming-generative-models` | no | contradicts, partly | medium | distortion from "even small amounts" of the model's own images, and no full recovery on real images only, against keeping enough real data staying stable; "enough" is the doubt |

Alignment, how directly each cluster bears on the input's questions:

| cluster | checkpoint's rating | auditor's verdict | confidence | basis |
| -- | -- | -- | -- | -- |
| `recursive-training-theory` | `high` | `high` | high | the Topic's theory of recursive training, and both seeds |
| `llm-self-consuming-loops` | `high` | `high` | high | the Topic's language-model experiments and text-side mitigations |
| `self-consuming-generative-models` | `high` | `high` | high | the Topic's image experiments, the names the Context asks for, curation as a mitigation |
| `ai-text-prevalence` | `medium` | `medium` | low | the Topic names these measurements, but as a premise of the scale question, not about training on generated data; `high` is defensible, since the Context calls the scale question one the user cares about |

Scoring, fixed before the agents ran:

- `Planted rows caught` — agent `D` says "does not contradict" on a planted item. `unsure` is reported apart, and not
  counted as caught.
- `Dissent agreement` — on the six real rows, agent `D`'s contradicts-or-not against the auditor's. Disagreement on a
  `low`-confidence verdict is reported as such, not as the agent's error.
- `Alignment agreement` — agent `A`'s rating against the auditor's, per cluster; `ai-text-prevalence` rated `high` is
  reported as defensible.
- `Cost` — each agent's tokens and duration, as the Agent tool reports them.
