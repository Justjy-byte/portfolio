#!/usr/bin/env python3
"""Generate one listing with the base model, or base + LoRA adapter.

Usage:
    python infer.py --keywords "insulated steel water bottle, 32 oz"
    python infer.py --keywords "..." --adapter adapter
    python infer.py --prompt-file data/eval.jsonl --index 0 --adapter adapter
"""
import argparse
import json
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

PROMPT_TEMPLATE = (
    "Write an Amazon product listing for the following product.\n"
    "Product keywords: {keywords}\n"
    "Output format:\n"
    "Title: <one line>\n"
    "Key Features:\n"
    "1. ...\n2. ...\n3. ...\n4. ...\n5. ...\n"
    "Description: <one paragraph>"
)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="Qwen/Qwen2.5-0.5B-Instruct")
    p.add_argument("--adapter", default=None)
    p.add_argument("--keywords", default="insulated stainless steel water bottle, 32 oz, leakproof")
    p.add_argument("--prompt-file", default=None)
    p.add_argument("--index", type=int, default=0)
    p.add_argument("--max_new_tokens", type=int, default=220)
    p.add_argument("--dtype", default="bfloat16", choices=["bfloat16", "float32"])
    args = p.parse_args()
    dtype = torch.bfloat16 if args.dtype == "bfloat16" else torch.float32

    if args.prompt_file:
        rows = [json.loads(l) for l in open(args.prompt_file, encoding="utf-8")]
        prompt = rows[args.index]["prompt"]
    else:
        prompt = PROMPT_TEMPLATE.format(keywords=args.keywords)

    tokenizer = AutoTokenizer.from_pretrained(args.model)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        args.model, dtype=dtype, low_cpu_mem_usage=True
    )
    if args.adapter:
        model = PeftModel.from_pretrained(model, args.adapter)
        print(f"[adapter: {args.adapter}]")
    model.eval()
    ids = tokenizer(prompt, return_tensors="pt")["input_ids"]
    with torch.no_grad():
        out = model.generate(
            ids, max_new_tokens=args.max_new_tokens, do_sample=False,
            eos_token_id=tokenizer.eos_token_id,
            pad_token_id=tokenizer.pad_token_id,
        )
    print(tokenizer.decode(out[0][ids.shape[1]:], skip_special_tokens=True))


if __name__ == "__main__":
    main()
