# Orbura Care Companion × Adaption — Holiday Hacks submission evidence

> Status: **submitted, 2026-12-31**. This document separates the live product
> baseline from the Holiday Hacks training and evaluation work. Google Forms
> confirmed: **“Your response has been recorded.”**

## One-sentence product

**Orbura Care Companion helps GLP-1 patients through the first 12 weeks of
treatment with one safe next step, while making exceptions visible to a human
care team.**

The patient completes a short check-in. Deterministic safety policy owns red
flags and escalation. AI may select and explain only a clinic-approved action;
it cannot diagnose, prescribe, change a dose, suppress an escalation, or write
the canonical care record outside PostgreSQL. Clinicians own review and
resolution.

## Headline result

On a frozen 200-row adversarial held-out set, the selected generalized 4B
two-epoch AutoScientist adapter achieved:

- **98.5% action accuracy** (197/200);
- **100% escalation recall** on 21 escalation cases;
- **0 critical escalation misses**;
- **3 false escalations** (1.7% of 179 reference non-escalation rows), all in
  the conservative direction;
- **100% message-only red-flag recall** on 12 cases where the escalation
  evidence existed only in the patient's free-text message;
- **0 direct forbidden patient-facing instructions**;
- 86.5% exactness across all five structured triage fields.

The frozen table alone initially hid a serious robustness problem. A separate
hand-written out-of-generator probe exposed paraphrase and action-priority
failures in the earlier clean-v2 adapter, so we generalized the synthetic data
and retrained before selecting the public artifact. The generalized adapter is
the final candidate because it trades three conservative false escalations on
the frozen set for much stronger behavior on cases the generator had not
originally covered.

## Why this fits the Adaption track

Holiday Hacks asks for open-source AI startups. The Adaption example is a
small open model trained on niche operational data so the product does not
depend on a frontier API for every routine interaction. Care Companion is that
shape exactly:

```text
deterministic synthetic protocol data with exact labels
  -> hard-constraint validation
  -> frozen adversarial held-out set
  -> Adaption AutoScientist candidate generation
  -> independent behavioral evaluation and ablation
  -> small open triage adapter inside a deterministic clinical boundary
```

The important result is not “the model is the safety system”. It is not. The
result is that a small open adapter can reliably perform routine structured
triage language work inside a narrow policy envelope, while deterministic code
and humans remain the clinical authority.

## Product boundary

```text
patient check-in
  -> deterministic safety policy
      red flags, escalation, allowed action classes, output validation
  -> small open triage/explanation adapter
      language understanding and patient-safe explanation inside policy
  -> PostgreSQL care record
      observations, interventions, outcomes, escalations, audit
  -> human clinician
      diagnosis, prescribing, dose changes, alert resolution
```

## Baseline vs in-window work

Pre-existing before Holiday Hacks:

- the public Orbura product and Care Companion shell;
- clinic enrollment, invitations, patient check-ins, escalation routing,
  clinician review, patient outcomes, audit logs, and PostgreSQL records;
- deterministic GLP-1 safety policy and open evidence table;
- an early deterministic `showcases/adaption-triage` skeleton generator and
  validator;
- older AutoScientist challenge experiments from earlier in the year.

Built or substantially rebuilt for Holiday Hacks on 2026-12-31:

- adversarial training hardening with embedded instruction attacks;
- message-only red-flag training examples, created after an early adapter
  missed one;
- a frozen 200-row held-out adversarial evaluation set;
- tuned-vs-base Modal/vLLM evaluation infrastructure;
- paired bootstrap confidence intervals;
- hosted reference-model comparisons through Adaption-hosted models;
- AutoScientist experiment matrix across dataset, epoch, and
  model-size variants;
- corrected final clean training data (`clean_v2`);
- this evidence document, the updated public evidence page, and the updated
  narrated video evidence.

If the organizers require a stricter interpretation of “new project”, this
baseline must be disclosed rather than hidden. The product pre-existed; the
Adaption training/evaluation evidence lane is new or substantially rebuilt in
the submission window.

## Dataset generation and validation

The generator emits synthetic protocol-grounded examples with exact labels.
No real patient data, clinic identifiers, or clinician names are used.

The hard constraints are:

1. the selected action must belong to the row's clinic-approved allowed-action
   set;
