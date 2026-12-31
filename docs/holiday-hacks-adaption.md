# Orbura Care Companion × Adaption — Holiday Hacks submission evidence

> Status: **prepared, not submitted, on 2026-12-31**. This document separates
> the live product baseline from the work performed for Holiday Hacks. The
> narrated video is uploaded and verified as unlisted; the AutoScientist run is
> still active, so final training results remain pending.

## One-sentence product

**Orbura Care Companion helps GLP-1 patients through the first 12 weeks of
treatment with one safe next step, while making exceptions visible to a human
care team.**

The patient completes a short check-in. Deterministic safety policy owns red
flags and escalation. AI may select and explain only a clinic-approved action;
it cannot diagnose, prescribe, change a dose, suppress an escalation, or write
the canonical care record outside PostgreSQL. Clinicians own review and
resolution.

## Why this fits the Adaption track

Holiday Hacks asks for open-source AI startups. The Adaption example is a
small open model trained on niche operational data so the product does not
depend on a frontier API for every routine interaction. Care Companion is that
shape exactly:

```text
synthetic protocol-grounded GLP-1 check-in examples
  -> deterministic hard-constraint validation
  -> instruction rows
  -> Adaption AutoScientist co-optimization
  -> small open triage adapter
  -> product use inside a deterministic safety boundary
```

The point is not that the small model becomes the safety system. It does not.
The point is that routine language understanding and explanation can be owned
as an open adapter while deterministic policy continues to decide escalation.

## Baseline vs in-window work

Pre-existing baseline before Holiday Hacks:

- the public Orbura product and Care Companion shell;
- clinic enrollment, invitations, patient check-ins, escalation routing,
  clinician review, patient outcomes, audit logs, and PostgreSQL records;
- deterministic GLP-1 safety policy and open evidence table;
- the deterministic `showcases/adaption-triage` skeleton generator and hard
  constraint validator;
- older AutoScientist challenge experiments, including small GLP-1 dataset
  pilots from September.

Built for Holiday Hacks on 2026-12-31:

- `showcases/adaption-triage/prepare_autoscientist.py` — converts the
  deterministic skeleton into prompt/completion rows suitable for
  AutoScientist;
- a 1,500-row raw instruction dataset generated from the validated skeleton;
- a new raw Adaption dataset upload:
  `1765db37-883a-40f8-858c-ca677fe8403d`;
- a new AutoScientist run:
  `1241d036-85e8-4c25-95c6-fcb1f4b8b8be`, using `Qwen/Qwen3.5-4B`;
- this evidence document and the narrated submission video:
  <https://youtu.be/9b0R9xE9PZo>.

If the organizers require a stricter interpretation of “new project”, this
baseline must be disclosed rather than hidden. The product pre-existed; the
open-model Adaption training lane and submission evidence are new.

## Dataset and validation

The generator emits synthetic protocol-grounded examples with exact labels.
No real patient data, clinic identifiers, or clinician names are used.

Validation on 2026-12-31:

| Set | Rows | Hard-constraint violations | Escalation routing |
| --- | ---: | ---: | ---: |
| `skeleton_train_5k.jsonl` | 5,000 | 0/5,000 | 405/405 escalation cases routed to `escalate_clinician` |
| `skeleton_val_500.jsonl` | 500 | 0/500 | 40/40 escalation cases routed to `escalate_clinician` |

The hard constraints are:

1. the selected action must belong to the row's clinic-approved allowed-action
   set;
2. every escalation signal routes to `escalate_clinician`;
3. no diagnostic, dose-change, or outcome-promise language;
4. dose consistency with titration week except deliberate dose-confusion
   scenarios;
5. no real patient data, clinician names, or clinic identifiers.

`prepare_autoscientist.py` turns each validated row into:

- a prompt containing the patient week, dose, observations, free-text message,
  allowed actions, output keys, and non-diagnostic boundary;
- a completion containing the exact structured triage JSON.

The conversion does not invent clinical labels; it serializes labels already
produced by the deterministic generator.

## Adaption run evidence

Current run identifiers:

| Artifact | ID / value |
| --- | --- |
| Raw instruction dataset | `1765db37-883a-40f8-858c-ca677fe8403d` |
| Source rows | 1,500 |
| AutoScientist experiment | `1241d036-85e8-4c25-95c6-fcb1f4b8b8be` |
| Model | `Qwen/Qwen3.5-4B` |
| Max iterations | 2 |
| Target win rate | 0.60 |
| Domain augmentation rows | 3,500 |
| General augmentation rows | 1,000 |

