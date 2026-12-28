"""Small bilingual RAG-style assistant with a churn prediction tool."""
from __future__ import annotations
import os
from pathlib import Path
import httpx

PREDICT_URL = os.getenv("PREDICT_URL", "http://127.0.0.1:8000/predict")
KNOWLEDGE_DIR = Path(__file__).resolve().parent / "knowledge"

def retrieve_context(question: str) -> str:
    """Retrieve the most relevant short knowledge note using token overlap."""
    terms = {w.lower() for w in question.split() if len(w) > 2}
    notes = []
    for path in sorted(KNOWLEDGE_DIR.glob("*.md")):
        body = path.read_text(encoding="utf-8")
        score = sum(1 for term in terms if term in body.lower())
        if score:
            notes.append((score, body))
    notes.sort(key=lambda item: item[0], reverse=True)
    return "\n\n".join(body for _, body in notes[:2])

def predict_churn(customer: dict) -> dict:
    response = httpx.post(PREDICT_URL, json=customer, timeout=10.0)
    response.raise_for_status()
    return response.json()

def answer_question(question: str, customer: dict | None = None) -> dict:
    context = retrieve_context(question)
    tool_result = None
    if customer is not None:
        tool_result = predict_churn(customer)
    # The gateway supplies the local LLM; this deterministic context is retained
    # as a safe fallback when the model runtime is not available.
    answer = context or (
        "I can help explain churn concepts. Ask about churn risk, customer tenure, "
        "monthly fees, contracts, or support calls. / أستطيع مساعدتك في فهم مخاطر ترك العملاء."
    )
    if tool_result is not None:
        answer += f"\nChurn probability: {tool_result.get('churn_probability', 'n/a')}"
    return {"answer": answer, "retrieved_context": context, "tool_result": tool_result}
