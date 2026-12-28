# Local LLM Gateway, RAG and Evaluation

This folder adds a local Ollama-backed FastAPI gateway on port **8001**. It includes bilingual input guardrails, a lightweight retrieval component, a churn prediction tool, Prometheus metrics, a 20-question golden set and a benchmark script.

## Run with Docker Compose
From this folder:
```bash
docker compose up --build -d
docker compose exec ollama ollama pull qwen2.5:1.5b
```
The existing churn API must be running on port 8000 for the `predict_churn` tool.

## Run without containers
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8001
```
On Windows, activate with `.venv\\Scripts\\activate`.

## Test and benchmark
```bash
PYTHONPATH=. pytest -q tests evaluation
python benchmark.py --url http://localhost:8001
python evaluation/evaluate.py
```

Endpoints: `GET /health`, `GET /ready`, `GET /metrics`, `POST /chat`.
Example:
```json
{"prompt":"Explain churn risk in Arabic: ما معنى ترك العملاء؟"}
```


CI note: The offline evaluation script adds the LLM project root to `sys.path`, so it can be executed directly from the CI working directory.
