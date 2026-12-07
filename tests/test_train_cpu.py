"""CPU trainer smoke test: really trains a LoRA adapter, saves it, merges it, and loads both back.

Fully offline: the model and tokenizer are tiny random ones built here, so no download is needed.
Skipped where torch/transformers/peft aren't installed; CI's `cpu-training` job installs them.
"""

from __future__ import annotations

import json

import pytest

torch = pytest.importorskip("torch")
pytest.importorskip("peft")
transformers = pytest.importorskip("transformers")

from training import train_cpu  # noqa: E402

TEMPLATE = ("{% if tools %}<tools>{{ tools | tojson }}{% endif %}"
            "{% for m in messages %}<{{ m.role }}>{{ m.content or '' }}"
            "{% if m.tool_calls %}{{ m.tool_calls | tojson }}{% endif %}{% endfor %}")

ROW = {  # the shape prepare_dataset.py writes for a proven run
    "tools": [{"type": "function", "function": {"name": "http_request", "parameters": {"type": "object"}}}],
    "messages": [
        {"role": "system", "content": "You are a security testing assistant."},
        {"role": "user", "content": "Assess juice-shop"},
        {"role": "assistant", "content": "", "tool_calls": [{"type": "function", "function": {
            "name": "http_request", "arguments": {"url": "http://juice-shop:3000/rest/user/login"}}}]},
        {"role": "tool", "name": "http_request", "content": "200 OK token"},
        {"role": "assistant", "content": "Logged in as admin with SQL injection."},
    ],
}


@pytest.fixture
def tiny_base(tmp_path):
    from tokenizers import Tokenizer, models, pre_tokenizers, trainers

    tok = Tokenizer(models.BPE(unk_token="<unk>"))
    tok.pre_tokenizer = pre_tokenizers.ByteLevel()
    tok.train_from_iterator([json.dumps(ROW)] * 5, trainers.BpeTrainer(
        vocab_size=300, special_tokens=["<unk>", "<eos>"], initial_alphabet=pre_tokenizers.ByteLevel.alphabet()))
    tokenizer = transformers.PreTrainedTokenizerFast(tokenizer_object=tok, unk_token="<unk>", eos_token="<eos>",
                                                     pad_token="<eos>")
    tokenizer.chat_template = TEMPLATE
    cfg = transformers.Qwen3Config(vocab_size=len(tokenizer), hidden_size=32, intermediate_size=64,
                                   num_hidden_layers=2, num_attention_heads=4, num_key_value_heads=2,
                                   head_dim=8, max_position_embeddings=512)
    base = tmp_path / "base"
    transformers.Qwen3ForCausalLM(cfg).save_pretrained(base)
    tokenizer.save_pretrained(base)
    return base


def test_trains_saves_and_loads_adapter(tiny_base, tmp_path):
    from peft import PeftModel

    data = tmp_path / "data"
    data.mkdir()
    (data / "train.jsonl").write_text(json.dumps(ROW) + "\n" + json.dumps(ROW) + "\n")
    (data / "test.jsonl").write_text(json.dumps(ROW) + "\n")
    out = tmp_path / "out"

    adapter = train_cpu.train(str(tiny_base), data, out, max_seq_len=256, epochs=3, lr=1e-2, merge=True)

    assert (adapter / "adapter_config.json").exists()
    base = transformers.AutoModelForCausalLM.from_pretrained(tiny_base)
    model = PeftModel.from_pretrained(base, adapter)
    # Training moved the adapter off its starting point (LoRA B weights start at zero).
    assert any(p.abs().sum() > 0 for n, p in model.named_parameters() if "lora_B" in n)

    merged = transformers.AutoModelForCausalLM.from_pretrained(out / "merged")
    ids = torch.tensor([[1, 2, 3]])
    with torch.no_grad():
        assert torch.allclose(model(ids).logits, merged(ids).logits, atol=1e-4)


def test_no_rows_stops_with_a_clear_message(tiny_base, tmp_path):
    with pytest.raises(SystemExit, match="prepare_dataset"):
        train_cpu.train(str(tiny_base), tmp_path, tmp_path / "out")
