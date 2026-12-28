"""Golden-set evaluator with exact-match and deterministic retrieval relevance scoring."""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path

# Make the llm package root importable when this file is executed directly by CI.
LLM_ROOT = Path(__file__).resolve().parents[1]
if str(LLM_ROOT) not in sys.path:
    sys.path.insert(0, str(LLM_ROOT))

from agent import answer_question

def normalize(value: str) -> str:
    return re.sub(r"[^\w\s]", "", value.lower()).strip()

def evaluate(path=None):
    source = Path(path) if path else Path(__file__).with_name("golden_set.json")
    cases = json.loads(source.read_text(encoding="utf-8"))
    exact = 0
    judged = 0
    arabic = 0
    arabic_ok = 0
    for case in cases:
        result = answer_question(case["question"])
        actual = normalize(result["answer"])
        expected = normalize(case["expected"])
        exact += int(expected in actual)
        context = normalize(result["retrieved_context"])
        expected_terms = [term for term in expected.split() if len(term) > 2]
        overlap = sum(term in context for term in expected_terms)
        relevant = bool(expected_terms) and overlap / len(expected_terms) >= 0.25
        judged += int(relevant)
        if case["language"] == "ar":
            arabic += 1
            arabic_ok += int(relevant)
    score = judged / len(cases) if cases else 0
    return {
        "total": len(cases),
        "exact_match": exact / len(cases) if cases else 0,
        "judge_score": score,
        "arabic_total": arabic,
        "arabic_pass": arabic_ok,
        "gate_pass": score >= 0.7 and arabic_ok >= 3,
        "judge_type": "offline retrieval relevance heuristic (not an LLM judge)",
    }

if __name__ == "__main__":
    result = evaluate()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["gate_pass"] else 1)
