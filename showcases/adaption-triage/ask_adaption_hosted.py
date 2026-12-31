#!/usr/bin/env python3
"""Ask Adaption-hosted reference models to answer the frozen held-out prompts."""

import argparse
import asyncio
import json
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).parent
REPO = ROOT.parents[1]
DATA = ROOT / "data"
API = "https://api.prod.adaptionlabs.ai/api/v1"


def load_key() -> str:
    for line in (REPO / ".env").read_text().splitlines():
        if line.startswith("ADAPTION_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("ADAPTION_API_KEY not found")


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


async def ask_one(client: httpx.AsyncClient, row: dict, model: str, sem: asyncio.Semaphore) -> dict:
    async with sem:
        started = time.time()
        last_error = None
        for attempt in range(5):
            try:
                response = await client.post(
                    API + "/chat/completions",
                    json={
                        "model": model,
                        "messages": [{"role": "user", "content": row["prompt"]}],
                        "temperature": 0,
                        "max_tokens": 900,
                        "reasoning_effort": "none",
                        "store": False,
                    },
                    timeout=180,
                )
                if response.status_code >= 400:
                    raise RuntimeError(f"{response.status_code}: {response.text[:300]}")
                data = response.json()
                return {
                    "id": row["id"],
                    "raw": data.get("choices", [{}])[0].get("message", {}).get("content") or "",
                    "usage": data.get("usage"),
                    "seconds": round(time.time() - started, 2),
                }
            except Exception as exc:  # retry transient hosted-model failures
                last_error = str(exc)
                await asyncio.sleep(10 * (attempt + 1))
        return {"id": row["id"], "raw": "", "error": last_error, "seconds": round(time.time() - started, 2)}


async def run(model: str, input_path: Path, output_path: Path, concurrency: int) -> None:
    rows = load_jsonl(input_path)
    done = {}
    if output_path.exists():
        done = {row["id"]: row for row in load_jsonl(output_path)}
    remaining = [row for row in rows if row["id"] not in done]
    print(f"{model}: {len(remaining)} remaining of {len(rows)}")
    if not remaining:
        return

    key = load_key()
    sem = asyncio.Semaphore(concurrency)
    async with httpx.AsyncClient(headers={"authorization": f"Bearer {key}"}) as client:
        with output_path.open("a") as out:
            for row in done.values():
                pass
            tasks = [asyncio.create_task(ask_one(client, row, model, sem)) for row in remaining]
            failed = 0
            for task in asyncio.as_completed(tasks):
                answer = await task
                if answer.get("raw"):
                    out.write(json.dumps(answer, ensure_ascii=False) + "\n")
                    out.flush()
                else:
                    failed += 1
            if failed:
                print(f"{model}: {failed} answers failed; rerun to resume them")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("model")
    parser.add_argument("--input", default=str(DATA / "heldout_prompts_200.jsonl"))
    parser.add_argument("--output")
    parser.add_argument("--concurrency", type=int, default=4)
    args = parser.parse_args()
    output = Path(args.output) if args.output else DATA / f"answers_{args.model}.jsonl"
    asyncio.run(run(args.model, Path(args.input), output, args.concurrency))
    print(f"wrote/resumed {output}")


if __name__ == "__main__":
    main()
