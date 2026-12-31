# Orbura Holiday Hacks narration

Generated with the project's configured ElevenLabs narration voice on 2026-12-31.
The generated MP3s and final mix are build artifacts and are not committed.

## s1 — check-in

A GLP-1 patient writes: agonising cramps, can't stand up. This is not a routine support ticket. A model can explain what is happening, but it must never decide alone.

## s2 — boundary

Care Companion puts deterministic policy first. Red flags, escalation, allowed actions, dose consistency, and output validation are not learned behavior. The small model works inside that boundary. PostgreSQL remains the care record. Clinicians own diagnosis, dose changes, and review.

## s3 — dataset

For Holiday Hacks we built the training lane. The generator creates synthetic protocol-grounded check-ins with exact labels. Five thousand training rows and five hundred held-out rows pass hard validation: zero violations, and every escalation case routes to a clinician.

## s4 — Adaption

We converted fifteen hundred validated rows into instruction examples, uploaded them raw to Adaption, and launched AutoScientist on Qwen three point five four B. The recipe is LoRA rank thirty-two with domain and general augmentation. The goal is a small open adapter for routine triage language.

## s5 — public evidence

The evidence is public in the repository and on the Orbura Holiday Hacks page: dataset identifiers, validation results, the exact boundary, and honest scope. Not a slide deck. A reproducible software trail.

## s6 — close

Care Companion pre-existed. The in-window work is this Adaption lane and its evidence. All rows are synthetic. Nothing here is medical advice. The principle is simple: the model helps with language. Policy owns safety. People own care.
