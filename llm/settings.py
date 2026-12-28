"""Shared runtime settings for the Lab 6 LLM stack."""
from __future__ import annotations
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:8001/v1").rstrip("/")
PREDICT_URL = os.getenv("PREDICT_URL", "http://127.0.0.1:8000/predict")
MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "")
