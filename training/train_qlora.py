"""Fine-tune an open model with QLoRA using Unsloth. RUN THIS ON THE HOME PC.

Needs an NVIDIA GPU and the packages in training/requirements.txt.

  python training/train_qlora.py --base unsloth/Qwen3-8B-unsloth-bnb-4bit \
      --data training/data --out training/outputs/sec-qwen3-8b-v1

What it does:
  1. Loads the base model in 4-bit (this is the "Q" in QLoRA, it saves memory).
  2. Adds small LoRA adapter weights; only those are trained.
  3. Trains on training/data/train.jsonl, checks loss on test.jsonl.
  4. Saves the adapter, and a GGUF file that Ollama can run.

Library APIs move fast. If a call here fails, check the current Unsloth docs/notebooks;
the overall steps stay the same.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--base", default="unsloth/Qwen3-8B-unsloth-bnb-4bit",
                   help="Hugging Face model id (pick a size that fits your VRAM, see docs/GETTING_STARTED.md)")
    p.add_argument("--data", type=Path, default=Path("training/data"))
    p.add_argument("--out", type=Path, default=Path("training/outputs/sec-model-v1"))
    p.add_argument("--max-seq-len", type=int, default=4096)
    p.add_argument("--rank", type=int, default=16, help="LoRA rank: 16 to 64")
    p.add_argument("--epochs", type=float, default=2)
    p.add_argument("--lr", type=float, default=2e-4)
    p.add_argument("--batch", type=int, default=2)
    p.add_argument("--grad-accum", type=int, default=4)
    p.add_argument("--gguf-quant", default="q4_k_m", help="GGUF quantization for Ollama; 'none' to skip")
    a = p.parse_args()

    # Imported here so `--help` works on PCs without a GPU.
    from datasets import Dataset
    from trl import SFTConfig, SFTTrainer
    from unsloth import FastLanguageModel

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=a.base, max_seq_length=a.max_seq_len, load_in_4bit=True)
    model = FastLanguageModel.get_peft_model(
        model,
        r=a.rank,
        lora_alpha=a.rank,
        lora_dropout=0,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        use_gradient_checkpointing="unsloth",
        random_state=42,
    )

    # Read the rows with plain json: each run's tool calls have different arguments, which trips up
    # load_dataset's column guessing. The model's own chat template renders the tool calls and tool list.
    def texts(name: str) -> Dataset:
        rows = [json.loads(line) for line in (a.data / name).read_text(encoding="utf-8").splitlines() if line.strip()]
        return Dataset.from_list([{"text": tokenizer.apply_chat_template(
            r["messages"], tools=r.get("tools"), tokenize=False)} for r in rows])

    ds = {"train": texts("train.jsonl"), "test": texts("test.jsonl")}

    trainer = SFTTrainer(
        model=model,
        processing_class=tokenizer,
        train_dataset=ds["train"],
        eval_dataset=ds["test"],
        args=SFTConfig(
            output_dir=str(a.out / "checkpoints"),
            dataset_text_field="text",
            max_seq_length=a.max_seq_len,
            per_device_train_batch_size=a.batch,
            gradient_accumulation_steps=a.grad_accum,
            num_train_epochs=a.epochs,
            learning_rate=a.lr,
            lr_scheduler_type="cosine",
            warmup_ratio=0.03,
            optim="adamw_8bit",
            logging_steps=10,
            eval_strategy="epoch",
            save_strategy="epoch",
            bf16=True,
            report_to="none",
            seed=42,
        ),
    )
    trainer.train()

    adapter_dir = a.out / "adapter"
    model.save_pretrained(str(adapter_dir))
    tokenizer.save_pretrained(str(adapter_dir))
    print(f"Saved LoRA adapter to {adapter_dir}")

    if a.gguf_quant != "none":
        gguf_dir = a.out / "gguf"
        model.save_pretrained_gguf(str(gguf_dir), tokenizer, quantization_method=a.gguf_quant)
        print(f"Saved GGUF to {gguf_dir}. Next: see training/Modelfile.example to load it into Ollama.")


if __name__ == "__main__":
    main()
