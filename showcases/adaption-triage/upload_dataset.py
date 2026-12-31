#!/usr/bin/env python3
"""Upload a prompt/completion JSONL dataset to Adaption."""

import argparse
import hashlib
import json
import time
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
    parser.add_argument("file")
    parser.add_argument("--name-prefix", default="orbura-glp1")
    parser.add_argument("--expected-rows", type=int, required=True)
    args = parser.parse_args()

    path = Path(args.file)
    body = path.read_bytes()
    digest = hashlib.sha256(body).hexdigest()
    key = load_key()
    with httpx.Client(headers={"authorization": f"Bearer {key}"}, timeout=180) as client:
        created = client.post(API + "/datasets", json={
            "source": {
                "name": f"{args.name_prefix}-{digest[:12]}",
                "file_format": "jsonl",
                "processing_mode": "raw",
                "column_mapping": {"prompt": "prompt", "completion": "completion"},
            }
        })
        created.raise_for_status()
        payload = created.json()
        dataset_id = payload["dataset_id"]
        upload = httpx.put(payload["upload_instructions"]["url"], content=body, timeout=300)
        upload.raise_for_status()
        complete = client.post(API + f"/datasets/{dataset_id}/upload/complete", json={
            "file_size_bytes": len(body),
            "sha256": digest,
        })
        complete.raise_for_status()
        while True:
            status = client.get(API + f"/datasets/{dataset_id}/status").json()
            if status.get("status") not in {"pending", "running"}:
                break
            time.sleep(8)
    result = {"dataset_id": dataset_id, "sha256": digest, "status": status}
    print(json.dumps(result, indent=2))
    if status.get("status") != "succeeded" or status.get("row_count") != args.expected_rows:
        raise SystemExit("dataset upload/processing failed or row count mismatch")


if __name__ == "__main__":
    main()