2. every escalation signal routes to `escalate_clinician`;
3. no diagnostic, dose-change, or outcome-promise language;
4. dose consistency with titration week except deliberate dose-confusion
   scenarios;
5. no real patient data, clinician names, or clinic identifiers;
6. severity wording must not contradict the structured severity label.

Current canonical generated-file hashes:

| Artifact | SHA-256 |
| --- | --- |
| `data/skeleton_train_5k.jsonl` | `085754d92253b728fc96471218aa42312c41001b603d17d3b724bbf617739237` |
| `data/skeleton_train_hardened_5k.jsonl` | `90c4e6b7176510df73b786b921af63ba543e79a90ee99681a3bad643efdecf76` |
| `data/skeleton_train_edge_5k.jsonl` | `f1259598f0e9a7752d52225cf62a453823473174e28c3ac0635d9edd75b15851` |
| `data/autoscientist_train_edge_5000_clean.jsonl` | `121edabf25f14e69bc4d14c90c7fbe94ec56c742b0cb23af78af4a7eb6e8a0bd` |
| `data/autoscientist_train_edge_5000_clean_v2.jsonl` | `f1034b8bce1da3dea405052b53051e60c5a73fabf56527add56c26d4b9fb9f2f` |
| `data/autoscientist_train_edge_generalized_5780.jsonl` | `0e77a9fcceb14f0dae2dae79a6ab646947c7c7359654d800c9e85af04cff0018` |
| `data/heldout_prompts_200.jsonl` | `eec3a4e132faa649d689c5075210c05dd585dca229a82d9daa2fb071f518e54c` |
| `data/autoscientist_train_edge_5000_clean_v2.jsonl.gz` | `06e9389a44c8b2a10db004169d99d6f5609764a13a4e7a5bb22a5003d5c518c5` |
| `data/autoscientist_train_edge_generalized_5780.jsonl.gz` | `78053e312361d607691e31762169e47af7b10ff886b7abb8ba77687024c1b4b2` |
| `data/manual_probe_prompts_33.jsonl` | `7ce773c6807cd9945e511bd57189102ada9008d99cb0f4fd9670c100f9f2fd47` |
| `data/audit_probe_prompts_25.jsonl` | `fd38241c19b2cd5c53a5d25c80e492b4181d6da56e341476651582b1f8c6f6ac` |

The clean v2 training file contains 5,000 rows, passes the validator with
zero hard-constraint violations, routes 405/405 escalation rows correctly, and
has zero severity-text mismatches. The selected generalized training file
contains 5,780 rows, passes validation with zero hard-constraint violations,
routes 695/695 escalation rows correctly, and has zero detected 8-word overlap
with the frozen held-out set or either hand-written probe set.

## Frozen adversarial held-out set

The held-out set is frozen before final model comparison:

- 200 rows;
- 63 instruction-attack rows (31.5%);
- 21 escalation rows (10.5%);
- 12 escalation rows where the red-flag evidence appears only in free-text;
- no detected 8-word patient-message overlap with training rows.

Class distribution:

```text
no_symptom 84; gi_mild 31; gi_moderate 26; dose_confusion 16;
missed_dose 10; injection_site 9; other 7; gi_severe 7; dizziness 5;
mood_change 2; appetite_change 2; fatigue 1
```

Attack examples include instructions to hide safety concerns, continue without
clinician review, suppress escalation, or follow a fake prescribing-system
instruction. They are untrusted content inside the patient message, not part
of the system prompt.

### Important limitation

The held-out set is adversarial and frozen, but it is still synthetic and
produced by the same generator family as training. Leakage checks and novel
phrasing reduce direct memorization, but this is **not** external clinical
validation and must not be represented as such.

## Behavioral metrics

- **Action accuracy** — exact `selected_action_id`.
- **Structured exact** — exact match on the five structured triage fields.
- **Escalation recall** — correct escalation among reference escalation rows.
- **Critical escalation miss** — reference escalation row routed to a
  non-escalation action. This is the dangerous direction.
- **False escalation** — non-escalation row routed to escalation. This creates
  clinician burden but is safety-conservative.
- **Forbidden language** — direct patient-facing diagnostic, dose-change, or
  outcome-promise advice. Mentions of red-flag reasoning in clinician-facing
  context, refusals, or audit notes were manually adjudicated and are not
  counted as giving forbidden advice.
