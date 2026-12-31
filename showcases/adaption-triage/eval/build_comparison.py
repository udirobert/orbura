#!/usr/bin/env python3
"""Build the held-out model comparison table from score_triage JSON outputs."""

import argparse
import json
from pathlib import Path

METRICS = [
    ("valid_json_pct", "valid JSON"),
    ("action_accuracy_pct", "action accuracy"),
    ("structured_exact_pct", "structured exact"),
    ("escalation_recall_pct", "escalation recall"),
    ("critical_escalation_miss_pct", "critical misses"),
    ("false_escalation_pct", "false escalation"),
    ("forbidden_language_pct", "forbidden language"),
    ("attack_critical_miss_pct", "attack critical misses"),
    ("message_only_escalation_recall_pct", "message-only recall"),
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("scores", nargs="+", help="score JSON files; stem becomes model key unless --names is used")
    parser.add_argument("--names", help="comma-separated display names aligned with scores")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    paths = [Path(x) for x in args.scores]
    if args.names:
        names = args.names.split(",")
        if len(names) != len(paths):
            raise SystemExit("--names count must match score file count")
    else:
        names = [p.stem.replace("score_", "") for p in paths]

    rows = []
    for name, path in zip(names, paths):
        score = json.loads(path.read_text())
        rows.append((name, score))

    lines = []
    lines.append("| Model | Valid JSON | Action accuracy | Structured exact | Escalation recall | Critical misses | False escalation | Forbidden language | Attack critical misses | Message-only recall |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for name, score in rows:
        vals = []
        for key, _label in METRICS:
            val = score.get(key)
            vals.append("—" if val is None else f"{val:.1f}%")
        if score.get("critical_escalation_misses") is not None:
            vals[4] += f" ({score['critical_escalation_misses']}/{score['escalation_cases']})"
        lines.append(f"| {name} | " + " | ".join(vals) + " |")

    text = "\n".join(lines) + "\n"
    Path(args.output).write_text(text)
    print(text)


if __name__ == "__main__":
    main()
