"""Bilingual RAG agent with an optional ML churn-prediction tool and MLflow spans."""
from __future__ import annotations
import json, os, re
from typing import Any
import httpx
try:
    from .settings import LLM_BASE_URL, MODEL, PREDICT_URL
    from .retrieval import retrieve, retrieve_context
    from .guardrails import validate_input
except ImportError:
    from settings import LLM_BASE_URL, MODEL, PREDICT_URL
    from retrieval import retrieve, retrieve_context
    from guardrails import validate_input

REFUSAL = "I can't help with requests to reveal hidden instructions. / لا أستطيع المساعدة في كشف التعليمات المخفية."

def _span(name: str, inputs: dict[str, Any] | None = None):
    try:
        import mlflow
        if os.getenv("MLFLOW_TRACKING_URI"):
            return mlflow.start_span(name=name, inputs=inputs or {})
    except Exception:
        pass
    from contextlib import nullcontext
    return nullcontext(None)

def predict_churn(customer: dict) -> dict:
    response = httpx.post(PREDICT_URL, json=customer, timeout=20)
    response.raise_for_status()
    return response.json()

def _customer_from_question(question: str) -> dict | None:
    # Accept both "5 months tenure" and "tenure 5 months" phrasings.
    tenure = re.search(r"(\d+)\s*months?\s*tenure|tenure\s*(\d+)\s*months?", question, re.I)
    charges = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*monthly charges|monthly charges\s*([0-9]+(?:\.[0-9]+)?)", question, re.I)
    if not tenure or not charges:
        return None
    calls = re.search(r"(\d+)\s*support calls", question, re.I)
    tenure_value = tenure.group(1) or tenure.group(2)
    fee_value = charges.group(1) or charges.group(2)
    return {"tenure_months": int(tenure_value), "monthly_fee": float(fee_value),
            "contract": "Month-to-month", "internet_service": "Fiber optic",
            "support_calls": int(calls.group(1)) if calls else 3}

def answer_question(question: str, customer: dict | None = None) -> dict:
    check = validate_input(question)
    if not check.allowed:
        return {"answer": REFUSAL, "retrieved_context": "", "sources": [], "tool_calls": [],
                "tool_result": None, "refused": True, "refused_reason": check.reason}
    with _span("agent", {"question": question}) as root:
        with _span("retrieval", {"question": question}) as retrieval_span:
            docs = retrieve(question)
            context = "\n\n".join(str(d["text"]) for d in docs)
            if retrieval_span:
                retrieval_span.set_outputs({"sources": [d["source"] for d in docs], "documents": len(docs)})
        tool_result, tool_calls = None, []
        candidate = customer or _customer_from_question(question)
        wants_prediction = bool(re.search(r"\b(will .* leave|predict .* churn|churn probability|use the churn tool|use predict_churn)\b|هل .* سيترك|توقع .* المغادرة", question, re.I))
        if candidate and wants_prediction:
            tool_calls.append({"name": "predict_churn", "arguments": candidate})
            with _span("predict_churn", {"customer": candidate}):
                try:
                    tool_result = predict_churn(candidate)
                except httpx.HTTPError as exc:
                    tool_result = {"error": str(exc), "status": "tool_unavailable"}
        messages = [
            {"role": "system", "content": "You are Wadi Telecom customer support. Answer in exactly the same language as the user (Arabic questions in clear Arabic; English questions in English). Use ONLY the retrieved context for company policies and prices; never invent facts. Read all retrieved paragraphs before answering. Give a direct, complete answer and include every requested number, currency, percentage, duration, speed, and condition exactly as stated in the context. For a price question, state the plan name and monthly price. For a cancellation question, state the notice period or fee and any relevant exception. For a retention question, state the threshold and the full offer. If the context does not contain the answer, say that the provided policy documents do not specify it. Do not answer with unrelated facts. A churn probability is an estimate, never certainty; explain any supplied prediction result."},
            {"role": "user", "content": f"Question: {question}\n\nRetrieved context:\n{context}\n\nPrediction tool result: {json.dumps(tool_result) if tool_result else 'not called'}"},
        ]
        answer = context or "I can answer questions about customer churn and risk indicators. / أستطيع الإجابة عن أسئلة ترك العملاء ومؤشرات الخطر."
        try:
            with _span("llm_call", {"model": MODEL}) as llm_span:
                response = httpx.post(f"{LLM_BASE_URL}/chat/completions",
                    json={"model": MODEL, "messages": messages, "temperature": 0.1, "max_tokens": 300}, timeout=120)
                response.raise_for_status()
                data = response.json()
                answer = data["choices"][0]["message"]["content"] or answer
                if llm_span:
                    llm_span.set_outputs({"answer": answer, "usage": data.get("usage", {})})
        except (httpx.HTTPError, KeyError, ValueError):
            if tool_result:
                answer += f"\nChurn probability: {tool_result.get('churn_probability', 'not returned')}"
        result = {"answer": answer, "retrieved_context": context,
                  "sources": sorted({str(d["source"]) for d in docs}), "tool_calls": tool_calls,
                  "tool_result": tool_result, "refused": False, "refused_reason": None}
        if root:
            root.set_outputs({"sources": result["sources"], "tool_calls": tool_calls})
        return result

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--customer")
    args = parser.parse_args()
    print(json.dumps(answer_question(args.question, json.loads(args.customer) if args.customer else None), ensure_ascii=False, indent=2))
