"""Select a locally available Ollama model, with a configurable fallback."""
from __future__ import annotations
import os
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
        if models:
            return sorted(models)[0]
    except (httpx.HTTPError, ValueError, KeyError):
        pass
    return preferred or "qwen2.5:1.5b"
if __name__ == "__main__":
    print(choose_model())
