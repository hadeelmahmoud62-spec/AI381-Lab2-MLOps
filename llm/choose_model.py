"""Detect local hardware, select the lab model, and write llm/.env."""
from __future__ import annotations
import os, platform, shutil, subprocess
from pathlib import Path
import httpx
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
def choose_model() -> str:
    preferred = os.getenv("OLLAMA_MODEL", "").strip()
    try:
        response = httpx.get(f"{OLLAMA_URL.rstrip('/')}/api/tags", timeout=2.0)
        response.raise_for_status()
        models = [item.get("name", "") for item in response.json().get("models", [])]
        if preferred and any(m == preferred or m.startswith(preferred + ":") for m in models):
            return next(m for m in models if m == preferred or m.startswith(preferred + ":"))
        if models: return sorted(models)[0]
    except (httpx.HTTPError, ValueError, KeyError): pass
    return preferred or "qwen2.5:3b"
def detect_hardware() -> tuple[str, str]:
    system, machine = platform.system(), platform.machine().lower()
    if shutil.which("nvidia-smi"): return "NVIDIA GPU", "qwen3:4b-instruct"
    if system == "Darwin" and machine in {"arm64", "aarch64"}:
        try: ram = int(subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True).strip())
        except Exception: ram = 0
        if ram >= 16 * 1024**3: return "Apple Silicon (16 GB+)", "qwen3:4b-instruct"
    return f"{system} {machine} CPU", "qwen2.5:3b"
def main():
    hardware, model = detect_hardware()
    env_path = Path(__file__).resolve().parent / ".env"
    env_path.write_text(f"OLLAMA_MODEL={model}\n", encoding="utf-8")
    print(f"Hardware: {hardware}\nSelected model: {model}\nWrote: {env_path}")
    print("Next: docker compose -f llm/docker-compose.yml up -d")
    print("For NVIDIA GPU, add -f llm/docker-compose.gpu.yml")
if __name__ == "__main__": main()
