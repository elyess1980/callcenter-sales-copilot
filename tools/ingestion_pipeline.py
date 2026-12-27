import json
import os


def ingest_file(path: str):
    with open(path, encoding="utf-8") as f:
        docs = json.load(f)
    from tools.definitions.rag_tool import ingest
    ingest(docs)
    return len(docs)