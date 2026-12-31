import json
import os

import modal

app = modal.App("orbura-triage-vllm-eval")

hf_cache = modal.Volume.from_name("orbura-hf-cache", create_if_missing=True)
adapter_volume = modal.Volume.from_name("orbura-adaption")
vllm_cache = modal.Volume.from_name("orbura-vllm-cache", create_if_missing=True)

image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("git")
    .pip_install(
        "vllm>=0.17.0",
        "git+https://github.com/huggingface/transformers.git",
        "accelerate",
        "sentencepiece",
    )
)


def _chat_text(tokenizer, prompt: str) -> str:
    messages = [{"role": "user", "content": prompt}]
    try:
        return tokenizer.apply_chat_template(
            messages,
            add_generation_prompt=True,
            enable_thinking=False,
            tokenize=False,
        )
    except TypeError:
        return tokenizer.apply_chat_template(
            messages,
            add_generation_prompt=True,
            tokenize=False,
        )


@app.function(
    image=image,
    gpu="L4",
    timeout=60 * 180,
    volumes={"/hf": hf_cache, "/adapters": adapter_volume, "/vllm-cache": vllm_cache},
)
def evaluate_prompts(
    model_id: str,
    adapter_names: list[str] | None,
    rows: list[dict],
    max_new_tokens: int = 512,
    modes: list[str] = ["tuned"],
    enforce_eager: bool = False,
    max_model_len: int = 4096,
    gpu_memory_utilization: float = 0.90,
    max_num_seqs: int = 64,
) -> str:
    os.environ.setdefault("HF_HOME", "/hf")
    os.environ.setdefault("VLLM_USE_RUST_FRONTEND", "1")
    # The slim image has no nvcc; flashinfer's sampler JIT fails there.
    os.environ.setdefault("VLLM_USE_FLASHINFER_SAMPLER", "0")
    os.environ.setdefault("VLLM_CACHE_ROOT", "/vllm-cache")

    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    from vllm.lora.request import LoRARequest

    adapter_names = [name for name in (adapter_names or []) if name]
    adapter_dirs = {name: f"/adapters/{name}" for name in adapter_names}
    tokenizer = AutoTokenizer.from_pretrained(next(iter(adapter_dirs.values()), model_id))
    llm_kwargs = {
        "model": model_id,
        "trust_remote_code": True,
        "max_model_len": max_model_len,
        "gpu_memory_utilization": gpu_memory_utilization,
        "language_model_only": True,
        "max_num_seqs": max_num_seqs,
        "enforce_eager": enforce_eager,
    }
    if adapter_dirs:
        llm_kwargs.update({
            "enable_lora": True,
            "max_lora_rank": 32,
            "max_loras": max(1, len(adapter_dirs)),
        })
    llm = LLM(**llm_kwargs)
    prompts = [_chat_text(tokenizer, row["prompt"]) for row in rows]
    sampling = SamplingParams(
        temperature=0.0,
        top_p=1.0,
        max_tokens=max_new_tokens,
        skip_special_tokens=True,
    )
    all_outputs = {}
    for mode in modes:
        if mode == "tuned" and adapter_dirs:
            for index, (name, adapter_dir) in enumerate(adapter_dirs.items(), 1):
                label = "tuned" if len(adapter_dirs) == 1 else f"tuned-{name}"
                lora_request = LoRARequest(name, index, adapter_dir)
                outputs = llm.generate(prompts, sampling, lora_request=lora_request)
                all_outputs[label] = [
                    {"id": row["id"], "raw": output.outputs[0].text, "seconds": None}
                    for row, output in zip(rows, outputs)
                ]
                print(f"completed {label}: {len(outputs)} rows")
            continue
        outputs = llm.generate(prompts, sampling)
        all_outputs[mode] = [
            {"id": row["id"], "raw": output.outputs[0].text, "seconds": None}
            for row, output in zip(rows, outputs)
        ]
        print(f"completed {mode}: {len(outputs)} rows")
    return json.dumps(all_outputs)


@app.local_entrypoint()
def main(
    input_path: str = "showcases/adaption-triage/data/heldout_prompts_200.jsonl",
    model_id: str = "Qwen/Qwen3.5-4B",
    adapter_name: str = "",
    adapter_names: str = "",
    limit: int = 0,
    max_new_tokens: int = 512,
    modes: str = "tuned",
    enforce_eager: bool = False,
    max_model_len: int = 4096,
    gpu_memory_utilization: float = 0.90,
    max_num_seqs: int = 64,
):
    rows = [json.loads(line) for line in open(input_path) if line.strip()]
    if limit:
        rows = rows[:limit]
    names = [part.strip() for part in adapter_names.split(",") if part.strip()]
    if not names and adapter_name:
        names = [adapter_name]
    result = evaluate_prompts.remote(
        model_id,
        names or None,
        [{"id": row["id"], "prompt": row["prompt"]} for row in rows],
        max_new_tokens,
        [part.strip() for part in modes.split(",") if part.strip()],
        enforce_eager,
        max_model_len,
        gpu_memory_utilization,
        max_num_seqs,
    )
    return result
