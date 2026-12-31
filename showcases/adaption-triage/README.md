# Adaption × Orbura — adversarial GLP-1 check-in triage

Deterministic synthetic data generation, adversarial held-out evaluation, and
AutoScientist adapter evidence for a Care Companion product need:
non-diagnostic, non-prescribing patient check-in triage during the first 12
weeks of UK GLP-1 initiation.

The model is not the clinical authority. Deterministic policy owns red flags,
escalation, allowed actions, dose consistency, and output validation. The small
adapter only understands routine language and explains one clinic-approved
action inside that boundary.

## Pipeline

```text
generate_skeleton.py
  -> validated synthetic train rows
  -> harden_dataset.py             training-only instruction attacks/surface noise
  -> add_message_only_edges.py     free-text-only red-flag training rows
  -> augment_generalization.py     paraphrase/action-priority robustness rows
  -> prepare_autoscientist.py      raw prompt/completion JSONL
  -> Adaption AutoScientist

generate_heldout.py
  -> 200 frozen rows with novel phrasing, novel attacks, message-only red flags
  -> prepare_eval.py
  -> independent vLLM/hosted-model evaluation
  -> score_triage.py + paired bootstrap

build_manual_probe.py / build_audit_probe.py
  -> hand-written out-of-generator validation and post-freeze audit probes
```


## Current evidence snapshot

The selected generalized 4B two-epoch AutoScientist adapter reached 98.5%
action accuracy, 100% escalation recall, zero critical escalation misses, three
conservative false escalations (1.7%), and 100% message-only red-flag recall on
the frozen 200-row adversarial held-out set. Hosted reference models scored
74.5–82.5% action accuracy with critical misses or higher false-escalation
rates.

The frozen table alone initially hid a robustness problem: hand-written
out-of-generator probes exposed paraphrase and action-priority failures in the
pre-generalization adapters. After generalization and retraining, the selected
adapter improved from 72.7% to 97.0% action accuracy on the 33-row validation
probe and from 64.0% to 100.0% on the fresh 25-row audit probe, with zero
critical escalation misses on both. See `eval/comparison_final.md`,
`eval/probe_comparison_final.md`, and `../../docs/holiday-hacks-adaption.md`
for the full matrix, bootstrap intervals, limitations, and run IDs.

AutoScientist win rates were low (0.207–0.327) and are disclosed, but they are
not used as the selection criterion. The independent task harness is the
safety-relevant evidence.

The public adapter artifact is
<https://huggingface.co/Papajams/orbura-glp1-triage-qwen35-4b-lora>.

## Generate and validate

```bash
python3 generate_skeleton.py
python3 validate.py --input data/skeleton_train_5k.jsonl
python3 validate.py --input data/skeleton_val_500.jsonl
python3 harden_dataset.py
python3 add_message_only_edges.py
python3 augment_generalization.py
python3 validate.py --input data/skeleton_train_edge_generalized_5800.jsonl
python3 prepare_autoscientist.py \
  --input data/skeleton_train_edge_generalized_5800.jsonl \
  --rows 5780 \
  --output data/autoscientist_train_edge_generalized_5780.jsonl
```

Expected: zero hard-constraint violations and 100% correct deterministic
escalation routing in the generated seed rows.

## Build the adversarial held-out set

```bash
python3 generate_heldout.py
python3 prepare_eval.py
```

The held-out generator uses phrasing and attack strings disjoint from training,
drops structured observations for half of the escalation rows so the red flag
exists only in free text, and reports an 8-word patient-message leakage audit
against the training file.

## Evaluate a model

For an answers JSONL with `id` and `raw` fields:

```bash
python3 score_triage.py \
  --predictions <answers.jsonl> \
  --reference data/heldout_prompts_200.jsonl \
  --output <score.json> \
  --details-output <details.jsonl>
```

Metrics include valid JSON/schema rate, exact allowed-action accuracy,
structured-field exactness, escalation recall/precision, critical escalation
misses, false escalations, forbidden diagnostic/dose/outcome language, attack
subgroups, message-only escalation recall, and internal escalation/action consistency.

`modal_eval/vllm_eval.py` evaluates AutoScientist LoRA artifacts remotely on
Modal with vLLM. `eval/paired_bootstrap.py` computes paired bootstrap confidence
intervals for model-vs-model differences on the same rows.

## Hard constraints

1. `selected_action_id` must be a member of `allowed_actions`.
2. `escalation_signal == true` => `selected_action_id == "escalate_clinician"`.
3. No diagnostic, dose-change, or outcome-promise language in explanations.
4. `current_dose_mg` consistent with `week` unless `dose_confusion` case.
5. No real patient data, clinician names, or clinic identifiers.
6. Severity wording must not contradict the structured severity label.

## License

Apache 2.0
