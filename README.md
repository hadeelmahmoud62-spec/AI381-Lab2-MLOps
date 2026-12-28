![CI](https://github.com/hadeelmahmoud62-spec/AI381-Lab2-MLOps/actions/workflows/ci.yml/badge.svg?branch=main)

# AI381 Lab 2 – MLOps Churn Prediction API

A machine learning project that demonstrates an end-to-end MLOps workflow using Python, FastAPI, Docker, GitHub Actions, Trivy, and GitHub Container Registry.

## Project Overview

This project predicts customer churn using a trained machine learning model.

The project includes:
- Model training and serialization using Joblib.
- REST API built with FastAPI.
- Input validation using Pydantic.
- Automated testing using Pytest.
- Docker containerization.
- Continuous Integration using GitHub Actions.
- Security vulnerability scanning using Trivy.
- Automated Docker image publishing to GHCR.

## Project Structure

```text
.
├── src/
│   ├── app/
│   │   └── main.py
│   └── train/
│       └── train.py
├── tests/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── docker-publish.yml
├── Dockerfile
├── requirementslab2.txt
├── model.joblib
└── README.md

Run Locally
Install dependencies:
pip install -r requirementslab2.txt

Run the API:
python -m uvicorn src.app.main:app --host 0.0.0.0 --port 8000

API documentation:
http://localhost:8000/docs⁠
Health check:
http://localhost:8000/health⁠


Run Tests:
python -m pytest -v

Docker
Build the Docker image:
docker build -t ai381-churn-api .
Run the container:
docker run -p 8000:8000 ai381-churn-api



CI/CD Pipeline
GitHub Actions automates the following processes:
1 Linting and automated testing.
2 Docker image building.
3 Security scanning using Trivy.
4 Publishing the Docker image to GHCR.

Docker Image – GHCR
Image:
ghcr.io/hadeelmahmoud62-spec/ai381-lab2-mlops
Image Digest:
sha256:79863873d30a62f90b805aaf1da17a907f8ccc0913562019da01f858c5f05114

Technologies Used:
Python
Scikit-learn
FastAPI
Pydantic
Pytest
Docker
GitHub Actions
Trivy
GitHub Container Registry

---

# Lab 6 – Local LLM Gateway, RAG and Evaluation

This branch extends the churn prediction project with a local, bilingual LLM gateway.

## Architecture

- **FastAPI gateway:** exposes the chat, health, readiness and Prometheus metrics endpoints on port 8001.
- **Local model runtime:** Ollama, configured by default to use `qwen2.5:1.5b`.
- **Retrieval:** retrieves relevant bilingual churn notes from `llm/knowledge/`.
- **Tool integration:** optionally calls the existing churn prediction API when customer input is supplied.
- **Guardrails:** checks Arabic and English input for empty/oversized prompts, common prompt-injection patterns and possible PII; output is length-limited.
- **Evaluation:** a 20-question bilingual golden set and deterministic offline retrieval-relevance gate.
- **Observability:** Prometheus request/latency metrics, benchmark script, and optional MLflow tracing helper.

## Run Lab 6 locally

Start the existing churn API on port 8000 first if you want to demonstrate the prediction tool. Then, from the repository root:

```bash
cd llm
docker compose up --build -d
docker compose exec ollama ollama pull qwen2.5:1.5b
```

Check the gateway:

```bash
curl http://localhost:8001/health
curl http://localhost:8001/ready
curl -X POST http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Explain customer churn in simple words / اشرح معنى ترك العملاء"}'
curl http://localhost:8001/metrics
```

Open the interactive API documentation at `http://localhost:8001/docs`.

Stop the services:

```bash
docker compose down
```

## Validate tests and evaluation

From the repository root:

```bash
cd llm
PYTHONPATH=. pytest -q tests evaluation
python evaluation/evaluate.py
python benchmark.py --url http://localhost:8001
```

The evaluator uses a deterministic retrieval-relevance heuristic; it is **not** an external or LLM-based judge. The benchmark reports response latency and approximate characters per second, not true model tokens per second.

## CI/CD and GitOps

- `LLM gateway CI` runs the LLM tests and offline evaluation on changes to `llm/` in `lab6`, then builds the gateway container.
- `Docker Publish` builds and scans the repository image with Trivy before publishing it to GHCR for pushes to `main`, `lab5` or `lab6`.
- The default-branch GitOps workflow listens for successful Docker Publish runs from `lab5` or `lab6`, then updates the image tag in the `lab5` deployment manifest.

See `llm/README.md` for LLM-specific setup details.
