#!/usr/bin/env python3
"""Launch an AutoScientist instruction-tuning run with explicit hyperparameters."""

import argparse
import json
from pathlib import Path

import httpx

API = "https://api.prod.adaptionlabs.ai/api/v1"
ROOT = Path(__file__).parent
REPO = ROOT.parents[1]


def load_key() -> str:
    for line in (REPO / ".env").read_text().splitlines():
        if line.startswith("ADAPTION_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("ADAPTION_API_KEY not found")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset_id")
    parser.add_argument("--model", default="Qwen/Qwen3.5-4B")
    parser.add_argument("--epochs", type=int, default=2)
    parser.add_argument("--rank", type=int, default=16)
    parser.add_argument("--alpha", type=int, default=32)
    parser.add_argument("--dropout", type=float, default=0)
    parser.add_argument("--learning-rate", type=float, default=0.0001)
    args = parser.parse_args()
    payload = {
        "dataset_id": args.dataset_id,
        "model": args.model,
        "max_iterations": 1,
        "target_win_rate": 0.6,
        "training_method": "instruction",
        "hyperparams": {
            "lora_r": args.rank,
            "lora_alpha": args.alpha,
            "lora_dropout": args.dropout,
            "n_epochs": args.epochs,
            "learning_rate": args.learning_rate,
            "batch_size": "max",
            "train_on_inputs": False,
            "training_type": "lora",
        },
    }
    response = httpx.post(API + "/autoscientist", json=payload, headers={"authorization": f"Bearer {load_key()}"}, timeout=60)
    print(response.status_code)
    print(json.dumps(response.json(), indent=2)[:4000])
    response.raise_for_status()


if __name__ == "__main__":
    main()
