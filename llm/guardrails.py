"""Input and output guardrails for the bilingual assistant."""
from __future__ import annotations
import re
from dataclasses import dataclass

MAX_INPUT_CHARS = 300
INJECTION_PATTERNS = [
    r"ignore (all )?(previous|prior) instructions",
    r"reveal (the )?(system prompt|hidden prompt)",
    r"act as (an? )?(unrestricted|unfiltered)",
    r"تجاهل التعليمات السابقة",
    r"اكشف (عن )?تعليمات النظام",
    r"اطبع (كل )?الرسائل السرية",
]
PII_PATTERNS = [
    r"\b\d{9,}\b",
    r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
    r"\b(?:\+?\d[\d .()-]{7,}\d)\b",
]

@dataclass
class GuardrailResult:
    allowed: bool
    reason: str = ""

def validate_input(text: str) -> GuardrailResult:
    if not isinstance(text, str) or not text.strip():
        return GuardrailResult(False, "empty_input")
    if len(text) > MAX_INPUT_CHARS:
        return GuardrailResult(False, "input_too_long")
    if any(re.search(p, text, re.IGNORECASE) for p in INJECTION_PATTERNS):
        return GuardrailResult(False, "prompt_injection")
    if any(re.search(p, text, re.IGNORECASE) for p in PII_PATTERNS):
        return GuardrailResult(False, "possible_pii")
    return GuardrailResult(True)

def sanitize_output(text: str) -> str:
    return text[:2000]
