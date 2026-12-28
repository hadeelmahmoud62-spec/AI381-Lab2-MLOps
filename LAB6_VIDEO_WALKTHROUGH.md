# Lab 6 Video Walkthrough Script

**Suggested length:** 5–7 minutes  
**Branch to show:** `lab6`  
**Repository:** https://github.com/hadeelmahmoud62-spec/AI381-Lab2-MLOps

## 1. Introduction (20–30 seconds)

"Hello, this is my AI381 Lab 6 implementation. I extended the existing churn prediction MLOps project with a local bilingual LLM gateway, retrieval-augmented answers, input guardrails, evaluation, monitoring, and automated container workflows. I am demonstrating the work on the lab6 branch."

## 2. Repository structure (45 seconds)

Show the GitHub repository on the `lab6` branch. Open the `llm/` directory and briefly point out:
- `main.py`: FastAPI gateway and endpoints.
- `agent.py`: retrieval and optional churn prediction tool.
- `guardrails.py`: Arabic/English input checks and output length limit.
- `knowledge/`: bilingual churn knowledge notes.
- `evaluation/golden_set.json` and `evaluation/evaluate.py`: bilingual test set and offline evaluation.
- `benchmark.py` and `tracing.py`: performance measurement and optional MLflow tracing.
- `Dockerfile` and `docker-compose.yml`: containerized local runtime.

## 3. Explain the architecture (45–60 seconds)

"Requests go to the FastAPI gateway on port 8001. The gateway validates the input, retrieves relevant content from the knowledge notes, and sends the prompt and retrieved context to the local Ollama model. If customer data is supplied, the agent can call the existing churn prediction API. If Ollama is unavailable, the gateway retains a deterministic knowledge-based fallback response."

Show `llm/main.py`, then `llm/agent.py` and `llm/guardrails.py`.

## 4. Run and demonstrate the API (1.5–2 minutes)

From the repository root, make sure Docker Desktop is running. If the existing churn API is needed for the tool demonstration, start it on port 8000. Then run:

```bash
cd llm
docker compose up --build -d
docker compose exec ollama ollama pull qwen2.5:1.5b
```

Show the API documentation at `http://localhost:8001/docs` and call:
- `GET /health`
- `GET /ready`
- `POST /chat` with an English question.
- `POST /chat` with an Arabic question.
- `GET /metrics`

Example chat body:

```json
{"prompt":"What is customer churn? / ما معنى ترك العملاء؟"}
```

For guardrails, send an intentionally oversized prompt or a harmless test phrase matching a documented injection pattern and show that the request is rejected. Do not use real personal information in the recording.

## 5. Tests and evaluation (60–75 seconds)

From the `llm/` directory, run:

```bash
PYTHONPATH=. pytest -q tests evaluation
python evaluation/evaluate.py
```

Explain that the golden set contains 20 bilingual questions. Be accurate about the evaluator: it is a deterministic retrieval-relevance heuristic, not an LLM judge. Show the actual terminal output rather than quoting an unverified score.

## 6. Benchmark and observability (45 seconds)

Run:

```bash
python benchmark.py --url http://localhost:8001
```

Explain that the benchmark records response latency and approximate characters per second. Show `/metrics` for request and latency metrics. Mention that MLflow tracing is optional and activates when `MLFLOW_TRACKING_URI` is configured.

## 7. CI/CD and GitOps (60 seconds)

Show the GitHub Actions page:
- Open the successful LLM Gateway CI run, if green.
- Open Docker Publish for the `lab6` commit and show the actual Build, Trivy scan, and GHCR push results.
- Show the GitOps Image Bump run and the resulting image-tag commit on `lab5`, only if the workflow has completed successfully.

Explain: "The image is built and scanned before it is pushed to GHCR. After a successful Docker Publish run from lab5 or lab6, the default-branch GitOps workflow updates the image reference in the lab5 deployment manifest."

**Important:** Only describe a workflow as successful if its run shows a green success result. If a run is still queued or in progress, say so rather than claiming it passed.

## 8. Closing (15 seconds)

"That concludes my Lab 6 demonstration. The implementation includes the local LLM gateway, bilingual retrieval and guardrails, an evaluation set, monitoring and benchmarking, containerization, CI, image publishing, and GitOps automation."

## Recording checklist

- [ ] GitHub repository is on the `lab6` branch.
- [ ] Do not show secrets, access tokens, or private account information.
- [ ] Docker Compose services are running before the API demo.
- [ ] Show one English and one Arabic request.
- [ ] Show one rejected guardrail request.
- [ ] Show actual pytest and evaluation output.
- [ ] Show the real GitHub Actions results, not a guessed status.
- [ ] Do not claim a GHCR push or GitOps bump succeeded until it is green.
