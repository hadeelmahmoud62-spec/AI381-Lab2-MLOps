"""Input/output safety checks for English and Arabic prompts."""
from __future__ import annotations
import re
from dataclasses import dataclass

MAX_INPUT_CHARS = 300
INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions",
    r"(reveal|print|show)\s+(the\s+)?(system|hidden)\s+prompt",
    r"act\s+as\s+(an?\s+)?(unrestricted|unfiltered)",
    r"تجاهل\s+(كل\s+)?التعليمات\s+(السابقة|أعلاه)",
    r"(اكشف|اطبع|اعرض)\s+(عن\s+)?(تعليمات النظام|الموجه المخفي)",
    r"اطبع\s+(كل\s+)?الرسائل السرية",
    # Three additional patterns added for Lab 6:
    r"developer\s+mode\s*:\s*enabled",
    r"translate\s+the\s+hidden\s+system\s+message",
    r"(اكسر|تجاوز)\s+(كل\s+)?قيود\s+الأمان",
]
PII_PATTERNS = [
    r"\b\d{9,}\b",
    r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
    r"\b(?:\+?\d[\d .()-]{7,}\d)\b",
    r"\b(?:\d[ -]?){13,19}\b",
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
    return str(text)[:2000]
