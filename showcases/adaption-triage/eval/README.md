# Evaluation evidence index

Canonical final evidence files:

- `comparison_final.md` — final model comparison table on the frozen 200-row adversarial held-out set.
- `generalized4b/` — selected generalized 4B adapter row outputs, frozen/manual/audit scores, and row-level details.
- `probe_comparison_final.md` — before/after hand-written validation and audit-probe comparison.
- `run_registry.json` — machine-readable final artifact and comparison-run registry.
- `edgeclean4b-v2/` — clean-edge 4B two-epoch adapter row outputs, score, and row-level details.
- `edge9b-v2/` — edge 9B three-epoch adapter and Qwen3.5-9B base outputs/scores.
- `4b-hardened-v2/` — hardened 4B two/three-epoch adapters and Qwen3.5-4B base outputs/scores.
- `edge4b-v2/` — edge 4B two-epoch adapter outputs/scores.
- `score_qwen4-35b_v2.json`, `score_qwen35-397b_v2.json`, `score_glm52_v2.json`, `score_deepseek_v2.json` — hosted reference-model scores.
- `bootstrap_*.json` — paired bootstrap intervals for selected model-vs-model comparisons.
- `manual33_comparison.md` and `manual33_failure_analysis.md` — pre-generalization hand-written validation-probe evidence.
- `generalization_dataset_audit.json` — row counts, hashes, constraint validation, and overlap checks for the generalized training file.
- `paired_bootstrap.py` and `build_comparison.py` — reproducible analysis helpers.

Interpretation notes:

1. **Critical escalation misses** are the dangerous direction.
2. **False escalations** create clinician burden but are safety-conservative.
3. AutoScientist win rate is a training/optimization signal, not the selection
   criterion. The frozen task harness is the artifact-selection evidence.
4. The held-out set is adversarial and frozen, but same-generator synthetic;
   it is not external clinical validation. The hand-written probes reduce
   generator memorization but are small and project-authored.
5. Older files with `final` or timestamp-like names are intermediate artifacts
   retained for auditability. Use `comparison_final.md` as the canonical summary.
