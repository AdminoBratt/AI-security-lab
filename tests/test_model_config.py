"""model.yaml picks the model; the hardware check suggests one that fits."""
import json

import pytest

import scripts.check_hardware as hwc
from agent.llm import LLMClient
from agent.model_config import DEFAULT_PATH, load


def test_repo_model_yaml_loads():
    cfg = load(DEFAULT_PATH, env={})
    assert cfg.name and cfg.backend in ("ollama", "openai")


def test_precedence_file_then_env_then_flag(tmp_path):
    f = tmp_path / "model.yaml"
    f.write_text("name: from-file\ncontext_size: 2048\n")
    assert load(f, env={}).name == "from-file"
    assert load(f, env={"LLM_MODEL": "from-env"}).name == "from-env"
    assert load(f, env={"LLM_MODEL": "from-env"}, name="from-flag").name == "from-flag"
    assert load(f, env={"LLM_MODEL": ""}).name == "from-file"      # empty env var = not set
    assert load(f, env={"LLM_CONTEXT_SIZE": "8192"}).context_size == 8192


def test_bad_settings_are_rejected(tmp_path):
    f = tmp_path / "model.yaml"
    f.write_text("name: x\nbackend: paid-cloud\n")
    with pytest.raises(ValueError):
        load(f, env={})
    f.write_text("name: x\nmodle: typo\n")
    with pytest.raises(ValueError, match="unknown"):
        load(f, env={})


def test_ollama_backend_sends_context_and_normalises_tool_calls(tmp_path, monkeypatch):
    f = tmp_path / "model.yaml"
    f.write_text("name: qwen3:1.7b\nbackend: ollama\nbase_url: http://ollama:11434/v1\ncontext_size: 4096\n")
    sent = {}

    class Resp:
        status_code = 200
        text = ""

        def raise_for_status(self):
            pass

        def json(self):
            return {"message": {"role": "assistant", "content": "", "tool_calls": [
                {"function": {"name": "http_request", "arguments": {"url": "http://juice-shop:3000/"}}}]}}

    def fake_post(url, json=None, timeout=None):
        sent.update(url=url, payload=json)
        return Resp()

    monkeypatch.setattr("agent.llm.requests.post", fake_post)
    reply = LLMClient(load(f, env={})).chat([{"role": "user", "content": "hi"}], tools=[{"type": "function"}])
    assert sent["url"] == "http://ollama:11434/api/chat"
    assert sent["payload"]["options"]["num_ctx"] == 4096 and sent["payload"]["model"] == "qwen3:1.7b"
    call = reply["tool_calls"][0]
    assert call["id"] and call["function"]["name"] == "http_request"


def test_openai_backend_uses_v1(tmp_path):
    f = tmp_path / "model.yaml"
    f.write_text("name: m\nbackend: openai\nbase_url: http://llama:8080\n")
    assert LLMClient(load(f, env={})).base_url == "http://llama:8080/v1"


def test_openai_drops_temperature_when_model_rejects_it(tmp_path, monkeypatch):
    f = tmp_path / "model.yaml"
    f.write_text("name: claude-sonnet-5-5\nbackend: openai\nbase_url: http://gw:8890\n")
    calls = []

    class Resp:
        def __init__(self, status, text=""):
            self.status_code, self.text, self.ok = status, text, status == 200

        def json(self):
            return {"choices": [{"message": {"role": "assistant", "content": "ok"}}]}

    def fake_post(url, json=None, timeout=None):
        calls.append(dict(json))  # snapshot: the client reuses one payload dict across the retry
        if len(calls) == 1:
            return Resp(400, '{"error":{"message":"`temperature` is deprecated for this model."}}')
        return Resp(200)

    monkeypatch.setattr("agent.llm.requests.post", fake_post)
    client = LLMClient(load(f, env={}))
    assert client.chat([{"role": "user", "content": "hi"}])["content"] == "ok"
    assert "temperature" in calls[0] and "temperature" not in calls[1]  # rejected, then retried without it
    client.chat([{"role": "user", "content": "again"}])
    assert "temperature" not in calls[2]  # learned once: not sent again this run


# ---- hardware check ------------------------------------------------------------

def laptop():
    """Admino's laptop: Windows 10, i5-1135G7, 8 GB RAM, Intel Iris Xe (built-in)."""
    return hwc.Hardware("Windows 10", "Intel Core i5-1135G7", 8, 7.8,
                        [hwc.classify_gpu("Intel(R) Iris(R) Xe Graphics", 1.0)])


def test_8gb_windows_laptop_gets_small_cpu_model():
    adv = hwc.advise(laptop())
    assert adv.where == "cpu"
    assert adv.pick.tag in ("qwen3:1.7b", "qwen3:0.6b")
    assert adv.context_size == 4096
    assert "wslconfig" in hwc.render(laptop(), adv)


def test_big_cpu_box_still_suggests_at_most_4b():
    adv = hwc.advise(hwc.Hardware("Linux", "x", 32, 64.0, []))
    assert adv.pick.tag == "qwen3:4b"


def test_nvidia_gpu_sizes_by_vram():
    for vram, expect in ((6, "qwen3:4b"), (8, "qwen3:8b"), (12, "qwen3:14b"), (24, "qwen3:32b")):
        hw = hwc.Hardware("Windows 11", "x", 16, 32.0, [hwc.GPU("NVIDIA GeForce RTX", vram, "nvidia", True)])
        adv = hwc.advise(hw)
        assert adv.where == "gpu" and adv.pick.tag == expect, (vram, adv.pick.tag)


def test_gpu_classification():
    assert not hwc.classify_gpu("Intel(R) Iris(R) Xe Graphics", None).dedicated
    assert hwc.classify_gpu("NVIDIA GeForce RTX 4070", None).dedicated
    assert hwc.classify_gpu("AMD Radeon RX 7800 XT", None).dedicated
    assert not hwc.classify_gpu("AMD Radeon(TM) Graphics", None).dedicated


def test_write_keeps_comments(tmp_path):
    f = tmp_path / "model.yaml"
    f.write_text("# keep me\nname: old\ncontext_size: 8192\nbackend: ollama\n")
    hwc.write_model_yaml(f, "qwen3:1.7b", 4096)
    text = f.read_text()
    assert "# keep me" in text and "name: qwen3:1.7b" in text and "context_size: 4096" in text
    assert load(f, env={}).name == "qwen3:1.7b"


def test_cli_runs_on_this_machine(capsys):
    assert hwc.main(["--json"]) == 0
    assert "suggested" in json.loads(capsys.readouterr().out)


def test_wslconfig_raises_the_budget(tmp_path):
    cfg = tmp_path / ".wslconfig"
    cfg.write_text("[wsl2]\nmemory=5GB\n")
    assert hwc.wsl_memory_limit(cfg) == 5.0
    hw = laptop()
    hw.wsl_memory_gb = 5.0
    adv = hwc.advise(hw)
    assert adv.budget_gb == 4.0 and adv.pick.tag == "qwen3:4b"
