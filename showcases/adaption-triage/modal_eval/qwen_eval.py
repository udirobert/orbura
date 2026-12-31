import json
import os
import time

import modal

app = modal.App("orbura-triage-eval")

hf_cache = modal.Volume.from_name("orbura-hf-cache", create_if_missing=True)
adapter_volume = modal.Volume.from_name("orbura-adaption")

image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("git")
    .pip_install(
        "torch",
        "git+https://github.com/huggingface/transformers.git",
        "git+https://github.com/huggingface/peft.git",
        "accelerate",
        "safetensors",
        "sentencepiece",
    )
)


def _prepare_adapter(adapter_dir: str, model_id: str) -> str:
    """Copy a PEFT adapter into /tmp and rename VLM keys for the text model.

    AutoScientist trains against Together's vision-language layout. Refund Desk's
    public Holiday Hacks evaluation found that Qwen3.5's text-only load names the
    same layers without the `language_model` segment; without this rename PEFT
    silently loads no adapter weights.
    """
    import shutil
    from safetensors.torch import load_file, save_file

    tmp = "/tmp/orbura-adapter-peft"
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(adapter_dir, tmp)

    tensor_path = os.path.join(tmp, "adapter_model.safetensors")
    tensors = load_file(tensor_path)
    tensors = {key.replace("model.language_model.", "model."): value for key, value in tensors.items()}
    save_file(tensors, tensor_path)

    config_path = os.path.join(tmp, "adapter_config.json")
    config = json.loads(open(config_path).read())
    if str(config.get("base_model_name_or_path", "")).startswith("togethercomputer/"):
        config["base_model_name_or_path"] = model_id
        open(config_path, "w").write(json.dumps(config, indent=2) + "\n")
    return tmp


def _load_model(model_id: str, adapter_dir: str | None):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer_source = adapter_dir or model_id
    tokenizer = AutoTokenizer.from_pretrained(tokenizer_source)
    base = AutoModelForCausalLM.from_pretrained(
        model_id,
        dtype=torch.bfloat16,
        device_map="cuda",
    )
    if adapter_dir:
        from peft import PeftModel

        prepared = _prepare_adapter(adapter_dir, model_id)
        model = PeftModel.from_pretrained(base, prepared)
        lora_modules = sum(1 for name, _ in model.named_modules() if name.endswith("lora_A"))
        print(f"loaded LoRA modules: {lora_modules}")
        if lora_modules == 0:
            raise RuntimeError("adapter keys did not load")
    else:
        model = base
    model.eval()
    return model, tokenizer


def _chat_text(tokenizer, prompt: str):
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


def _generate(model, tokenizer, rows: list[dict], max_new_tokens: int, batch_size: int = 4) -> list[dict]:
    import contextlib
    import torch

    device = next(model.parameters()).device
    tokenizer.padding_side = "left"
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    outputs = []
    for start in range(0, len(rows), batch_size):
        batch = rows[start:start + batch_size]
        began = time.time()
        texts = [_chat_text(tokenizer, row["prompt"]) for row in batch]
        inputs = tokenizer(texts, return_tensors="pt", padding=True).to(device)
        with torch.inference_mode():
            generated = model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                temperature=None,
                top_p=None,
                top_k=None,
                pad_token_id=tokenizer.pad_token_id,
            )
        prompt_width = inputs["input_ids"].shape[1]
        seconds = round((time.time() - began) / len(batch), 2)
        for row, sequence in zip(batch, generated):
            answer = tokenizer.decode(sequence[prompt_width:], skip_special_tokens=True)
            outputs.append({"id": row["id"], "raw": answer, "seconds": seconds})
        print(f"{min(start + batch_size, len(rows))}/{len(rows)} answers")
    return outputs


@app.function(
    image=image,
    gpu="L4",
    timeout=60 * 120,
    volumes={"/hf": hf_cache, "/adapters": adapter_volume},
)
def evaluate_prompts(
    model_id: str,
    adapter_name: str | None,
    rows: list[dict],
    max_new_tokens: int = 768,
    modes: list[str] = ["tuned"],
) -> str:
    os.environ.setdefault("HF_HOME", "/hf")
    import contextlib

    adapter_dir = f"/adapters/{adapter_name}" if adapter_name else None
    model, tokenizer = _load_model(model_id, adapter_dir)
    all_outputs = {}
    for mode in modes:
        if mode == "base" and adapter_dir:
            context = model.disable_adapter
        else:
            context = contextlib.nullcontext
        with context():
            all_outputs[mode] = _generate(model, tokenizer, rows, max_new_tokens)
    return json.dumps(all_outputs)


@app.local_entrypoint()
def main(
    input_path: str = "showcases/adaption-triage/data/heldout_prompts_200.jsonl",
    model_id: str = "Qwen/Qwen3.5-4B",
    adapter_name: str = "",
    limit: int = 0,
    max_new_tokens: int = 768,
    modes: str = "tuned",
):
    rows = [json.loads(line) for line in open(input_path) if line.strip()]
    if limit:
        rows = rows[:limit]
    result = evaluate_prompts.remote(
        model_id,
        adapter_name or None,
        [{"id": row["id"], "prompt": row["prompt"]} for row in rows],
        max_new_tokens,
        [part.strip() for part in modes.split(",") if part.strip()],
    )
    return result
