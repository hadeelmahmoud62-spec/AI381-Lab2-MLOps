from llm import choose_model

class FakeResponse:
    def __init__(self, payload): self.payload = payload
    def raise_for_status(self): pass
    def json(self): return self.payload

def test_uses_preferred_available_model(monkeypatch):
    monkeypatch.setenv("OLLAMA_MODEL", "qwen2.5:1.5b")
    monkeypatch.setattr(choose_model.httpx, "get", lambda *a, **k: FakeResponse({"models":[{"name":"qwen2.5:1.5b"}]}))
    assert choose_model.choose_model() == "qwen2.5:1.5b"

def test_fallback_when_ollama_unavailable(monkeypatch):
    import httpx
    monkeypatch.setenv("OLLAMA_MODEL", "tiny-model")
    def fail(*a, **k): raise httpx.ConnectError("offline")
    monkeypatch.setattr(choose_model.httpx, "get", fail)
    assert choose_model.choose_model() == "tiny-model"
