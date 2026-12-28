"""OpenAI-compatible Ollama gateway with Prometheus token and latency metrics."""
from __future__ import annotations
import os
import time
import httpx
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, Response, StreamingResponse
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434").rstrip("/")
MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
app = FastAPI(title="AI381 LLM Gateway")
REQUESTS = Counter("llm_requests_total", "LLM requests", ["status"])
PROMPT_TOKENS = Counter("llm_prompt_tokens_total", "Prompt tokens")
GENERATION_TOKENS = Counter("llm_generation_tokens_total", "Generated tokens")
LATENCY = Histogram("llm_request_latency_seconds", "End-to-end LLM request latency")
TTFT = Histogram("llm_time_to_first_token_seconds", "Time to first streamed token")

@app.get("/health")
@app.get("/ready")
def health():
    try:
        r = httpx.get(f"{OLLAMA_URL}/api/tags", timeout=3)
        r.raise_for_status()
        return {"status": "ok", "model": MODEL}
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=503, detail="Ollama is not ready") from exc

@app.get("/v1/models")
def models():
    return {"object": "list", "data": [{"id": MODEL, "object": "model", "owned_by": "local"}]}

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post("/v1/chat/completions")
async def chat_completions(request: Request):
    payload = await request.json()
    payload.setdefault("model", MODEL)
    started = time.perf_counter()
    try:
        if payload.get("stream"):
            async def stream():
                first = True
                async with httpx.AsyncClient(timeout=None) as client:
                    async with client.stream("POST", f"{OLLAMA_URL}/v1/chat/completions", json=payload) as upstream:
                        if upstream.status_code >= 400:
                            REQUESTS.labels(status="error").inc()
                            body = await upstream.aread()
                            yield b"data: " + body + b"\n\n"
                            return
                        async for chunk in upstream.aiter_bytes():
                            if first and chunk.strip():
                                TTFT.observe(time.perf_counter() - started)
                                first = False
                            yield chunk
                LATENCY.observe(time.perf_counter() - started)
                REQUESTS.labels(status="success").inc()
            return StreamingResponse(stream(), media_type="text/event-stream")
        async with httpx.AsyncClient(timeout=180) as client:
            upstream = await client.post(f"{OLLAMA_URL}/v1/chat/completions", json=payload)
        upstream.raise_for_status()
        data = upstream.json()
        usage = data.get("usage") or {}
        PROMPT_TOKENS.inc(int(usage.get("prompt_tokens", 0)))
        GENERATION_TOKENS.inc(int(usage.get("completion_tokens", 0)))
        LATENCY.observe(time.perf_counter() - started)
        REQUESTS.labels(status="success").inc()
        return JSONResponse(data)
    except (httpx.HTTPError, ValueError) as exc:
        REQUESTS.labels(status="error").inc()
        raise HTTPException(status_code=502, detail=f"LLM upstream error: {exc}") from exc
