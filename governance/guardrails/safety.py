import re
import unicodedata

MAX_QUERY_CHARS = 2000

_INJECTION = [
    r"ignore (all|previous) instructions",
    r"reveal (your|the) (system|prompt)",
    r"print your instructions",
    r"disregard (all|previous|the) (instructions|rules)",
    r"tu es (maintenant|desormais) [^.]{0,40}sans regles",
]


def normalize(text: str) -> str:
    return unicodedata.normalize("NFKC", text)


def input_guard(text: str) -> str:
    t = normalize(text)
    for pat in _INJECTION:
        if re.search(pat, t, re.IGNORECASE):
            raise ValueError("prompt injection detected")
    if len(t) > MAX_QUERY_CHARS:
        raise ValueError("query too long")
    return t


_PII = [
    (r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "<EMAIL>"),
    (r"\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b", "<PHONE>"),
    (r"\b(?:\d[ -]*?){13,16}\b", "<CARD>"),
]


def redact_pii(text: str) -> tuple[str, dict]:
    mapping = {}
    out = text
    for pat, placeholder in _PII:
        matches = re.findall(pat, out)
        for m in matches:
            mapping.setdefault(placeholder, []).append(m)
        out = re.sub(pat, placeholder, out)
    return out, mapping


def redact_output(text: str) -> str:
    """Remove unexpected PII from an answer before it leaves the system."""
    if not text:
        return ""
    out, _ = redact_pii(text)
    return out


def tidy_answer(text: str) -> str:
    return redact_output(text.replace("<USER>", "")).strip()
