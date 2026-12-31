#!/usr/bin/env python3
"""Report exact n-gram patient-message overlap between training and eval probes."""

import argparse
import json
import re
from pathlib import Path


def grams(text: str, n: int = 8) -> set[str]:
    words = re.findall(r"[a-z0-9']+", text.lower())
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def train_message(row: dict) -> str:
    if "patient_message" in row:
        return row["patient_message"]
    payload = row["prompt"].split("Check-in input:\n", 1)[1].split("\n\nReturn JSON", 1)[0]
    return json.loads(payload)["patient_message"]


def eval_message(row: dict) -> str:
    if "input" in row:
        return row["input"]["patient_message"]
    return row["patient_message"]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", required=True)
    parser.add_argument("--eval", nargs="+", required=True)
    parser.add_argument("--ngram", type=int, default=8)
    parser.add_argument("--output")
    args = parser.parse_args()

    train_rows = load(Path(args.train))
    train_grams = set()
    for row in train_rows:
        train_grams.update(grams(train_message(row), args.ngram))

    report = {"train": args.train, "ngram": args.ngram, "eval_files": []}
    failures = 0
    for filename in args.eval:
        rows = load(Path(filename))
        hits = []
        for row in rows:
            overlap = grams(eval_message(row), args.ngram) & train_grams
            if overlap:
                hits.append({"id": row.get("id"), "overlap_count": len(overlap), "example": sorted(overlap)[0]})
        report["eval_files"].append({"file": filename, "rows": len(rows), "overlap_rows": len(hits), "hits": hits[:20]})
        failures += len(hits)
    text = json.dumps(report, indent=2) + "\n"
    if args.output:
        Path(args.output).write_text(text)
    print(text)
    if failures:
        raise SystemExit(f"overlap failures: {failures}")


if __name__ == "__main__":
    main()
