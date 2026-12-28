#!/bin/sh
set -eu
ollama serve &
OLLAMA_PID=$!
ollama pull "${OLLAMA_MODEL:-qwen2.5:3b}"
python3 -m uvicorn gateway:app --host 0.0.0.0 --port 8001 &
GATEWAY_PID=$!
wait "$GATEWAY_PID"
kill "$OLLAMA_PID" 2>/dev/null || true
