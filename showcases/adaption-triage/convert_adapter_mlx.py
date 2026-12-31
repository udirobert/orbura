#!/usr/bin/env python3
"""Convert an AutoScientist PEFT LoRA adapter to MLX's adapter format."""

import argparse
import json
import re
import struct
from pathlib import Path

import numpy as np

LAYER = re.compile(
    r"^base_model\.model\.(?:model\.)?(?:language_model\.)?(?:model\.)?layers\.(\d+)\.(.+)\.lora_(A|B)(?:\.default)?\.weight$"
)
DTYPES = {"F32": np.float32, "F16": np.float16, "BF16": np.float32}


def read_safetensors(path: Path) -> dict[str, np.ndarray]:
    raw = path.read_bytes()
    size = struct.unpack("<Q", raw[:8])[0]
    header = json.loads(raw[8:8 + size])
    body = raw[8 + size:]
    tensors = {}
    for name, info in header.items():
        if name == "__metadata__":
            continue
        dtype = DTYPES[info["dtype"]]
        start, end = info["data_offsets"]
        arr = np.frombuffer(body[start:end], dtype=dtype).reshape(info["shape"])
        tensors[name] = arr
    return tensors


def write_safetensors(path: Path, tensors: dict[str, np.ndarray]) -> None:
    header = {}
    parts = []
    offset = 0
    for name, arr in tensors.items():
        arr = np.ascontiguousarray(arr)
        data = arr.tobytes()
        header[name] = {
            "dtype": "F32",
            "shape": list(arr.shape),
            "data_offsets": [offset, offset + len(data)],
        }
        parts.append(data)
        offset += len(data)
    text = json.dumps(header, separators=(",", ":"))
    padded = text + " " * ((8 - len(text) % 8) % 8)
    encoded = padded.encode()
    path.write_bytes(struct.pack("<Q", len(encoded)) + encoded + b"".join(parts))


def convert(extracted: Path, output: Path) -> None:
    peft_config = json.loads((extracted / "adapter_config.json").read_text())
    if peft_config.get("peft_type") != "LORA" or peft_config.get("bias") not in (None, "none"):
        raise SystemExit("not a plain LoRA adapter")
    tensors = read_safetensors(extracted / "adapter_model.safetensors")
    converted = {}
    module_keys = set()
    layers = set()
    for name, arr in tensors.items():
        if "visual" in name:
            continue
        match = LAYER.match(name)
        if not match:
            raise SystemExit(f"layer that can't be placed: {name}")
        layer, key, half = match.groups()
        # MLX's LoRA layout is transposed relative to the PEFT export.
        turned = arr.T.copy()
        module_keys.add(key)
        layers.add(int(layer))
        converted[f"language_model.model.layers.{layer}.{key}.lora_{half.lower()}"] = turned

    rank = peft_config["r"]
    alpha = peft_config["lora_alpha"]
    scale = alpha / (rank ** 0.5) if peft_config.get("use_rslora") else alpha / rank
    config = {
        "fine_tune_type": "lora",
        "num_layers": max(layers) + 1,
        "lora_parameters": {
            "rank": rank,
            "scale": scale,
            "dropout": 0,
            "keys": sorted(module_keys),
        },
    }
    output.mkdir(parents=True, exist_ok=True)
    (output / "adapter_config.json").write_text(json.dumps(config, indent=2) + "\n")
    write_safetensors(output / "adapters.safetensors", converted)
    print(f"wrote {len(converted)} tensors for {len(layers)} layers to {output}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("extracted")
    parser.add_argument("output")
    args = parser.parse_args()
    convert(Path(args.extracted), Path(args.output))


if __name__ == "__main__":
    main()
