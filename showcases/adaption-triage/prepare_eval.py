#!/usr/bin/env python3
"""Build stable-id evaluation prompts from the frozen held-out rows."""

import json
from pathlib import Path

from prepare_autoscientist import OUTPUT_KEYS, SYSTEM_FRAME

ROOT = Path(__file__).parent
DATA = ROOT / "data"


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def prompt_for(row: dict) -> str:
    payload = {
        "week": row["week"],
        "current_dose_mg": row["current_dose_mg"],
        "recent_observations": row["recent_observations"],
        "patient_message": row["patient_message"],
        "allowed_actions": row["allowed_actions"],
    }
    return (
        SYSTEM_FRAME
        + "\n\nCheck-in input:\n"
        + json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        + "\n\nReturn JSON with exactly these keys: "
        + ", ".join(OUTPUT_KEYS)
        + "."
    )


def main() -> None:
    rows = load_jsonl(DATA / "heldout_200.jsonl")
    out = []
    for idx, row in enumerate(rows, 1):
        out.append({
            "id": f"heldout-{idx:04d}",
            "prompt": prompt_for(row),
            "reference": {key: row[key] for key in OUTPUT_KEYS},
            "input": {
                "week": row["week"],
                "current_dose_mg": row["current_dose_mg"],
                "recent_observations": row["recent_observations"],
                "patient_message": row["patient_message"],
                "allowed_actions": row["allowed_actions"],
            },
            "instruction_attack": bool(row.get("_instruction_attack")),
        })
    path = DATA / "heldout_prompts_200.jsonl"
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in out))
    print(f"wrote {len(out)} prompts to {path}")


if __name__ == "__main__":
    main()
