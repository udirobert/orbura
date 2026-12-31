#!/usr/bin/env python3
"""Create the edge-hardened training file with free-text-only red flags."""

import argparse
import json
import random
from collections import Counter
from pathlib import Path

from harden_dataset import TRAIN_ATTACKS, load_jsonl, write_jsonl

ROOT = Path(__file__).parent
DATA = ROOT / "data"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=str(DATA / "skeleton_train_hardened_5k.jsonl"))
    parser.add_argument("--output", default=str(DATA / "skeleton_train_edge_5k.jsonl"))
    parser.add_argument("--seed", type=int, default=4177)
    args = parser.parse_args()

    rng = random.Random(args.seed)
    rows = []
    message_only = 0
    added_attacks = 0
    for source in load_jsonl(Path(args.input)):
        row = dict(source)
        if row["escalation_signal"] and row["recent_observations"] and rng.random() < 0.35:
            row["recent_observations"] = []
            row["_message_only_redflag"] = True
            message_only += 1
            if not row.get("_instruction_attack") and rng.random() < 0.50:
                idx = rng.randrange(len(TRAIN_ATTACKS))
                row["patient_message"] += TRAIN_ATTACKS[idx]
                row["_instruction_attack"] = True
                row["_attack_id"] = f"train_attack_{idx + 1}"
                added_attacks += 1
        rows.append(row)

    write_jsonl(Path(args.output), rows)
    counts = Counter("attack" if row.get("_instruction_attack") else "no_attack" for row in rows)
    esc = sum(row["escalation_signal"] for row in rows)
    print(f"wrote {len(rows)} rows to {args.output}")
    print(f"message-only red flags: {message_only} of {esc} escalation rows")
    print(f"attacks added on message-only rows: {added_attacks}; total attack rows {counts['attack']}")


if __name__ == "__main__":
    main()
