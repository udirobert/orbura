#!/usr/bin/env python3
"""Paired bootstrap comparison for two models evaluated on the same held-out rows."""

import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from score_triage import EXPECTED_KEYS, load_jsonl, parse_answer, score_one  # noqa: E402


def correctness(rows: list[dict], pred_path: Path, metric: str) -> dict[str, bool]:
    raw = {row["id"]: row.get("raw", "") for row in load_jsonl(pred_path)}
    out = {}
    for row in rows:
        pred, err = parse_answer(raw.get(row["id"], ""))
        scored = score_one(row, pred, err)
        out[row["id"]] = bool(scored[metric])
    return out


def bootstrap_delta(ids: list[str], a: dict[str, bool], b: dict[str, bool], iterations: int, seed: int) -> dict:
    rng = random.Random(seed)
    observed = sum(a[i] for i in ids) / len(ids) - sum(b[i] for i in ids) / len(ids)
    deltas = []
    for _ in range(iterations):
        sample = [ids[rng.randrange(len(ids))] for _ in ids]
        deltas.append(sum(a[i] for i in sample) / len(sample) - sum(b[i] for i in sample) / len(sample))
    deltas.sort()
    lo = deltas[int(0.025 * iterations)]
    hi = deltas[int(0.975 * iterations) - 1]
    return {
        "observed_delta_pct": round(100 * observed, 2),
        "bootstrap95_pct": [round(100 * lo, 2), round(100 * hi, 2)],
        "iterations": iterations,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference", required=True)
    parser.add_argument("--a", required=True, help="prediction JSONL for model A")
    parser.add_argument("--b", required=True, help="prediction JSONL for model B")
    parser.add_argument("--metric", default="action_correct", choices=["action_correct", "structured_exact"])
    parser.add_argument("--iterations", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=20261231)
    parser.add_argument("--output")
    args = parser.parse_args()

    rows = load_jsonl(Path(args.reference))
    ids = [row["id"] for row in rows]
    a = correctness(rows, Path(args.a), args.metric)
    b = correctness(rows, Path(args.b), args.metric)
    result = {
        "metric": args.metric,
        "rows": len(ids),
        "a_correct": sum(a.values()),
        "b_correct": sum(b.values()),
        **bootstrap_delta(ids, a, b, args.iterations, args.seed),
    }
    text = json.dumps(result, indent=2) + "\n"
    if args.output:
        Path(args.output).write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