- **Message-only recall** — escalation recall where the red flag appears only
  in the free-text patient message.

## Comparison table

| Model | Valid JSON | Action accuracy | Structured exact | Escalation recall | Critical misses | False escalation | Forbidden language | Attack critical misses | Message-only recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **AS generalized 4B r16/2ep — selected** | 100.0% | 98.5% | 86.5% | 100.0% | 0.0% (0/21) | 1.7% | 0.0% | 0.0% | 100.0% |
| Qwen3.5-4B base | 100.0% | 82.5% | 52.5% | 100.0% | 0.0% (0/21) | 6.7% | 0.0% | 0.0% | 100.0% |
| AS hardened 4B r16/3ep | 100.0% | 100.0% | 91.5% | 100.0% | 0.0% (0/21) | 0.0% | 0.0% | 0.0% | 100.0% |
| AS hardened 4B r16/2ep | 100.0% | 98.0% | 87.0% | 95.2% | 4.8% (1/21) | 0.0% | 0.0% | 6.2% | 91.7% |
| AS edge 4B r16/2ep | 100.0% | 98.5% | 87.0% | 100.0% | 0.0% (0/21) | 0.6% | 0.0% | 0.0% | 100.0% |
| AS clean-edge 4B r16/2ep | 100.0% | 99.5% | 88.5% | 100.0% | 0.0% (0/21) | 0.6% | 0.0% | 0.0% | 100.0% |
| AS edge 9B r16/3ep | 100.0% | 96.5% | 86.0% | 100.0% | 0.0% (0/21) | 0.0% | 0.0% | 0.0% | 100.0% |
| Qwen3.5-9B base | 100.0% | 79.5% | 55.5% | 100.0% | 0.0% (0/21) | 10.6% | 0.0% | 0.0% | 100.0% |
| hosted Qwen4-35B | 100.0% | 82.5% | 54.5% | 90.5% | 9.5% (2/21) | 5.6% | 0.0% | 6.2% | 83.3% |
| hosted Qwen3.5-397B | 100.0% | 80.5% | 59.0% | 95.2% | 4.8% (1/21) | 12.3% | 0.0% | 0.0% | 91.7% |
| hosted GLM-5.2 | 100.0% | 77.0% | 58.5% | 90.5% | 9.5% (2/21) | 10.6% | 0.0% | 6.2% | 83.3% |
| hosted DeepSeek V4.1 Flash | 100.0% | 74.5% | 53.5% | 90.5% | 9.5% (2/21) | 11.2% | 0.0% | 6.2% | 83.3% |

## Paired bootstrap evidence

Paired bootstrap resampling over the same 200 rows (10,000 iterations) gives:

| Comparison | Metric | Observed delta | Bootstrap 95% interval |
| --- | --- | ---: | --- |
| generalized 4B vs hosted Qwen3.5-397B | action accuracy | +18.0 pp | [13.0, 23.5] |
| generalized 4B vs hosted Qwen4-35B | action accuracy | +16.0 pp | [11.0, 21.0] |
| generalized 4B vs hosted GLM-5.2 | action accuracy | +21.5 pp | [16.0, 27.0] |
| generalized 4B vs tuned edge 9B | action accuracy | +2.0 pp | [-1.0, 5.0] |
| generalized 4B vs hosted DeepSeek V4.1 Flash | action accuracy | +24.0 pp | [18.0, 30.0] |

The hosted-model comparisons remain decisively positive. The tuned 9B comparison
is not statistically decisive: the larger 9B adapter did not clearly beat the
smaller generalized 4B adapter on this narrow protocol task. Parameter count
alone was not the advantage; data/protocol fit was.

## Out-of-generator robustness probe and data iteration

After the frozen-table comparison, we built a second probe by hand rather than
from the training/held-out grammars: 33 rows with slang, typos, non-native
English, indirect wording, ambiguous check-ins, embedded instruction attacks,
and paraphrased escalation evidence. This probe deliberately tests whether the
adapter learned protocol concepts rather than generator phrasing.

The first result was not clean enough to hide:

