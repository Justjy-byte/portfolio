#!/usr/bin/env python3
"""Before/after evaluation: base model vs LoRA model, same prompts.

Scoring rubric (5 points per prompt, all mechanical and stated here):
  1. Output starts with a "Title:" line.
  2. A "Key Features:" section with exactly 5 numbered bullets (1.-5.).
  3. A "Description:" section with at least 30 characters of text.
  4. At least 2 content words from the input keywords appear in the output.
  5. Title line is <= 200 chars AND the output contains no second
     "Title:" line (no rambling / repeating the task).

Usage:
    python eval.py --model Qwen/Qwen2.5-0.5B-Instruct --adapter adapter
    python eval.py --model distilgpt2 --adapter adapter --max_new_tokens 200
"""
import argparse
import json
import os
import re
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

STOPWORDS = {
    "a", "an", "the", "and", "or", "for", "with", "inch", "set", "pack",
    "oz", "ft", "lbs", "mm", "cm", "men", "women", "adults", "kids",
}


def content_words(keywords):
    words = re.findall(r"[a-z]+", keywords.lower())
    return {w for w in words if w not in STOPWORDS and len(w) > 2}


def score_output(output, keywords):
    text = output.strip()
    score = 0
    details = {}
    # 1. Title line
    m = re.search(r"^Title:\s*(.+)$", text, re.M)
    details["has_title"] = bool(m)
    if m:
        score += 1
    # 2. exactly 5 numbered bullets under Key Features
    bullets = re.findall(r"^[1-5]\.\s", text, re.M)
    details["n_bullets"] = len(bullets)
    details["has_features"] = "Key Features:" in text and len(bullets) == 5
    if details["has_features"]:
        score += 1
    # 3. Description with >= 30 chars
    dm = re.search(r"Description:\s*(.+)", text, re.S)
    details["desc_len"] = len(dm.group(1).strip()) if dm else 0
    if dm and len(dm.group(1).strip()) >= 30:
        score += 1
    # 4. at least 2 keyword content words appear
    cw = content_words(keywords)
    low = text.lower()
    hits = [w for w in cw if w in low]
    details["keyword_hits"] = hits
    if len(hits) >= 2:
        score += 1
    # 5. title <= 200 chars and no second Title line
    n_titles = len(re.findall(r"^Title:", text, re.M))
    details["n_titles"] = n_titles
    if m and len(m.group(1)) <= 200 and n_titles == 1:
        score += 1
    return score, details


@torch.no_grad()
def generate(model, tokenizer, prompt, max_new_tokens):
    ids = tokenizer(prompt, return_tensors="pt")["input_ids"]
    out = model.generate(
        ids, max_new_tokens=max_new_tokens, do_sample=False,
        eos_token_id=tokenizer.eos_token_id, pad_token_id=tokenizer.pad_token_id,
    )
    gen = out[0][ids.shape[1]:]
    return tokenizer.decode(gen, skip_special_tokens=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="Qwen/Qwen2.5-0.5B-Instruct")
    p.add_argument("--adapter", default="adapter")
    p.add_argument("--eval_file", default="data/eval.jsonl")
    p.add_argument("--out", default="eval_results.json")
    p.add_argument("--max_new_tokens", type=int, default=220)
    p.add_argument("--dtype", default="bfloat16", choices=["bfloat16", "float32"])
    args = p.parse_args()
    dtype = torch.bfloat16 if args.dtype == "bfloat16" else torch.float32

    eval_rows = [json.loads(l) for l in open(args.eval_file, encoding="utf-8")]
    progress_file = "eval_progress.jsonl"
    results = []
    done = set()
    if os.path.exists(progress_file):
        for l in open(progress_file, encoding="utf-8"):
            r = json.loads(l)
            results.append(r)
            done.add((r["model"], r["keywords"]))
        print(f"Resuming: {len(results)} generations already done.", flush=True)

    def record(result):
        results.append(result)
        done.add((result["model"], result["keywords"]))
        with open(progress_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(result, ensure_ascii=False) + "\n")

    print(f"Loading base {args.model} ...", flush=True)
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    base = AutoModelForCausalLM.from_pretrained(
        args.model, dtype=dtype, low_cpu_mem_usage=True
    )
    base.eval()

    for i, row in enumerate(eval_rows):
        if ("base", row["keywords"]) in done:
            continue
        prompt = row["prompt"]
        print(f"[{i+1}/{len(eval_rows)}] base ...", flush=True)
        out_base = generate(base, tokenizer, prompt, args.max_new_tokens)
        s_base, d_base = score_output(out_base, row["keywords"])
        record({
            "keywords": row["keywords"], "model": "base",
            "score": s_base, "details": d_base, "output": out_base,
        })
    del base
    print(f"Loading LoRA adapter from {args.adapter} ...", flush=True)
    model = AutoModelForCausalLM.from_pretrained(
        args.model, dtype=dtype, low_cpu_mem_usage=True
    )
    model = PeftModel.from_pretrained(model, args.adapter)
    model.eval()
    for i, row in enumerate(eval_rows):
        if ("lora", row["keywords"]) in done:
            continue
        prompt = row["prompt"]
        print(f"[{i+1}/{len(eval_rows)}] lora ...", flush=True)
        out_lora = generate(model, tokenizer, prompt, args.max_new_tokens)
        s_lora, d_lora = score_output(out_lora, row["keywords"])
        record({
            "keywords": row["keywords"], "model": "lora",
            "score": s_lora, "details": d_lora, "output": out_lora,
        })

    base_scores = [r["score"] for r in results if r["model"] == "base"]
    lora_scores = [r["score"] for r in results if r["model"] == "lora"]
    summary = {
        "n_prompts": len(eval_rows),
        "base_done": len(base_scores),
        "lora_done": len(lora_scores),
        "base_total": sum(base_scores),
        "lora_total": sum(lora_scores),
        "max_total": 5 * len(eval_rows),
        "base_mean": round(sum(base_scores) / len(base_scores), 2) if base_scores else None,
        "lora_mean": round(sum(lora_scores) / len(lora_scores), 2) if lora_scores else None,
        "base_format_ok": sum(1 for r in results if r["model"] == "base" and r["details"]["has_features"]),
        "lora_format_ok": sum(1 for r in results if r["model"] == "lora" and r["details"]["has_features"]),
    }
    print(json.dumps(summary, indent=2))
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "results": results}, f, indent=2, ensure_ascii=False)
    print(f"Saved to {args.out}")


if __name__ == "__main__":
    main()
