import os
import math


_DOCS = []


import re

def _tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def ingest(docs):
    global _DOCS
    _DOCS = docs


STOP = {
    # English
    "how", "do", "we", "the", "a", "an", "is", "are", "what", "when", "where",
    "why", "for", "to", "of", "in", "on", "and", "or", "it", "this", "that",
    # French
    "le", "la", "les", "un", "une", "des", "du", "de", "au", "aux", "et", "ou",
    "est", "sont", "quel", "quels", "quelle", "quelles", "que", "qui", "quoi",
    "pour", "dans", "sur", "avec", "sans", "par", "plus", "nous", "vous", "il",
    "elle", "ce", "cette", "ces", "se", "sa", "son", "ses", "mon", "ma", "mes",
    "je", "tu", "on", "y", "en", "ne", "pas", "peut", "comment", "combien",
}

def rag_search(query, k=3):
    if not _DOCS:
        return "no knowledge base loaded"
    qtoks = [t for t in _tokenize(query) if t not in STOP]
    scored = []
    for d in _DOCS:
        dtoks = _tokenize(d["text"])
        score = 0
        for t in qtoks:
            if t in dtoks:
                score += 1
            elif any(len(t) >= 5 and len(d) >= 5 and t[:5] == d[:5] for d in dtoks):
                score += 1
            elif any(len(t) >= 4 and len(d) >= 4 and (t in d or d in t) for d in dtoks):
                score += 1
        scored.append((score, d))
    scored.sort(key=lambda x: x[0], reverse=True)
    out = [d for s, d in scored[:k] if s > 0]
    return [{"source": d["source"], "text": d["text"]} for d in out] if out else "no relevant docs"


def load_default():
    path = os.path.join("data", "kb.json")
    if os.path.exists(path):
        import json
        with open(path, encoding="utf-8") as f:
            ingest(json.load(f))
