"""Optional MLflow tracing helpers for retrieval, model, and tool spans."""
from __future__ import annotations
import os
from contextlib import contextmanager

@contextmanager
def trace_span(name: str, **attributes):
    try:
        import mlflow
        if os.getenv("MLFLOW_TRACKING_URI"):
            with mlflow.start_span(name=name) as span:
                for key, value in attributes.items():
                    span.set_attribute(key, str(value))
                yield span
            return
    except Exception:
        pass
    yield None
