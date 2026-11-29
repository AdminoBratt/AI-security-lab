"""Hardware check: what model can this computer run?

    python scripts/check_hardware.py           # look at this PC and suggest a model
    python scripts/check_hardware.py --write   # also put the suggestion into model.yaml

It reads your memory (RAM), processor (CPU) and graphics card (GPU, and its own
memory, VRAM), then works out how much memory is left for a model and lists the
open-weight models that fit. Works on Windows, Linux and macOS with plain Python:
nothing to install.

Rule of thumb it uses: a model "compressed" to 4 bits (the q4 versions Ollama
downloads by default) needs about its download size in memory, plus roughly
1 GB for its working memory (the context).
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL_YAML = ROOT / "model.yaml"
GB = 1024 ** 3


# ---- the model menu ----------------------------------------------------------
# Ollama tags, download size in GB (q4), and a plain note. All open-weight, all free.
# Qwen3 is first choice at each size: it handles tool calls (the agent's "hands") well.
@dataclass(frozen=True)
class Model:
    tag: str
    size_gb: float
    note: str


MODELS = [
    Model("qwen3:0.6b", 0.5, "tiny, only for checking the plumbing works"),
    Model("qwen3:1.7b", 1.4, "small and quick; good proof-of-concept model"),
    Model("llama3.2:3b", 2.0, "small, solid at following instructions"),
    Model("qwen3:4b", 2.6, "best small model for tool use"),
    Model("qwen2.5-coder:7b", 4.7, "reads code well"),
    Model("qwen3:8b", 5.2, "first 'real' size; the planned M3 baseline"),
    Model("qwen3:14b", 9.3, "noticeably smarter; needs a 12 GB+ graphics card"),
    Model("qwen3:30b", 19.0, "mixture-of-experts: big brain, fast for its size"),
    Model("qwen3:32b", 20.0, "strongest that fits a 24 GB graphics card"),
    Model("llama3.3:70b", 43.0, "very large; needs 48 GB+"),
]

CONTEXT_OVERHEAD_GB = 1.0
CPU_PICK_MAX_GB = 3.0   # on the CPU, suggest nothing bigger than qwen3:4b (speed)


# ---- what the computer has --------------------------------------------------
@dataclass
class GPU:
    name: str
    vram_gb: float | None = None   # None = unknown
    vendor: str = "other"          # nvidia / amd / intel / apple / other
    dedicated: bool = False        # its own memory, as opposed to sharing RAM


@dataclass
class Hardware:
    os: str
    cpu: str
    cores: int
    ram_gb: float
    gpus: list[GPU] = field(default_factory=list)
    wsl_memory_gb: float | None = None   # Windows only: Docker's memory limit from .wslconfig, if set


def wsl_memory_limit(path: Path | None = None) -> float | None:
    """Read `memory=6GB` from the user's .wslconfig, which caps Docker's memory on Windows."""
    path = path or Path.home() / ".wslconfig"
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None
    m = re.search(r"(?im)^\s*memory\s*=\s*([\d.]+)\s*(gb|mb|g|m)?\s*$", text)
    if not m:
        return None
    value = float(m.group(1))
    return value / 1024 if (m.group(2) or "gb").lower().startswith("m") else value


def _run(cmd: list[str], timeout: int = 15) -> str:
    if not shutil.which(cmd[0]):
        return ""
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)  # noqa: S603 (fixed commands)
        return out.stdout if out.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def _ram_gb() -> float:
    system = platform.system()
    if system == "Windows":
        import ctypes

        class MemoryStatus(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

        stat = MemoryStatus()
        stat.dwLength = ctypes.sizeof(MemoryStatus)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
        return stat.ullTotalPhys / GB
    if system == "Darwin":
        out = _run(["sysctl", "-n", "hw.memsize"])
        return int(out.strip()) / GB if out.strip().isdigit() else 0.0
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemTotal:"):
                return int(line.split()[1]) * 1024 / GB
    except OSError:
        pass
    return 0.0


def _cpu_name() -> str:
    system = platform.system()
    if system == "Windows":
        try:
            import winreg

            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
            return str(winreg.QueryValueEx(key, "ProcessorNameString")[0]).strip()
        except OSError:
            pass
    elif system == "Darwin":
        out = _run(["sysctl", "-n", "machdep.cpu.brand_string"]).strip()
        if out:
            return out
    else:
        try:
            for line in Path("/proc/cpuinfo").read_text().splitlines():
                if line.lower().startswith("model name"):
                    return line.split(":", 1)[1].strip()
        except OSError:
            pass
    return platform.processor() or "unknown"


def classify_gpu(name: str, vram_gb: float | None) -> GPU:
    """Decide vendor and whether a graphics chip has its own memory, from its name."""
    low = name.lower()
    if "nvidia" in low or "geforce" in low or "quadro" in low or "rtx" in low:
        return GPU(name, vram_gb, "nvidia", True)
    if "apple" in low:
        return GPU(name, vram_gb, "apple", False)
    if "amd" in low or "radeon" in low:
        dedicated = bool(re.search(r"\b(rx|pro w|vega 56|vega 64|radeon vii)\b", low))
        return GPU(name, vram_gb, "amd", dedicated)
    if "intel" in low or "iris" in low or "uhd" in low:
        # Arc A/B-series cards have their own memory; plain "Arc Graphics" is built in. Ollama uses neither.
        return GPU(name, vram_gb, "intel", bool(re.search(r"arc(\(tm\))? [ab]\d", low)))
    return GPU(name, vram_gb, "other", False)


def _nvidia_gpus() -> list[GPU]:
    out = _run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"])
    gpus = []
    for line in out.strip().splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) == 2 and parts[1].replace(".", "").isdigit():
            gpus.append(GPU(parts[0], float(parts[1]) / 1024, "nvidia", True))
    return gpus


def _other_gpus() -> list[GPU]:
    system = platform.system()
    names: list[tuple[str, float | None]] = []
    if system == "Windows":
        ps = ("Get-CimInstance Win32_VideoController | Select-Object Name,AdapterRAM | ConvertTo-Json -Compress")
        out = _run(["powershell", "-NoProfile", "-Command", ps], timeout=30)
        try:
            data = json.loads(out) if out.strip() else []
        except json.JSONDecodeError:
            data = []
        for item in data if isinstance(data, list) else [data]:
            ram = item.get("AdapterRAM")
            # Windows caps this number at 4 GB, so it is only a hint.
            names.append((str(item.get("Name", "")).strip(), ram / GB if isinstance(ram, (int, float)) and ram > 0 else None))
    elif system == "Darwin":
        out = _run(["system_profiler", "SPDisplaysDataType"], timeout=30)
        names += [(m.strip(), None) for m in re.findall(r"Chipset Model:\s*(.+)", out)]
    else:
        out = _run(["lspci"])
        names += [(line.split(":", 2)[-1].strip(), None) for line in out.splitlines()
                  if re.search(r"VGA|3D controller|Display controller", line)]
    return [classify_gpu(n, v) for n, v in names if n]


def detect() -> Hardware:
    gpus = _nvidia_gpus()
    seen = {g.name.lower() for g in gpus}
    gpus += [g for g in _other_gpus() if g.vendor != "nvidia" or g.name.lower() not in seen]
    system = {"Darwin": "macOS"}.get(platform.system(), platform.system())
    release = f"{system} {platform.release()}".strip()
    wsl = wsl_memory_limit() if system == "Windows" else None
    return Hardware(release, _cpu_name(), os.cpu_count() or 0, round(_ram_gb(), 1), gpus, wsl)


# ---- the advice ------------------------------------------------------------
@dataclass
class Advice:
    where: str              # "gpu" or "cpu"
    budget_gb: float        # memory available for the model
    reasons: list[str]
    fits: list[Model]
    stretch: list[Model]    # might fit after a tweak, or slowly
    pick: Model
    context_size: int


def advise(hw: Hardware) -> Advice:
    reasons: list[str] = []
    usable_gpu = [g for g in hw.gpus if g.dedicated and g.vendor in ("nvidia", "amd") and g.vram_gb]
    if usable_gpu:
        best = max(usable_gpu, key=lambda g: g.vram_gb or 0)
        where, budget = "gpu", best.vram_gb - 0.5
        reasons.append(f"Graphics card {best.name} has {best.vram_gb:.0f} GB of its own memory (VRAM). "
                       "The model runs there: fast.")
        if best.vendor == "amd":
            reasons.append("AMD cards work with Ollama on Linux and on recent Windows drivers; NVIDIA is the "
                           "smoothest path. If the model runs slowly, check `ollama ps` says GPU.")
    else:
        where = "cpu"
        if hw.gpus:
            names = ", ".join(g.name for g in hw.gpus)
            reasons.append(f"Graphics: {names}. This is built into the processor and shares the normal memory, "
                           "so Ollama cannot use it. The model runs on the processor (CPU): it works, just slowly.")
        else:
            reasons.append("No graphics card found. The model runs on the processor (CPU): it works, just slowly.")
        if hw.os.startswith("Windows"):
            # Docker Desktop runs containers in a small Linux VM (WSL2) that gets half the RAM by default,
            # unless .wslconfig says otherwise.
            vm = hw.wsl_memory_gb or hw.ram_gb / 2
            budget = vm - 1.0
            how = "your .wslconfig gives it" if hw.wsl_memory_gb else "by default it gets half your memory:"
            reasons.append(f"On Windows, Docker runs inside a small Linux helper (WSL2); {how} about "
                           f"{vm:.1f} of {hw.ram_gb:.1f} GB. About 1 GB of that goes to the sandbox itself.")
        elif hw.os.startswith("macOS"):
            budget = hw.ram_gb * 0.5 - 1.0
            reasons.append("On a Mac, Docker cannot use the Apple graphics chip, and gets part of the memory.")
        else:
            budget = hw.ram_gb - 3.0
            reasons.append("About 3 GB is kept back for the system and the sandbox.")

    budget = max(round(budget, 1), 0.0)
    need = lambda m: m.size_gb + CONTEXT_OVERHEAD_GB  # noqa: E731
    fits = [m for m in MODELS if need(m) <= budget]
    stretch = [m for m in MODELS if budget < need(m) <= budget + 2.5]
    if not fits:
        fits = [MODELS[0]]
        reasons.append("Memory is very tight: even the smallest model may struggle. Close other programs first.")
    # The biggest Qwen3 that fits: the strongest tool-user for the memory.
    # On the CPU, bigger than 4B fits but answers too slowly to be useful, so stop there.
    qwen = [m for m in fits if m.tag.startswith("qwen3:") and (where == "gpu" or m.size_gb <= CPU_PICK_MAX_GB)]
    pick = (qwen or fits)[-1]
    if where == "cpu" and any(m.size_gb > CPU_PICK_MAX_GB for m in fits):
        reasons.append("Bigger models fit in memory, but on a processor they answer very slowly "
                       "(minutes per step), so the suggestion stops at 4B.")
    context = 4096 if where == "cpu" or budget < 8 else (16384 if budget >= 20 else 8192)
    return Advice(where, budget, reasons, fits, stretch, pick, context)


def render(hw: Hardware, adv: Advice) -> str:
    lines = ["", "=== Hardware check ===", "",
             f"System     : {hw.os}",
             f"Processor  : {hw.cpu} ({hw.cores} threads)",
             f"Memory     : {hw.ram_gb:.1f} GB RAM"]
    if hw.gpus:
        for g in hw.gpus:
            vram = f", {g.vram_gb:.0f} GB VRAM" if g.vram_gb and g.dedicated else ""
            kind = "own memory" if g.dedicated else "built-in, shares RAM"
            lines.append(f"Graphics   : {g.name} ({kind}{vram})")
    else:
        lines.append("Graphics   : none found")
    lines += ["", "What that means:"] + [f"  - {r}" for r in adv.reasons]
    lines += ["", f"Memory left for a model: about {adv.budget_gb:.1f} GB (runs on the {adv.where.upper()})", "",
              "Models that fit (download size):"]
    for m in adv.fits:
        star = "  <- suggested" if m == adv.pick else ""
        lines.append(f"  {m.tag:<18} {m.size_gb:>5.1f} GB  {m.note}{star}")
    if adv.stretch:
        lines += ["", "Might fit with a tweak (close other programs, or give Docker more memory):"]
        lines += [f"  {m.tag:<18} {m.size_gb:>5.1f} GB  {m.note}" for m in adv.stretch]
    if adv.where == "cpu" and hw.os.startswith("Windows") and not hw.wsl_memory_gb:
        lines += ["", "Tip: to give Docker more memory, create C:\\Users\\<you>\\.wslconfig containing:",
                  "    [wsl2]", f"    memory={max(int(hw.ram_gb) - 3, 2)}GB",
                  "then run `wsl --shutdown` and restart Docker Desktop, and run this check again.",
                  "Leave about 3 GB for Windows itself."]
    lines += ["", "Put this in model.yaml (or re-run with --write to do it for you):", "",
              f"    name: {adv.pick.tag}", f"    context_size: {adv.context_size}", "",
              "Then download the model into the sandbox's model server:", "",
              f"    docker compose exec ollama ollama pull {adv.pick.tag}", ""]
    return "\n".join(lines)


def write_model_yaml(path: Path, name: str, context_size: int) -> None:
    """Change only the `name:` and `context_size:` lines, keeping the comments."""
    text = path.read_text(encoding="utf-8")
    for key, value in (("name", name), ("context_size", context_size)):
        text, n = re.subn(rf"(?m)^{key}:.*$", f"{key}: {value}", text)
        if n == 0:
            text = text.rstrip("\n") + f"\n{key}: {value}\n"
    path.write_text(text, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Suggest a model size for this computer.")
    p.add_argument("--write", action="store_true", help="write the suggestion into model.yaml")
    p.add_argument("--model-config", default=str(MODEL_YAML), help="which settings file --write changes")
    p.add_argument("--json", action="store_true", help="print machine-readable output instead")
    a = p.parse_args(argv)

    hw = detect()
    adv = advise(hw)
    if a.json:
        print(json.dumps({"hardware": {**hw.__dict__, "gpus": [g.__dict__ for g in hw.gpus]},
                          "where": adv.where, "budget_gb": adv.budget_gb, "suggested": adv.pick.tag,
                          "context_size": adv.context_size, "fits": [m.tag for m in adv.fits]}, indent=2))
    else:
        print(render(hw, adv))
    if a.write:
        write_model_yaml(Path(a.model_config), adv.pick.tag, adv.context_size)
        print(f"Wrote name: {adv.pick.tag} and context_size: {adv.context_size} to {a.model_config}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
