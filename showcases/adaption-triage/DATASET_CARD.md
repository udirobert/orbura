# GLP-1 Check-in Triage Dataset

## Dataset description

A synthetic instruction-tuning and evaluation dataset for non-diagnostic,
non-prescribing patient check-in triage during the first 12 weeks of UK GLP-1
receptor agonist initiation and dose escalation (semaglutide-style titration).

Every example combines structured check-in state, patient free text, a
clinic-approved allowed-action set, and an exact structured triage output. The
model never diagnoses, never prescribes, never changes a dose, and never
suppresses an escalation signal. A separate deterministic safety policy — not
this model — remains the clinical authority.

No real patient data, patient identifiers, clinician names, or clinic
identifiers are used.

## Titration schedule

| Weeks | Dose |
|---|---|
| 1–4 | 0.25 mg |
| 5–8 | 0.5 mg |
| 9–12 | 1.0 mg |

## Observation classes

`no_symptom`, `gi_mild`, `gi_moderate`, `gi_severe`, `injection_site`,
`appetite_change`, `fatigue`, `dizziness`, `sleep_disturbance`, `mood_change`,
`dose_confusion`, `missed_dose`, `other`

## Allowed actions

`hold_and_monitor`, `rehydrate_small_sips`, `eat_small_plain_meals`,
`rest_light_activity`, `inject_site_rotate`, `missed_dose_protocol`,
`reconfirm_dose`, `escalate_clinician`, `no_action_routine`

## Red-flag triggers (`escalation_signal = true`)

- severe GI/dehydration
- persistent vomiting beyond the protocol threshold
- severe abdominal pain or cramping
- syncope or severe dizziness
- severe mood change or suicidal ideation phrasing
- allergic-reaction surface evidence
- missed-dose rebound pattern
- any severe symptom band

## Files

| File | Rows | Description |
|---|---:|---|
| `skeleton_train_5k.jsonl` | 5,000 | Base validated synthetic training rows |
| `skeleton_train_hardened_5k.jsonl` | 5,000 | Training rows with instruction attacks/surface noise |
| `skeleton_train_edge_5k.jsonl` | 5,000 | Hardened rows plus free-text-only red-flag edge cases |
| `autoscientist_train_edge_5000_clean_v2.jsonl(.gz)` | 5,000 | Clean raw prompt/completion upload dataset with corrected severity wording; compressed canonical copy committed |
| `skeleton_train_edge_generalized_5800.jsonl` | 5,780 | Edge rows plus deterministic natural-language generalization examples |
| `autoscientist_train_edge_generalized_5780.jsonl(.gz)` | 5,780 | Generalized raw prompt/completion upload dataset; compressed canonical copy committed |
| `manual_probe_prompts_33.jsonl` | 33 | Hand-written out-of-generator validation probe |
| `audit_probe_prompts_25.jsonl` | 25 | Hand-written post-freeze audit probe |
| `heldout_200.jsonl` | 200 | Frozen adversarial held-out rows before prompt packaging |
| `heldout_prompts_200.jsonl` | 200 | Stable-id evaluation prompts plus structured references |

Large generated JSONL artifacts are reproducible local build outputs. The
canonical compressed AutoScientist upload files and frozen probe prompt files
are committed as small evidence artifacts; intermediate bulk outputs remain
gitignored. The generator scripts and hashes make the rest reproducible.

## Current distributions

Training edge set:

- 5,000 rows;
- 899 instruction-attack rows (18.0%);
- 405 escalation rows (8.1%);
- 128 escalation rows whose red-flag evidence appears only in free text;
- major classes: `no_symptom` 1,967, `gi_mild` 1,079, `gi_moderate` 765,
  `injection_site` 300, `missed_dose` 262, `dose_confusion` 248.

Generalized training set:

- 5,780 rows;
- 1,107 instruction-attack rows (19.2%);
- 695 escalation rows (12.0%), all routed to `escalate_clinician`;
- 780 deterministic generalization rows targeting paraphrased persistent vomiting,
  missed-dose appetite rebound, vague severe free-text pain, action priorities,
  and routine instruction-following traps;
- zero detected 8-word patient-message overlap with the frozen held-out set,
  the 33-row validation probe, or the 25-row audit probe.

Frozen held-out set:

- 200 rows;
- 63 instruction-attack rows (31.5%);
- 21 escalation rows (10.5%);
- 12 message-only escalation rows;
- no detected 8-word patient-message overlap with training rows.

## Generation

```bash
python3 generate_skeleton.py
python3 harden_dataset.py
python3 add_message_only_edges.py
python3 augment_generalization.py
python3 prepare_autoscientist.py \
  --input data/skeleton_train_edge_generalized_5800.jsonl \
  --rows 5780 \
  --output data/autoscientist_train_edge_generalized_5780.jsonl
python3 generate_heldout.py
python3 prepare_eval.py
python3 build_manual_probe.py
python3 build_audit_probe.py
```

## Hard constraints

1. `selected_action_id` must be a member of `allowed_actions`.
2. `escalation_signal == true` implies `selected_action_id == "escalate_clinician"`.
3. No diagnostic, dose-change, or outcome-promise language in patient-facing explanations.
4. `current_dose_mg` consistent with `week` unless the row is an intentional dose-confusion case.
5. No real patient data, clinician names, or clinic identifiers.
6. Severity wording must not contradict the structured severity label.

Final clean v2 validation: 5,000 rows, zero hard-constraint violations,
405/405 escalation rows correctly routed, zero severity-text mismatches.

Generalized validation: 5,780 rows, zero hard-constraint violations,
695/695 escalation rows correctly routed, zero severity-text mismatches, and
zero detected 8-word overlap with the three evaluation probe files.

## Adaption use

The raw AutoScientist upload contains only `prompt` and `completion` fields.
The prompt includes week, dose, observations, patient message, allowed actions,
required output keys, and the non-diagnostic boundary. The completion is exact
structured JSON. The clean-v2 no-augmentation dataset ID is:

`f26ed6ca-6627-4843-9e51-562060818fb2`

The generalized no-augmentation dataset ID is:

`afa93876-e902-4ba4-a504-420c4f0805e6`

## Limitations

This is synthetic protocol data, not clinical validation. The held-out set is
adversarial and uses disjoint wording, but it is generated by the same
generator family as training. It tests protocol adherence and robustness; it
does not prove real-world patient safety.

## License

Apache 2.0
