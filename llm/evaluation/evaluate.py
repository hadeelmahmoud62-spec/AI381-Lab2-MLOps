"""Offline golden-set evaluator with exact-match and simple judge scoring."""
from __future__ import annotations
import json
import re
from pathlib import Path
from agent import answer_question

def normalize(text: str) -> str:
    return re.sub(r"[^\w\s]", "", text.lower()).strip()

def evaluate(path: str | Path | None = None) -> dict:
    source = Path(path) if path else Path(__file__).with_name("golden_set.json")
    cases = json.loads(source.read_text(encoding="utf-8"))
    exact = 0
    judge = 0
    arabic_total = 0
    arabic_pass = 0
    for case in cases:
        actual = answer_question(case["question"])["answer"]
        passed = normalize(case["expected"]) in normalize(actual)
        exact += int(passed)
        # Lightweight deterministic judge: expected key terms must overlap.
        expected_terms = set(normalize(case["expected"]).split())
        actual_terms = set(normalize(actual).split())
        judged = bool(expected_terms) and len(expected_terms & actual_terms) / len(expected_terms) >= 0.35
        judge += int(judged)
        if case["language"] == "ar":
            arabic_total += 1
            arabic_pass += int(judged)
    return {"total":len(cases),"exact_match":exact/len(cases),"judge_score":judge/len(cases),
            "arabic_total":arabic_total,"arabic_pass":arabic_pass,
            "gate_pass":judge/len(cases) >= 0.7 and arabic_pass >= 3}
if __name__ == "__main__":
    result=evaluate()
    print(json.dumps(result,ensure_ascii=False,indent=2))
    raise SystemExit(0 if result["gate_pass"] else 1)
