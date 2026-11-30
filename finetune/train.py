"""LoRA fine-tune on rendered workbench prompts.

Completion-only loss: the system prompt and the note are context, the JSON (or
the rewritten message) is what the model is graded on. The base is frozen and
the adapter is saved on its own — nothing is merged here, so a run that never
converged can be thrown away.

Checkpoints every few steps (state.json next to the adapter), and `--resume`
continues where a crash left off.

    OMP_NUM_THREADS=6 nice -n 10 .venv/bin/python train.py \
        --data work/render_all.jsonl --base work/base --out work/adapter \
        --rank 16 --alpha 32 --epochs 2 --batch 2 --accum 8 --max-len 768
"""

import argparse
import json
import math
import os
import random
import time

import torch
from peft import LoraConfig, PeftModel, get_peft_model
from torch.utils.data import DataLoader, Dataset
from transformers import AutoModelForCausalLM, AutoTokenizer

IGNORE = -100


class Examples(Dataset):
    def __init__(self, path: str, split: str, tokenizer, max_len: int):
        self.items = []
        for line in open(path):
            row = json.loads(line)
            if row.get("split") != split:
                continue
            prompt = tokenizer(row["prompt"], add_special_tokens=False)["input_ids"]
            answer = tokenizer(row["completion"], add_special_tokens=False)["input_ids"]
            ids = (prompt + answer)[:max_len]
            labels = [IGNORE] * min(len(prompt), max_len) + answer[: max(0, max_len - len(prompt))]
            self.items.append({"ids": ids, "labels": labels})

        lengths = [len(item["ids"]) for item in self.items]
        longest = max(lengths) if lengths else 0
        print(f"{split}: {len(self.items)} rows, longest {longest} tokens")

    def __len__(self) -> int:
        return len(self.items)

    def __getitem__(self, index: int):
        return self.items[index]


def collate(batch, pad_id: int):
    width = max(len(item["ids"]) for item in batch)
    ids = torch.full((len(batch), width), pad_id, dtype=torch.long)
    labels = torch.full((len(batch), width), IGNORE, dtype=torch.long)
    mask = torch.zeros((len(batch), width), dtype=torch.long)
    for i, item in enumerate(batch):
        n = len(item["ids"])
        ids[i, :n] = torch.tensor(item["ids"])
        labels[i, :n] = torch.tensor(item["labels"])
        mask[i, :n] = 1
    return ids, labels, mask


def evaluate(model, loader) -> tuple[float, int]:
    model.eval()
    total, tokens = 0.0, 0
    with torch.no_grad():
        for ids, labels, mask in loader:
            ids, labels, mask = ids.cuda(), labels.cuda(), mask.cuda()
            out = model(input_ids=ids, attention_mask=mask, labels=labels)
            n = int((labels != IGNORE).sum())
            total += float(out.loss.detach()) * n
            tokens += n
    model.train()
    return total / max(tokens, 1), tokens


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--base", required=True, help="local HF checkpoint directory")
    ap.add_argument("--out", required=True)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--batch", type=int, default=2)
    ap.add_argument("--accum", type=int, default=8)
    ap.add_argument("--max-len", type=int, default=768)
    ap.add_argument("--seed", type=int, default=17)
    ap.add_argument("--save-every", type=int, default=20)
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    torch.manual_seed(args.seed)
    random.seed(args.seed)
    torch.set_num_threads(int(os.environ.get("TRAIN_THREADS", "6")))

    state_path = os.path.join(args.out, "state.json")
    state = {"epoch": 0, "batch": 0, "step": 0, "best": float("inf")}
    if args.resume and os.path.exists(state_path):
        state = json.load(open(state_path))
        print(f"resuming at epoch {state['epoch']} batch {state['batch']} step {state['step']}")

    tokenizer = AutoTokenizer.from_pretrained(args.base)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(args.base, dtype=torch.float16,
                                                 device_map={"": 0})
    model.config.use_cache = False
    if state["step"]:
        model = PeftModel.from_pretrained(model, args.out, is_trainable=True)
    else:
        model = get_peft_model(model, LoraConfig(
            r=args.rank, lora_alpha=args.alpha, lora_dropout=0.05, bias="none",
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
            task_type="CAUSAL_LM",
        ))
    model.print_trainable_parameters()

    train_set = Examples(args.data, "train", tokenizer, args.max_len)
    val_set = Examples(args.data, "val", tokenizer, args.max_len)
    val_loader = DataLoader(val_set, batch_size=args.batch,
                            collate_fn=lambda b: collate(b, tokenizer.pad_token_id))

    optimiser = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad],
                                  lr=args.lr, weight_decay=0.0)
    steps_per_epoch = math.ceil(len(train_set) / args.batch / args.accum)
    total_steps = steps_per_epoch * args.epochs
    warmup = max(1, int(total_steps * 0.05))

    def lr_at(step: int) -> float:
        if step < warmup:
            return args.lr * (step + 1) / warmup
        progress = (step - warmup) / max(1, total_steps - warmup)
        return args.lr * 0.5 * (1 + math.cos(math.pi * progress))

    def save(epoch: int, batch: int) -> None:
        model.save_pretrained(args.out)
        state.update({"epoch": epoch, "batch": batch})
        with open(state_path, "w") as f:
            json.dump(state, f)

    best = state["best"]
    step = state["step"]
    started = time.time()

    for epoch in range(state["epoch"], args.epochs):
        generator = torch.Generator().manual_seed(args.seed + epoch)
        loader = DataLoader(train_set, batch_size=args.batch, shuffle=True,
                            generator=generator,
                            collate_fn=lambda b: collate(b, tokenizer.pad_token_id))
        skip = state["batch"] if epoch == state["epoch"] else 0
        running, seen = 0.0, 0
        optimiser.zero_grad()
        for i, (ids, labels, mask) in enumerate(loader):
            if i < skip:
                continue
            ids, labels, mask = ids.cuda(), labels.cuda(), mask.cuda()
            out = model(input_ids=ids, attention_mask=mask, labels=labels)
            (out.loss / args.accum).backward()
            running += float(out.loss.detach())
            seen += 1
            if (i + 1) % args.accum == 0 or i + 1 == len(loader):
                for group in optimiser.param_groups:
                    group["lr"] = lr_at(step)
                torch.nn.utils.clip_grad_norm_(
                    [p for p in model.parameters() if p.requires_grad], 1.0)
                optimiser.step()
                optimiser.zero_grad()
                step += 1
                print(f"epoch {epoch+1} step {step}/{total_steps} "
                      f"loss {running/seen:.4f} lr {lr_at(step):.2e}", flush=True)
                running, seen = 0.0, 0
                if step % args.save_every == 0:
                    save(epoch, i + 1)

        val_loss, n = evaluate(model, val_loader)
        print(f"epoch {epoch+1} val_loss {val_loss:.4f} over {n} tokens "
              f"({time.time()-started:.0f}s)", flush=True)
        state["best"] = min(best, val_loss)
        best = state["best"]
        save(epoch + 1, 0)

    print(f"done, best val {best:.4f}, {time.time()-started:.0f}s", flush=True)


if __name__ == "__main__":
    main()
