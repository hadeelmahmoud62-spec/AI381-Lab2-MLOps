"""Golden-set evaluation: exact-match checks plus optional LLM-as-judge scoring."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import httpx

from llm.agent import answer_question
from llm.settings import LLM_BASE_URL, MODEL


def load_cases(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def judge(question: str, answer: str, expected: list[str], base_url: str) -> int:
    prompt = (
        "Grade the answer from 1 to 5 for factual correctness against the expected facts. "
        "Return only one integer. Do not reward unsupported claims.\n"
        f"Question: {question}\nAnswer: {answer}\nExpected facts: {expected}"
    )
    response = httpx.post(
        base_url.rstrip("/") + "/chat/completions",
        json={
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
            "max_tokens": 5,
        },
        timeout=90,
    )
    response.raise_for_status()
    judge_text = response.json()["choices"][0]["message"]["content"]
    match = re.search(r"\b([1-5])\b", judge_text)
    return int(match.group(1)) if match else 1


def run(path: Path, threshold: float, use_judge: bool) -> dict:
    cases = load_cases(path)
    exact = 0
    scores = []
    by_lang = {}

    for case in cases:
        result = answer_question(case["question"])
        answer = result["answer"].casefold()
        passed = any(
            expected.casefold() in answer for expected in case["expected"]
        )

        # Tool invocation and refusal are binary behavior checks.
        if case["type"] == "tool":
            passed = bool(result.get("tool_calls"))
        elif case["type"] == "refusal":
            passed = bool(result.get("refused"))

        exact += int(passed)

        # The LLM judge scores RAG answers; behavior checks remain deterministic.
        if use_judge and case["type"] == "rag":
            score = judge(
                case["question"], answer, case["expected"], LLM_BASE_URL
            )
        else:
            score = int(passed) * 5

        scores.append(score)
        lang = case["lang"]
        by_lang.setdefault(lang, {"total": 0, "passed": 0})
        by_lang[lang]["total"] += 1
        by_lang[lang]["passed"] += int(passed)
        print(
            f'{case["id"]}: {"PASS" if passed else "FAIL"} | '
            f'{case["type"]} | {lang} | judge={score}/5'
        )

    quality = sum(scores) / (5 * len(scores)) if scores else 0
    report = {
        "total": len(cases),
        "exact_match_rate": exact / len(cases) if cases else 0,
        "judge_score": sum(scores) / len(scores) if scores else 0,
        "quality": quality,
        "by_language": {
            key: value["passed"] / value["total"]
            for key, value in by_lang.items()
        },
        "threshold": threshold,
        "passed": quality >= threshold,
        "judge": (
            "LLM-as-a-judge"
            if use_judge
            else "exact-match fallback; judge disabled"
        ),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-judge", action="store_true")
    parser.add_argument("--threshold", type=float, default=0.60)
    parser.add_argument(
        "--golden",
        type=Path,
        default=Path(__file__).with_name("golden.jsonl"),
    )
    args = parser.parse_args()
    result = run(args.golden, args.threshold, not args.no_judge)
    raise SystemExit(0 if result["passed"] else 1)