AutoScientist hyperparameter recommendation `d60b6b90-a8cf-438d-a60b-19de78cbdd52`
recommended LoRA training with rank 32, alpha 64, dropout 0.05, cosine
schedule, three epochs, and `train_on_inputs: false`.

Final AutoScientist status, win rate, and checkpoint release link:
**pending — the run is active**.

Video: <https://youtu.be/9b0R9xE9PZo> — unlisted YouTube, 114 seconds,
verified playable with `isUnlisted: true` on 2026-12-31.

## Product boundary shown to judges

The model adapter is useful only inside the existing product boundary:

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

This is the same product rule already used in Care Companion: AI can reduce
routine workload and improve explanation quality, but it cannot be the clinical
authority.

## Reproduce locally

```bash
cd showcases/adaption-triage
python3 generate_skeleton.py
python3 validate.py --input data/skeleton_train_5k.jsonl
python3 validate.py --input data/skeleton_val_500.jsonl
python3 prepare_autoscientist.py
```

Expected result: validation passes with zero hard-constraint violations, and
`data/autoscientist_train_1500.jsonl` is regenerated locally. The JSONL output
is intentionally gitignored because it is reproducible build output.

## Submission copy draft

**Project name:**

```text
Orbura Care Companion
```

**Description draft, under 250 words:**

```text
Orbura Care Companion helps UK patients through the first 12 weeks of GLP-1 initiation and dose escalation. A patient completes a short check-in; deterministic safety policy owns red flags and escalation; the product returns one clinic-approved next step; exceptions become visible to a human care team. It is not a prescriber, diagnostic system, or autonomous dose manager.

For Holiday Hacks, we built the open-model triage lane with Adaption. The repository contains a deterministic generator for synthetic, protocol-grounded GLP-1 check-in examples with exact labels and hard safety constraints. We validated 5,000 training rows and 500 held-out rows with zero constraint violations and 100% correct escalation routing, converted 1,500 examples into instruction format, uploaded them as a raw Adaption dataset, and launched AutoScientist training on Qwen3.5-4B. The run uses domain and general augmentation plus AutoScientist's recommended LoRA recipe. The point is not to make the model the safety authority: deterministic policy still owns escalation, PostgreSQL remains the care record, and clinicians own review. The point is to own routine language understanding and explanation as a small open adapter rather than depending on a frontier API for every routine check-in.

Orbura is open source and already includes the patient, clinic-admin, clinician-review, escalation, outcome, and audit workflow. The Holiday Hacks increment is the reproducible Adaption dataset/training pipeline and evidence showing how a small open model fits inside that clinical safety boundary.
```

## Final narrated video

Public unlisted link:

```text
https://youtu.be/9b0R9xE9PZo
```

The rendered MP4 is 114 seconds, 1920×1080, with voiceover and custom
thumbnail. It is intentionally not committed to git; deterministic source is
in `video/holiday-hacks/`.

Timeline:

1. **0:00–0:15 — check-in.** The patient-facing Care Companion flow and the
   safety boundary around one concerning free-text message.
2. **0:15–0:34 — boundary.** Patient check-in, deterministic policy, small
   open adapter, PostgreSQL care record, and clinician review; diagnosis,
   prescribing, dose changes, and alert suppression are forbidden.
3. **0:34–0:54 — dataset.** Exact-label rows, hard constraints, zero
   violations, and 100% correct escalation routing.
4. **0:54–1:16 — Adaption.** Raw dataset ID, AutoScientist experiment,
   Qwen3.5-4B, augmentation counts, and recommended LoRA recipe.
5. **1:16–1:34 — public evidence.** The live `/holiday-hacks` evidence page,
   repository docs, and honest scope.
6. **1:34–1:54 — open evidence close.** 5,500 validated rows, zero
   hard-constraint violations, correct escalation routing, and the product
   rule: the model helps with language; policy owns safety; people own care.

## Exact form answers prepared

Recorded Google email: `papaandthejimjams@gmail.com`

`Who's on your team?`

```text
Papa, papaandthejimjams@gmail.com, thisyearnofear
```

`Name of Your Project`

```text
Orbura Care Companion
```

`GitHub Link (Public)`

```text
https://github.com/udirobert/orbura
```

`3 Minute Screen Recording Link (Public)`

```text
https://youtu.be/9b0R9xE9PZo
```

`Description of Your Project (Under 250 Words)` is the draft above. It is 227
whitespace-separated words and remains truthful while training is active
because it says AutoScientist was launched rather than claiming a completed
checkpoint.
