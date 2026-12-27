import os
import sys

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.getcwd())

from tools.definitions.rag_tool import load_default, rag_search

CASES = [
    ("Quelle est la politique de remboursement pour les offres entreprise ?", "policy"),
    ("Quels sont les tarifs des offres ?", "pricing"),
    ("Quel est le delai de reponse du support ?", "support"),
    ("What is the refund policy for enterprise plans?", "policy"),
    ("What is the support SLA for Professional?", "support"),
]


def main() -> int:
    load_default()
    failures = 0
    for query, expected in CASES:
        results = rag_search(query)
        if not isinstance(results, list):
            print(f"FAIL  {query} -> {results}")
            failures += 1
            continue
        sources = [r["source"] for r in results]
        ok = any(expected in source for source in sources)
        failures += 0 if ok else 1
        print(f"{'PASS' if ok else 'FAIL'}  {query} -> {sources}")
    print(f"rag checks: {len(CASES) - failures}/{len(CASES)}")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
