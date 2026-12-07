#!/usr/bin/env python3
"""Train a LoRA adapter on the Amazon listing dataset (data/train.jsonl).

Plain PyTorch loop (no Trainer) so the whole pipeline is readable for a
beginner: tokenize prompt+completion, mask the prompt tokens in the
labels, train only the LoRA parameters, save the adapter.

Usage:
    python train.py --model Qwen/Qwen2.5-0.5B-Instruct --epochs 3
    python train.py --model distilgpt2 --epochs 3 --dtype float32
"""
import argparse
import json
import math
import os
import random
import time

import torch
from torch.utils.data import DataLoader, Dataset
from transformers import AutoModelForCausalLM, AutoTokenizer, get_linear_schedule_with_warmup
from peft import LoraConfig, get_peft_model


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="Qwen/Qwen2.5-0.5B-Instruct")
    p.add_argument("--train_file", default="data/train.jsonl")
    p.add_argument("--output_dir", default="adapter")
    p.add_argument("--epochs", type=int, default=3)
    p.add_argument("--lr", type=float, default=2e-4)
    p.add_argument("--batch", type=int, default=1)
    p.add_argument("--grad_accum", type=int, default=4)
    p.add_argument("--max_len", type=int, default=512)
    p.add_argument("--lora_r", type=int, default=8)
    p.add_argument("--lora_alpha", type=int, default=16)
    p.add_argument("--lora_dropout", type=float, default=0.05)
    p.add_argument("--dtype", default="bfloat16", choices=["bfloat16", "float32"])
    p.add_argument("--grad_checkpoint", type=int, default=1,
                   help="1 = gradient checkpointing on (less memory, slower); 0 = off (more memory, faster)")
    p.add_argument("--seed", type=int, default=42)
    return p.parse_args()


class ListingDataset(Dataset):
    def __init__(self, path, tokenizer, max_len):
        self.rows = []
        with open(path, encoding="utf-8") as f:
            for line in f:
                self.rows.append(json.loads(line))
        self.tokenizer = tokenizer
        self.max_len = max_len

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        row = self.rows[i]
        prompt_ids = self.tokenizer(row["prompt"], add_special_tokens=False)["input_ids"]
        comp_ids = self.tokenizer(row["completion"], add_special_tokens=False)["input_ids"]
        eos = self.tokenizer.eos_token_id
        input_ids = (prompt_ids + comp_ids + [eos])[: self.max_len]
        labels = ([-100] * len(prompt_ids) + comp_ids + [eos])[: self.max_len]
        return {"input_ids": input_ids, "labels": labels}


def collate(batch, pad_id):
    maxlen = max(len(b["input_ids"]) for b in batch)
    input_ids, labels, attn = [], [], []
    for b in batch:
        n = len(b["input_ids"])
        pad = maxlen - n
        input_ids.append(b["input_ids"] + [pad_id] * pad)
        labels.append(b["labels"] + [-100] * pad)
        attn.append([1] * n + [0] * pad)
    return {
        "input_ids": torch.tensor(input_ids, dtype=torch.long),
        "labels": torch.tensor(labels, dtype=torch.long),
        "attention_mask": torch.tensor(attn, dtype=torch.long),
    }


def main():
    args = parse_args()
    random.seed(args.seed)
    torch.manual_seed(args.seed)
    t0 = time.time()
    dtype = torch.bfloat16 if args.dtype == "bfloat16" else torch.float32

    print(f"Loading {args.model} ({args.dtype}) on CPU ...", flush=True)
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        args.model, dtype=dtype, low_cpu_mem_usage=True
    )
    model.config.use_cache = False
    if args.grad_checkpoint:
        model.gradient_checkpointing_enable()

    # LoRA: freeze the base model, train only low-rank adapter matrices.
    target = ["q_proj", "v_proj"] if "Qwen" in args.model else ["c_attn"]
    config = LoraConfig(
        r=args.lora_r,
        lora_alpha=args.lora_alpha,
        lora_dropout=args.lora_dropout,
        target_modules=target,
        task_type="CAUSAL_LM",
    )
    model = get_peft_model(model, config)
    # Gradient checkpointing + frozen base: the input embeddings need
    # requires_grad so gradients can flow back to the LoRA layers.
    model.enable_input_require_grads()
    model.print_trainable_parameters()
    n_trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    n_total = sum(p.numel() for p in model.parameters())
    print(f"trainable {n_trainable:,} / total {n_total:,} "
          f"({100 * n_trainable / n_total:.3f}%)", flush=True)

    ds = ListingDataset(args.train_file, tokenizer, args.max_len)
    loader = DataLoader(
        ds, batch_size=args.batch, shuffle=True,
        collate_fn=lambda b: collate(b, tokenizer.pad_token_id),
    )
    opt = torch.optim.AdamW(
        (p for p in model.parameters() if p.requires_grad), lr=args.lr
    )
    total_steps = len(loader) * args.epochs // args.grad_accum
    sched = get_linear_schedule_with_warmup(opt, int(0.05 * total_steps), total_steps)

    os.makedirs(args.output_dir, exist_ok=True)
    log_path = os.path.join(args.output_dir, "training_log.jsonl")
    model.train()
    step = 0
    micro = 0
    running = 0.0
    with open(log_path, "w", encoding="utf-8") as logf:
        for epoch in range(args.epochs):
            for batch in loader:
                out = model(**batch)
                loss = out.loss / args.grad_accum
                loss.backward()
                running += out.loss.item()
                micro += 1
                if micro % args.grad_accum == 0:
                    torch.nn.utils.clip_grad_norm_(
                        (p for p in model.parameters() if p.requires_grad), 1.0
                    )
                    opt.step()
                    sched.step()
                    opt.zero_grad(set_to_none=True)
                    step += 1
                    if step % 5 == 0:
                        avg = running / micro
                        rec = {"step": step, "epoch": epoch + 1, "loss": round(avg, 4)}
                        logf.write(json.dumps(rec) + "\n")
                        logf.flush()
                        print(f"step {step}/{total_steps} epoch {epoch+1} "
                              f"loss {avg:.4f} ({time.time()-t0:.0f}s)", flush=True)
                        running, micro = 0.0, 0
    model.save_pretrained(args.output_dir)
    tokenizer.save_pretrained(args.output_dir)
    elapsed = time.time() - t0
    meta = {
        "base_model": args.model,
        "dtype": args.dtype,
        "lora_r": args.lora_r,
        "lora_alpha": args.lora_alpha,
        "lora_dropout": args.lora_dropout,
        "target_modules": target,
        "epochs": args.epochs,
        "lr": args.lr,
        "batch": args.batch,
        "grad_accum": args.grad_accum,
        "max_len": args.max_len,
        "train_examples": len(ds),
        "trainable_params": n_trainable,
        "total_params": n_total,
        "trainable_pct": round(100 * n_trainable / n_total, 4),
        "training_seconds": round(elapsed, 1),
        "device": "CPU",
    }
    with open(os.path.join(args.output_dir, "training_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print(f"Done in {elapsed/60:.1f} min. Adapter saved to {args.output_dir}/")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
