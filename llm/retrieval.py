"""Transparent bilingual paragraph retriever."""
from __future__ import annotations
import re
from pathlib import Path
try:
    from .settings import ROOT
except ImportError:
    from settings import ROOT
DOCS_DIR = ROOT / "knowledge"
def _terms(text: str) -> set[str]:
    return {x.casefold() for x in re.findall(r"[\w\u0600-\u06ff]+", text) if len(x) > 1}
def retrieve(question: str, top_k: int = 3) -> list[dict[str, str | int]]:
    query = _terms(question); ranked = []
    for path in sorted(DOCS_DIR.glob("*.md")):
        for paragraph in re.split(r"\n\s*\n", path.read_text(encoding="utf-8")):
            score = len(query & _terms(paragraph))
            if score: ranked.append({"source": path.name, "text": paragraph.strip(), "score": score})
    ranked.sort(key=lambda item: int(item["score"]), reverse=True)
    return ranked[:top_k]
def retrieve_context(question: str, top_k: int = 3) -> str:
    return "\n\n".join(str(item["text"]) for item in retrieve(question, top_k))
