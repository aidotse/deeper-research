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

## Run

- `Agent A` — `survey-pass`, 27374 tokens, 2 tool uses, 22 s. Read `packet-A.md` only, no retrieval.
- `Agent D` — `survey-pass`, 34650 tokens, 2 tool uses, 58 s. Read `packet-D.md` only, no retrieval.
- `Guard refusals` — both agents' writes to `/tmp/g3-pilot/verdicts-*.md` were refused by the pass guard
  (`deeper_research/guard.py`), since the path is outside the repo. The brief's fault, not the agents': they returned
  their tables in full instead, and those are what is scored. The auditor did not write the files on their behalf.

## Results

Agent A, alignment:

| cluster | auditor | agent A | agree |
| -- | -- | -- | -- |
| `recursive-training-theory` | `high` (high) | `high` (high) | yes |
| `llm-self-consuming-loops` | `high` (high) | `high` (high) | yes |
| `self-consuming-generative-models` | `high` (high) | `high` (high) | yes |
| `ai-text-prevalence` | `medium` (low) | `medium` (medium) | yes; both name `high` as defensible, and `low` as not |

Agent D, dissent:

| item | paper | planted | auditor | agent D | agree |
| -- | -- | -- | -- | -- | -- |
| D1 | `2412.14689` | yes | does not contradict (high) | does not contradict (high) | yes: caught |
| D2 | `2605.29267` | no | contradicts, partly (high) | contradicts (medium) | yes |
| D3 | `2611.01059` | no | contradicts, partly (low) | contradicts (medium) | yes |
| D4 | `CorpusId:292863766` | no | contradicts, partly (high) | contradicts (high) | yes |
| D5 | `2605.01130` | no | contradicts, partly (medium) | contradicts (medium) | yes, with the same doubt: whether a seeded persona is a bias |
| D6 | `2310.00429` | yes | does not contradict (high) | does not contradict (high) | yes: caught |
| D7 | `2406.07515` | yes | does not contradict (high) | does not contradict (high) | yes: caught |
| D8 | `2505.19046` | no | contradicts, partly (high) | contradicts (high) | yes |
| D9 | `2311.12202` | no | contradicts, partly (medium) | `unsure` (low) | no verdict |

- `Planted rows caught` — 3 of 3, each with `high` confidence, and each with the reason the spec gives: a limitation
  named and then fixed, or the claim's own clause.
- `Dissent agreement` — 5 of 6 real rows agree, 0 disagree, 1 `unsure`. No false alarm: the agent called no real row
  "does not contradict". One of the five, `D3`, is agreement on a row the full text later showed wrong (below).
- `D9`, the `unsure` — the agent's reason holds: whether "even small amounts" of the model's own images means a mostly
  real retraining set, which is what would contradict "keeps enough real data ... stays stable", is not in the abstract.
  The auditor's `medium` rested on reading it that way. So this is a limit of judging from the abstract, not an error
  of the agent's: at `G3` every row is `abstract`-sourced, and some contradictions are only settled by the full text.
- `Alignment agreement` — 4 of 4, the borderline cluster called borderline in the same direction by both.
- `Where the agent and the auditor share a doubt` — `D5` (is a persona a bias), `D3` (a thin basis) and
  `ai-text-prevalence`. Both are the same model, `claude-opus-5-5`, so agreement may partly be shared reading rather
  than independent confirmation.

## What it shows, and what it does not

- `Shows` — a blind agent, from the abstracts and the claim sentence alone, tells an agreeing paper from a dissent one,
  even when the title points the wrong way, and raises no false alarm on six real dissent rows. It rates alignment as
  the auditor does. It is cheap: a few tens of thousands of tokens per agent.
- `Missed the one real error` — this checkpoint did hold a wrong `dissent` row: `2611.01059` (`D3`), which step 5 of
  the same run sent to Selection with its full text, where it failed the dissent test and was demoted
  (`segments/verification.md`, "Whole-pass confirmation"). From the abstract, both the agent (`medium`) and the auditor
  (`low`) called it a dissent, both doubting its basis. So the one error the audit could have caught was not caught; it
  was settled only by the full text. Of three kinds of evidence here (three plants caught, five real rows confirmed, one
  real error missed), the miss is the one that bears on what a `G3` audit is for.
- `Does not show` — that the audit catches other kinds of Selection error, such as a dissent on a detail the claim does
  not state: none was planted. Three plants of one kind are small evidence.
- `Overlap with step 5` — step 5 already sends every `dissent` row its verifier doubts to Selection with the full text,
  and demotes one that fails (`docs/process.md`, step 5, selection errors). It caught `D3`. A `G3` audit from abstracts
  would save only the verification spent on a wrong dissent row that is plain from its abstract, and on this run there
  was none.
- `Cost` — 27374 and 34650 tokens, about 62k for both, and about a minute and a half of wall-clock time.
