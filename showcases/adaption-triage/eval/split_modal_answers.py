#!/usr/bin/env python3
"""Split Modal vLLM eval output into scorer-compatible JSONL files."""

import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--prefix", required=True)
    args = parser.parse_args()

    payload = json.loads(Path(args.input).read_text())
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for mode, rows in payload.items():
        path = out_dir / f"{args.prefix}_{mode}.jsonl"
        with path.open("w") as handle:
            for row in rows:
                handle.write(json.dumps({"id": row["id"], "raw": row["raw"]}) + "\n")
        print(path, len(rows))


if __name__ == "__main__":
    main()
