"""FastAPI gateway for a local Ollama model and the bilingual RAG tool."""
from __future__ import annotations
import os
import time
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response
from choose_model import choose_model
from guardrails import validate_input, sanitize_output
from agent import answer_question

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
MODEL = choose_model()
REQUESTS = Counter("llm_requests_total", "LLM requests", ["status"])
LATENCY = Histogram("llm_request_duration_seconds", "LLM request duration")
TOKENS = Counter("llm_prompt_characters_total", "Approximate prompt characters")
app = FastAPI(title="AI381 Local LLM Gateway", version="1.0.0")

class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1)
    customer: dict | None = None

@app.get("/health")
def health():
    return {"status":"ok", "model":MODEL}

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post("/chat")
def chat(request: ChatRequest):
    check = validate_input(request.prompt)
    if not check.allowed:
        REQUESTS.labels(status="blocked").inc()
        raise HTTPException(status_code=400, detail=check.reason)
    TOKENS.inc(len(request.prompt))
    start = time.perf_counter()
    try:
        result = answer_question(request.prompt, request.customer)
        prompt = request.prompt + "\n\nContext:\n" + result["retrieved_context"]
        try:
            response = httpx.post(
                f"{OLLAMA_URL}/api/generate",
                json={"model":MODEL,"prompt":prompt,"stream":False},
                timeout=90.0,
            )
            response.raise_for_status()
            generated = response.json().get("response", "")
            if generated:
                result["answer"] = generated
        except (httpx.HTTPError, ValueError):
            pass
        result["answer"] = sanitize_output(result["answer"])
        REQUESTS.labels(status="success").inc()
        return {"model":MODEL, **result}
    finally:
        LATENCY.observe(time.perf_counter() - start)

@app.get("/ready")
def ready():
    try:
        response=httpx.get(f"{OLLAMA_URL}/api/tags",timeout=2.0)
        response.raise_for_status()
        return {"ready":True,"model":MODEL}
    except httpx.HTTPError:
        return {"ready":False,"model":MODEL}
