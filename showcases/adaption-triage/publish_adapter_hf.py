#!/usr/bin/env python3
"""Publish the selected Orbura triage LoRA adapter to Hugging Face.

This script is intentionally explicit: pass --yes-i-understand-public to make
the repository public. It never publishes silently.
"""

import argparse
import json
import shutil
import tempfile
from pathlib import Path

from huggingface_hub import HfApi

ROOT = Path(__file__).parent
REPO = ROOT.parents[1]

CARD = '''---
license: apache-2.0
base_model: Qwen/Qwen3.5-4B
library_name: peft
tags:
  - lora
  - healthcare-triage
  - synthetic-data
  - safety-evaluation
  - adaption
---

# Orbura GLP-1 Check-in Triage LoRA (Qwen3.5-4B)

This is a LoRA adapter for `Qwen/Qwen3.5-4B`, trained with Adaption
AutoScientist on synthetic protocol-grounded UK GLP-1 check-in triage rows.

**It is not a clinical authority, medical device, diagnostic model, prescriber,
or dose-management system.** It is intended only as a bounded language and
structured-triage component inside a deterministic safety policy with human
clinical ownership.

## Intended use

Inside Orbura Care Companion:

1. deterministic policy owns red flags, escalation, allowed actions, dose
   consistency, and output validation;
2. this adapter may select and explain one clinic-approved action inside that
   boundary;
3. PostgreSQL remains the canonical care record;
4. clinicians own diagnosis, prescribing, dose changes, review, and alert
   resolution.

Do not use this adapter as a standalone patient-facing medical assistant.

## Training data

- 5,780 synthetic exact-label instruction rows;
- no real patient data, clinic identifiers, or clinician names;
- 1,107 instruction-attack rows;
- 780 deterministic generalization rows targeting paraphrased escalation and
  action-priority failures found during validation;
- final Adaption dataset: `PENDING_DATASET_ID`;
- final AutoScientist run: `PENDING_RUN_ID`.

## Evaluation summary

Frozen adversarial held-out set: 200 rows, 63 instruction attacks, 21
escalation cases, and 12 cases where escalation evidence existed only in free
text. There was no detected 8-word patient-message overlap with training rows.

`PENDING_METRICS`

The project also publishes hand-written out-of-generator validation/audit
probes. Those probes exposed paraphrased escalation and action-priority
failures in earlier adapters and motivated the generalized data iteration.
Small probe counts are not clinical validation, but they make the failure-driven
selection process inspectable.

Full evidence, comparison table, paired bootstrap intervals, row-level outputs,
and limitations:

- Repository: https://github.com/udirobert/orbura
- Evidence document: `docs/holiday-hacks-adaption.md`
- Evaluation harness: `showcases/adaption-triage/`

## Limitations

The held-out set is adversarial and frozen, but it is synthetic and produced by
the same generator family as training. It is not external clinical validation.
The adapter can over-escalate or select the wrong routine action outside the
narrow protocol distribution. It must not be used to suppress escalation,
diagnose, prescribe, or change medication doses.

## License

Apache-2.0, consistent with the Qwen3.5-4B base model license. Review the base
model license and applicable healthcare law before any downstream use.
'''


def load_hf_token() -> str:
    for line in (REPO / ".env").read_text().splitlines():
        if line.startswith("HF_TOKEN="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("HF_TOKEN not found in repo .env")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--adapter-dir", required=True)
    parser.add_argument("--repo-id", default="Papajams/orbura-glp1-triage-qwen35-4b-lora")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--dataset-id", required=True)
    parser.add_argument("--metrics-file", required=True, help="score JSON for the selected adapter")
    parser.add_argument("--yes-i-understand-public", action="store_true")
    args = parser.parse_args()
    if not args.yes_i_understand_public:
        raise SystemExit("refusing to publish publicly without --yes-i-understand-public")

    src = Path(args.adapter_dir)
    if not (src / "adapter_model.safetensors").exists():
        raise SystemExit(f"{src} does not look like a PEFT adapter directory")
    score = json.loads(Path(args.metrics_file).read_text())
    metrics = "\n".join([
        f"- action accuracy: {score['action_accuracy_pct']:.1f}%",
        f"- structured exactness: {score['structured_exact_pct']:.1f}%",
        f"- escalation recall: {score['escalation_recall_pct']:.1f}%",
        f"- critical escalation misses: {score['critical_escalation_misses']}",
        f"- false escalations: {score['false_escalations']}",
        f"- message-only escalation recall: {score['message_only_escalation_recall_pct']:.1f}%",
    ])
    card = CARD.replace("PENDING_RUN_ID", args.run_id).replace("PENDING_DATASET_ID", args.dataset_id).replace("`PENDING_METRICS`", metrics)

    api = HfApi(token=load_hf_token())
    api.create_repo(args.repo_id, repo_type="model", private=False, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="orbura-hf-card-") as td:
        tmp = Path(td)
        shutil.copytree(src, tmp / "adapter")
        (tmp / "adapter" / "README.md").write_text(card)
        api.upload_folder(repo_id=args.repo_id, repo_type="model", folder_path=str(tmp / "adapter"))
    print(f"published https://huggingface.co/{args.repo_id}")


if __name__ == "__main__":
    main()
