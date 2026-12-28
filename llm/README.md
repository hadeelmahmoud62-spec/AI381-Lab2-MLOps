# AI381 Lab 6 – Local LLM, RAG Agent and Evaluation

This Lab 6 extension adds an Ollama-backed OpenAI-compatible gateway, bilingual retrieval, a churn-prediction tool, MLflow spans, guardrails, a golden-set evaluator, and Prometheus metrics.

## Part 0 – Install
From the repository root:
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt -r requirements-llm.txt
python -m pytest llm/tests llm/evaluation -q
```

## Part 1 – Run local Ollama and gateway
```bash
python -m llm.choose_model
docker compose -f llm/docker-compose.yml up -d
docker compose -f llm/docker-compose.yml logs -f model-pull
curl http://localhost:8001/v1/models
python -m llm.benchmark --base-url http://localhost:8001/v1 --model qwen2.5:3b
```
For NVIDIA GPU add `-f llm/docker-compose.gpu.yml` to the compose command. The benchmark reports TTFT and an explicitly labelled whitespace-based token-rate estimate when the server does not expose tokenizer counts in the stream.

## Part 2 – Option B image
The `.github/workflows/llm-image.yml` workflow builds the single-container image with qwen2.5:3b downloaded into the image and pushes it to GHCR. After the workflow succeeds, use the exact image tag shown in its summary:
```bash
docker compose -f llm/docker-compose.yml stop
docker pull ghcr.io/<owner>/<repo>-llm:<commit-sha>
time (docker run -d --name ai381-llm --cpus 2 --memory 4g -p 8003:11434 <image>)
``
The cloud-size image is the Ollama server itself (the model is baked in), so wait for `http://localhost:8003/v1/models`, then run the benchmark against `http://localhost:8003/v1`. Remove it afterward with `docker rm -f ai381-llm`.

## Parts 3–4 – Agent and MLflow
Start the Lab 5 churn API and the local LLM gateway. Set `PREDICT_URL` to the reachable `/predict` endpoint and `MLFLOW_TRACKING_URI=http://localhost:5000`. Run:
```bash
python -m llm.agent "How much does the churn probability mean?"
python -m llm.agent "Will a customer with 5 months tenure, 89.9 monthly charges, month-to-month contract, fiber internet and 3 support calls leave?"
``

## Parts 5–6 – Evaluation and guardrails
```bash
python -m llm.eval.run_eval --no-judge
python -m llm.eval.run_eval
python -m pytest llm/tests -q
``
The golden set currently covers the factual content actually present in this repository. The instructor's starter instructions mention plan names/prices, but no such pricing facts were found in the repository knowledge documents; add those source facts before grading price questions.

## Part 7 – Metrics
The gateway exposes `/metrics`, including `llm_generation_tokens_total`, `llm_prompt_tokens_total`, `llm_requests_total`, `llm_request_latency_seconds`, and `llm_time_to_first_token_seconds`. Merge `monitoring/values-llm.yaml` with the Lab 5 Prometheus chart values and import the updated dashboard JSON.

## Important
Real laptop/cloud-size benchmark numbers, cold-start duration, and cost-per-million-token values must be captured from actual runs and entered in the root `COST.md`. Never submit placeholder values as measurements.