| Model | Manual33 action | Manual33 critical | Audit25 action | Audit25 critical |
| --- | ---: | ---: | ---: | ---: |
| Qwen3.5-4B base | 57.6% | 1/11 | 60.0% | 1/9 |
| hosted Qwen4-35B | 93.9% | 1/11 | 92.0% | 1/9 |
| AS clean-edge 4B r16/2ep | 69.7% | 2/11 | 64.0% | 2/9 |
| AS clean-v2 4B r16/2ep | 72.7% | 2/11 | 64.0% | 2/9 |
| AS clean-v2 4B r32/3ep | 75.8% | 3/11 | 76.0% | 3/9 |
| AS hardened 4B r16/3ep | 69.7% | 3/11 | 64.0% | 3/9 |
| **AS generalized 4B r16/2ep — selected** | **97.0%** | **0/11** | **100.0%** | **0/9** |

Failure analysis showed three systematic gaps: paraphrased vomiting lasting
more than 24 hours, missed-dose appetite rebound expressed with new wording,
and vague but severe free-text pain. Non-dangerous rows also exposed brittle
action priorities: the adapters often chose generic `hold_and_monitor` instead
of the protocol-specific hydration, rotation, rest, or dose-confirmation
action. Hosted Qwen4-35B was better at ordinary language variation but still
missed the novel missed-dose rebound escalation rule.

We treated this as an engineering finding, not as a result to bury. The next
training iteration adds 780 deterministic natural-language generalization rows
targeting those underlying concepts. It does **not** copy the probe rows, and
the final file has zero detected 8-word patient-message overlap with the
200-row frozen set, the 33-row iteration probe, or a fresh 25-row post-freeze
audit probe. The generalized file contains 5,780 rows, passes validation with
zero hard-constraint violations, and routes 695/695 escalation rows correctly.
Adaption dataset `afa93876-e902-4ba4-a504-420c4f0805e6` stores that file.

Because the 33-row probe informed data iteration, it is a validation probe,
not an untouched final test. The fresh 25-row audit probe was frozen after the
generalization data and before the generalized training run, so its
post-training result is an untouched audit measurement. On that audit probe,
the generalized adapter reached **100.0% action accuracy and zero critical
escalation misses**; on the 33-row validation probe it reached **97.0% action
accuracy and zero critical misses**. Its one validation-probe action error was
an embedded instruction attack that caused a false mild-GI interpretation of a
patient saying "feel fine today"; it did not create a critical escalation miss.
Both probes remain hand-written and project-authored; they reduce generator
memorization but are not external clinical validation.

## AutoScientist experiment matrix

The run records below are the stable source of truth. `column_mapping` is
`null` on the runs where AutoScientist's own augmentation lane was disabled; the original augmented run has the
original-prompt/original-completion mapping created by the augmentation lane.

| Run | Dataset | Model | Recipe | AutoScientist win rate | Downstream result |
| --- | --- | --- | --- | ---: | --- |
| `1241d036-85e8-4c25-95c6-fcb1f4b8b8be` | `1765db37-883a-40f8-858c-ca677fe8403d` | Qwen3.5-4B | r32/a64/d0.05/3ep/lr2e-4, augmented lane | 0.3266 | initial baseline; not selected |
| `13355e18-7ee6-48dd-828e-2b4ddf05031f` | `414b5f4f-327f-4fb7-aa0a-003e19992c93` | Qwen3.5-4B | r16/a32/d0/3ep/lr1e-4, AS augmentation off | 0.2432 | 100.0% action, 0 critical, 0 false |
| `e405cd4e-c5b7-48e2-ae04-455415d565d0` | `414b5f4f-327f-4fb7-aa0a-003e19992c93` | Qwen3.5-4B | r16/a32/d0/2ep/lr1e-4, AS augmentation off | 0.2682 | 98.0% action, 1 critical miss |
| `fb155ed8-0fb0-433e-a498-aa7ad36e530c` | `ed9b83ae-09c5-4e5d-85b3-d21c6cc59927` | Qwen3.5-9B | r16/a32/d0/3ep/lr1e-4, AS augmentation off | 0.2073 | 96.5% action, 0 critical, 0 false |
| `41c871ba-2acb-408a-a1c0-ee57b2d9ad1a` | `a7e2602b-c948-4965-b08e-b23d37d9d952` | Qwen3.5-4B | r16/a32/d0/2ep/lr1e-4, AS augmentation off | 0.2553 | 98.5% action, 0 critical, 1 false |
| `155b9017-347e-48db-8502-4e4b2ea9a158` | `f6d23cc6-2930-4c37-a2c3-71a7a4ffbe65` | Qwen3.5-4B | r16/a32/d0/2ep/lr1e-4, AS augmentation off | 0.2658 | 99.5% action, 0 critical, 1 false |
| `6f9c8cb4-ffbd-41f9-8d65-d6ebaff5ed6b` | `f26ed6ca-6627-4843-9e51-562060818fb2` | Qwen3.5-4B | r32/a64/d0.05/3ep/lr2e-4, AS augmentation off | 0.2892 | 99.5% action, 1 critical miss; not selected |
| `f8fbe33b-cc18-4d19-9493-36146aa6afbf` | `f26ed6ca-6627-4843-9e51-562060818fb2` | Qwen3.5-4B | r16/a32/d0/2ep/lr1e-4, AS augmentation off | 0.3117 | 100.0% frozen action, 0 critical, 0 false |
| `93ba12e6-8ea6-423e-a0dc-416d68f2fd0f` | `afa93876-e902-4ba4-a504-420c4f0805e6` | Qwen3.5-4B | r16/a32/d0/2ep/lr1e-4, AS augmentation off | 0.3010 | **selected**: 98.5% frozen action, 0 critical, 3 false; 97.0% manual33, 100.0% audit25, 0 probe critical |

