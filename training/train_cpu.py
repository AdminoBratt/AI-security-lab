"""Train a LoRA adapter on the CPU. Works on any PC: no NVIDIA card needed (AMD, Intel, laptop).

This is the proof-of-concept route: slow, but it proves the whole loop (proven runs -> dataset ->
adapter -> load it back). For real training on a rented NVIDIA GPU use train_qlora.py instead.

  pip install -r training/requirements-cpu.txt
  python training/train_cpu.py --base Qwen/Qwen3-0.6B --data training/data --out training/outputs/poc-v1
  python training/train_cpu.py ... --merge      # also save base+adapter as one model, ready for Ollama

What it does:
  1. Loads the base model in full precision (CPUs can't do the 4-bit trick QLoRA uses).
  2. Adds small LoRA adapter weights; only those are trained.
  3. Trains on train.jsonl (the rows prepare_dataset.py writes), prints the loss on test.jsonl.
  4. Saves the adapter (a few MB, the portable part), and with --merge a full model folder.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def encode(tokenizer, row: dict, max_len: int) -> list[int]:
    # The model's own chat template renders the tool list and tool calls, same as train_qlora.py.
    text = tokenizer.apply_chat_template(row["messages"], tools=row.get("tools"), tokenize=False)
    # shortcut: long runs are cut to max_len (the end is lost), fine for the PoC; raise --max-seq-len with more RAM.
    return tokenizer(text, add_special_tokens=False)["input_ids"][:max_len]


def train(base: str, data: Path, out: Path, *, max_seq_len: int = 1024, rank: int = 8, epochs: int = 1,
          lr: float = 2e-4, max_steps: int = 0, merge: bool = False) -> Path:
    """Train an adapter and save it to out/adapter (plus out/merged with merge=True). Returns the adapter path."""
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer

    torch.manual_seed(42)
    tokenizer = AutoTokenizer.from_pretrained(base)
    model = AutoModelForCausalLM.from_pretrained(base, dtype=torch.float32)
    model = get_peft_model(model, LoraConfig(r=rank, lora_alpha=rank, target_modules="all-linear",
                                             task_type="CAUSAL_LM"))
    model.print_trainable_parameters()

    train_ids = [encode(tokenizer, r, max_seq_len) for r in rows(data / "train.jsonl")]
    if not train_ids:
        raise SystemExit(f"No training rows in {data / 'train.jsonl'}. Run training/prepare_dataset.py first.")
    test_ids = [encode(tokenizer, r, max_seq_len) for r in rows(data / "test.jsonl")]

    def loss_of(ids: list[int]):
        t = torch.tensor([ids])
        return model(input_ids=t, labels=t).loss

    # One example at a time: no padding, lowest memory. Plenty for a PoC-sized dataset.
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=lr)
    model.train()
    step = 0
    for epoch in range(epochs):
        for ids in train_ids:
            loss = loss_of(ids)
            loss.backward()
            opt.step()
            opt.zero_grad()
            step += 1
            print(f"epoch {epoch + 1} step {step} loss {loss.item():.4f}", flush=True)
            if max_steps and step >= max_steps:
                break
        if max_steps and step >= max_steps:
            break

    if test_ids:
        model.eval()
        with torch.no_grad():
            print(f"test loss {sum(loss_of(i).item() for i in test_ids) / len(test_ids):.4f}")

    adapter_dir = out / "adapter"
    model.save_pretrained(str(adapter_dir))
    tokenizer.save_pretrained(str(adapter_dir))
    print(f"Saved LoRA adapter to {adapter_dir}")

    if merge:
        merged_dir = out / "merged"
        model.merge_and_unload().save_pretrained(str(merged_dir))
        tokenizer.save_pretrained(str(merged_dir))
        print(f"Saved merged model to {merged_dir}. Next: load it into Ollama, see training/Modelfile.example.")
    return adapter_dir


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--base", default="Qwen/Qwen3-0.6B",
                   help="Hugging Face model id or local folder. Keep it small on CPU (0.6B to 1.7B)")
    p.add_argument("--data", type=Path, default=Path("training/data"))
    p.add_argument("--out", type=Path, default=Path("training/outputs/poc-v1"))
    p.add_argument("--max-seq-len", type=int, default=1024)
    p.add_argument("--rank", type=int, default=8, help="LoRA rank: small is fine for a PoC")
    p.add_argument("--epochs", type=int, default=1)
    p.add_argument("--lr", type=float, default=2e-4)
    p.add_argument("--max-steps", type=int, default=0, help="stop after this many examples (0 = no limit)")
    p.add_argument("--merge", action="store_true", help="also save base+adapter merged, for Ollama")
    a = p.parse_args(argv)
    train(a.base, a.data, a.out, max_seq_len=a.max_seq_len, rank=a.rank, epochs=a.epochs, lr=a.lr,
          max_steps=a.max_steps, merge=a.merge)


if __name__ == "__main__":
    main()
