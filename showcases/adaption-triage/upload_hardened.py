#!/usr/bin/env python3
"""Upload the hardened raw prompt/completion file to Adaption and start training."""

import argparse
import hashlib
import json
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).parent
DATA = ROOT / "data"
STATE = DATA / "adaption_hardened_state.json"
API = "https://api.prod.adaptionlabs.ai/api/v1"


def load_key() -> str:
    env = ROOT.parents[1] / ".env"
    for line in env.read_text().splitlines():
        if line.startswith("ADAPTION_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("ADAPTION_API_KEY not found in repo .env")


def call(client: httpx.Client, method: str, path: str, **kwargs) -> dict:
    response = client.request(method, API + path, timeout=180, **kwargs)
    if response.status_code >= 400:
        raise RuntimeError(f"{method} {path}: {response.status_code} {response.text[:500]}")
    return response.json()


def upload_dataset(client: httpx.Client, file_path: Path, force: bool = False) -> dict:
    body = file_path.read_bytes()
    digest = hashlib.sha256(body).hexdigest()
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    if not force and state.get("sha256") == digest and state.get("dataset_id"):
        return state

    created = call(client, "POST", "/datasets", json={
        "source": {
            "name": f"orbura-glp1-hardened-{digest[:12]}",
            "file_format": "jsonl",
            "processing_mode": "raw",
            "column_mapping": {"prompt": "prompt", "completion": "completion"},
        }
    })
    dataset_id = created["dataset_id"]
    url = created["upload_instructions"]["url"]
    put = httpx.put(url, content=body, timeout=300)
    if put.status_code >= 400:
        raise RuntimeError(f"upload PUT failed: {put.status_code} {put.text[:300]}")
    call(client, "POST", f"/datasets/{dataset_id}/upload/complete", json={
        "file_size_bytes": len(body),
        "sha256": digest,
    })

    while True:
        status = call(client, "GET", f"/datasets/{dataset_id}/status")
        if status.get("status") not in {"pending", "running"}:
            break
        time.sleep(10)
    if status.get("status") != "succeeded":
        raise RuntimeError(f"dataset processing failed: {status}")
    if status.get("row_count") != 5000:
        raise RuntimeError(f"row count mismatch: {status}")

    state = {
        "dataset_id": dataset_id,
        "sha256": digest,
        "rows": status.get("row_count"),
        "status": status.get("status"),
    }
    STATE.write_text(json.dumps(state, indent=2) + "\n")
    return state


def start_run(client: httpx.Client, dataset_id: str, model: str, short: str) -> dict:
    hyperparams = {
        "training_type": "lora",
        "n_epochs": 3,
        "learning_rate": 0.0001,
        "lora_r": 16,
        "lora_alpha": 32,
    }
    return call(client, "POST", "/autoscientist", json={
        "dataset_id": dataset_id,
        "model": model,
        "training_method": "instruction",
        "data_format": "chat",
        "max_iterations": 1,
        "hyperparams": hyperparams,
        "idempotency_key": f"orbura-hardened-{short}-{dataset_id[:8]}",
    })


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", default=str(DATA / "autoscientist_train_hardened_5000.jsonl"))
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--train", action="store_true")
    args = parser.parse_args()

    key = load_key()
    with httpx.Client(headers={"authorization": f"Bearer {key}"}) as client:
        state = upload_dataset(client, Path(args.file), force=args.force)
        print(json.dumps({"dataset": state}, indent=2))
        if args.train:
            state.setdefault("runs", {})
            for short, model in [
                ("qwen4b", "Qwen/Qwen3.5-4B"),
                ("qwen9b", "Qwen/Qwen3.5-9B"),
            ]:
                if short in state["runs"]:
                    continue
                run = start_run(client, state["dataset_id"], model, short)
                state["runs"][short] = {
                    "id": run["id"],
                    "model": model,
                    "status": run.get("status"),
                    "hyperparams": {
                        "training_type": "lora",
                        "n_epochs": 3,
                        "learning_rate": 0.0001,
                        "lora_r": 16,
                        "lora_alpha": 32,
                    },
                }
                print(json.dumps({"started": short, "run": run}, indent=2, default=str))
            STATE.write_text(json.dumps(state, indent=2) + "\n")


if __name__ == "__main__":
    main()