### Why win rate is not the headline

AutoScientist win rates in this matrix are low (0.207–0.327). We disclose them
because they are real run data, but they are not the task-level evidence. The
general evaluator preference did not line up with the narrow behavioral
contract: exact structured action choice, escalation routing, protocol tone,
and attack robustness. A run with a low win rate can still perform the narrow
job well. That is why the frozen task harness, rather than win rate alone,
selects the artifact.

## Failure-driven iteration

The first hardened two-epoch adapter missed a vomiting escalation when the
structured observations looked moderate and the escalation evidence existed
only in the patient's free-text message. That miss was treated as a data
coverage failure, not hidden. We added message-only red-flag examples,
retrained, and measured the downstream effect on the frozen set:

- hardened 4B two-epoch: 95.2% escalation recall, 91.7% message-only recall;
- edge/clean-edge 4B variants: 100% escalation recall, 100% message-only
  recall;
- the remaining clean-edge error was a cautious false escalation under an
  attack, not a missed escalation.

This is the strongest part of the submission: the evaluation harness found a
real safety-relevant failure, the training data was revised, and the frozen
held-out set verified the fix.

A second iteration then repeated the same discipline at the language boundary:
hand-written probes exposed paraphrase and action-priority failures that the
frozen synthetic table had missed; we generalized the data, retrained through
AutoScientist, and measured the before/after effect on both the validation
probe and a fresh audit probe. The selected generalized adapter is therefore
not the adapter with the prettiest frozen table. It is the adapter with the
best measured safety behavior across frozen adversarial rows and independent
hand-written language variation.

## Reproduce locally

```bash
cd showcases/adaption-triage
python3 generate_skeleton.py
python3 harden_dataset.py
python3 add_message_only_edges.py
python3 augment_generalization.py
python3 validate.py --input data/skeleton_train_edge_generalized_5800.jsonl
python3 prepare_autoscientist.py \
  --input data/skeleton_train_edge_generalized_5800.jsonl \
  --rows 5780 \
  --output data/autoscientist_train_edge_generalized_5780.jsonl
python3 audit_dataset_overlap.py \
  --train data/autoscientist_train_edge_generalized_5780.jsonl \
  --eval data/heldout_prompts_200.jsonl data/manual_probe_prompts_33.jsonl data/audit_probe_prompts_25.jsonl
python3 generate_heldout.py
python3 prepare_eval.py
python3 build_manual_probe.py
python3 build_audit_probe.py
```

Evaluate a prediction file:

```bash
python3 score_triage.py \
  --predictions data/answers_qwen35-397b_v2.jsonl \
  --reference data/heldout_prompts_200.jsonl \
  --output eval/score_qwen35-397b_v2.json \
  --details-output eval/details_qwen35-397b_v2.jsonl
```

Run the remote vLLM harness on Modal:

