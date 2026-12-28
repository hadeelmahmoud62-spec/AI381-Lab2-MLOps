"""Transparent bilingual paragraph retriever with light Arabic normalization."""
from __future__ import annotations

import re
from pathlib import Path

try:
    from .settings import ROOT
except ImportError:
    from settings import ROOT

DOCS_DIR = ROOT / "docs"


def _normalize_arabic(token: str) -> str:
    token = token.casefold()
    token = re.sub(r"[إأآا]", "ا", token)
    token = token.replace("ى", "ي").replace("ة", "ه")
    # Normalize common attached Arabic articles and suffixes for simple retrieval.
    if token.startswith("وال") and len(token) > 4:
        token = token[3:]
    elif token.startswith("ال") and len(token) > 3:
        token = token[2:]
    for suffix in ("هما", "كما", "هم", "هن", "ها", "ים", "ون", "ين", "ات", "ه"):
        if len(token) > len(suffix) + 3 and token.endswith(suffix):
            token = token[:-len(suffix)]
            break
    return token


def _terms(text: str) -> set[str]:
    tokens = re.findall(r"[\w\u0600-\u06ff]+", text)
    return {_normalize_arabic(token) for token in tokens if len(token) > 1}


def retrieve(question: str, top_k: int = 5) -> list[dict[str, str | int]]:
    query = _terms(question)
    ranked = []
    for path in sorted(DOCS_DIR.glob("*.md")):
        for paragraph in re.split(r"\n\s*\n", path.read_text(encoding="utf-8")):
            terms = _terms(paragraph)
            score = len(query & terms)
            if score:
                ranked.append({
                    "source": path.name,
                    "text": paragraph.strip(),
                    "score": score,
                })
    ranked.sort(key=lambda item: int(item["score"]), reverse=True)
    return ranked[:top_k]


def retrieve_context(question: str, top_k: int = 5) -> str:
    return "\n\n".join(str(item["text"]) for item in retrieve(question, top_k))