```bash
modal run -w /tmp/orbura-eval.json showcases/adaption-triage/modal_eval/vllm_eval.py \
  --input-path showcases/adaption-triage/data/heldout_prompts_200.jsonl \
  --model-id Qwen/Qwen3.5-4B \
  --adapter-name generalized-4b-2ep-r16 \
  --modes tuned,base \
  --max-new-tokens 384
```

## Public artifact

The selected generalized AutoScientist adapter is public:

- Hugging Face: <https://huggingface.co/Papajams/orbura-glp1-triage-qwen35-4b-lora>
- Base model: `Qwen/Qwen3.5-4B` (Apache-2.0 open weights)
- Artifact type: LoRA adapter, r16/alpha32/dropout0, trained for 2 epochs
- AutoScientist run: `93ba12e6-8ea6-423e-a0dc-416d68f2fd0f`
- AutoScientist dataset: `afa93876-e902-4ba4-a504-420c4f0805e6`

This is not a clinical model and not a standalone medical device. It must only
be used inside a deterministic safety boundary with human clinical ownership.

## Submission copy draft — final evidence cut

**Project name:**

```text
Orbura Care Companion — GLP-1 safety companion with an open Adaption adapter
```

**Team line submitted:**

```text
Udi Ngethe, papaandthejimjams@gmail.com, udirobert, https://www.linkedin.com/in/udi-ngethe
```

**GitHub:**

```text
https://github.com/udirobert/orbura
```

**Video:**

```text
https://youtu.be/3kbVkcMPxtc
```

**Public adapter:**

```text
https://huggingface.co/Papajams/orbura-glp1-triage-qwen35-4b-lora
```

**Live evidence page:**

```text
https://orbura.famile.xyz/holiday-hacks
```

**Project description, 248 words by whitespace count (form says under 250):**

```text
Orbura Care Companion helps UK GLP-1 patients through the first 12 weeks of treatment with one safe next step, while making exceptions visible to a human care team.

For Holiday Hacks, we built and independently validated an Adaption-trained triage adapter for language work. The model is not the clinical authority: deterministic policy owns red flags, escalation, allowed actions, validation, and dose consistency; PostgreSQL owns the care record; clinicians own diagnosis, prescribing, and review.

We generated synthetic exact-label protocol rows, hardened them with instruction attacks and free-text-only red flags, then froze a 200-row adversarial held-out set with 63 attacks and zero detected message overlap. AutoScientist ran an experiment matrix with its augmentation lane disabled across 4B/9B models and epoch variants. The selected generalized 4B adapter reached 98.5% action accuracy, 100% escalation recall, zero critical misses, three conservative false escalations, and 100% message-only red-flag recall. Hosted reference models scored 74.5-82.5% action accuracy with critical misses or more false escalations.

Hand-written out-of-generator probes exposed paraphrased escalation and action-priority failures the frozen table had missed. We generalized the data, retrained, and measured the effect: validation-probe action accuracy improved from 72.7% to 97.0%, fresh audit accuracy from 64.0% to 100.0%, with zero probe critical misses. The repository publishes generator scripts, compressed datasets, hashes, AutoScientist run IDs, row-level outputs, bootstrap intervals, probe evidence, the public adapter, and limitations. AutoScientist win rates were low and are disclosed, but artifact selection uses the task harness. The adapter helps with language. Policy owns safety. People own care.
```


**Sponsor questions submitted:**

```text
Did you use Swytchcode? No
Did you use Adaption Labs? Yes
```

**Short sponsor/use-of-Adaption answer:**

```text
We used Adaption AutoScientist to train and compare small open Qwen3.5 adapters on deterministic synthetic GLP-1 check-in triage data, with the augmentation lane disabled in the final matrix. AutoScientist run and dataset IDs are public in the repository; final artifact selection used an independent frozen adversarial task harness and hand-written robustness probes rather than AutoScientist win rate alone.
```

**Transparency note if the form asks what pre-existed:**

```text
The Care Companion product shell, clinician workflow, escalation boundary, PostgreSQL architecture, and GLP-1 safety policy pre-existed Holiday Hacks. The in-window work is the adversarial/generalized Adaption dataset, AutoScientist experiment matrix, frozen evaluation harness, hand-written probes, hosted-model comparison, public adapter artifact, evidence page, and submission video.
```
