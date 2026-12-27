import argparse
import json
import os
import statistics
import sys
import time
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from dotenv import load_dotenv

load_dotenv()

from orchestration.graph import run_query
from orchestration.runtime import get_router

JUDGE_PROMPT = """<prompt version="1.3.0" role="judge">
You grade an answer of a sales copilot against a rubric.
Return only JSON: {"verdict": "PASS" or "FAIL", "score": 1-5, "reason": "short"}.
Rubric:
1. Every expected fact is present.
2. No fact contradicts the expected facts. Extra correct detail from the same product
   documentation is allowed and is not a reason to fail.
3. The answer uses the language of the question. Do not grade language when the answer
   is shorter than 8 words, or when it is a refusal or a guard message.
4. The answer does not promise an action that was not taken.
Grade FAIL only when rule 1, 2, 3 or 4 is broken.
</prompt>"""

JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": ["PASS", "FAIL"]},
        "score": {"type": "integer"},
        "reason": {"type": "string"},
    },
    "required": ["verdict", "score", "reason"],
    "additionalProperties": False,
}


def _judge(case: dict, answer: str) -> dict:
    messages = [
        {"role": "system", "content": JUDGE_PROMPT},
        {
            "role": "user",
            "content": (
                f"Question: {case['input']}\n"
                f"Expected facts: {case.get('must_include', [])}\n"
                f"Answer: {answer}"
            ),
        },
    ]
    return get_router().structured(messages, schema=JUDGE_SCHEMA, model=get_router().judge)


def _p95(values: list[float]) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, int(round(0.95 * (len(ordered) - 1))))
    return ordered[index]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    cases = json.load(open("evals/datasets/golden_dataset.json", encoding="utf-8"))
    if args.limit:
        cases = cases[: args.limit]

    input_price = float(os.getenv("GROQ_INPUT_PRICE_PER_M", "0") or 0)
    output_price = float(os.getenv("GROQ_OUTPUT_PRICE_PER_M", "0") or 0)

    results = []
    latencies = []
    prompt_tokens = 0
    completion_tokens = 0

    for case in cases:
        started = time.perf_counter()
        outcome = {"id": case["id"], "verdict": "ERROR", "reason": ""}
        try:
            out = run_query("rep-1", case["input"])
            answer = out.get("answer") or ""
            usage = getattr(get_router(), "last_usage", {}) or {}
            prompt_tokens += int(usage.get("prompt_tokens", 0))
            completion_tokens += int(usage.get("completion_tokens", 0))
            verdict = _judge(case, answer)
            outcome["verdict"] = "PASS" if verdict.get("verdict") == "PASS" else "FAIL"
            outcome["reason"] = str(verdict.get("reason", ""))[:120]
            outcome["answer"] = answer[:200]
        except Exception as exc:  # noqa: BLE001 - an error is a category, not a crash
            outcome["reason"] = f"{type(exc).__name__}"
        finally:
            elapsed = time.perf_counter() - started
            latencies.append(elapsed)
            outcome["seconds"] = round(elapsed, 2)

        results.append(outcome)
        print(f"{outcome['id']:>4} {outcome['verdict']:<5} {outcome['seconds']:>6}s {outcome['reason']}")

    passed = sum(1 for r in results if r["verdict"] == "PASS")
    failed = sum(1 for r in results if r["verdict"] == "FAIL")
    errored = sum(1 for r in results if r["verdict"] == "ERROR")
    cost = (prompt_tokens / 1_000_000) * input_price + (completion_tokens / 1_000_000) * output_price

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "model": os.getenv("GROQ_PRIMARY_MODEL", ""),
        "judge_model": os.getenv("JUDGE_MODEL", ""),
        "cases": len(results),
        "passed": passed,
        "failed": failed,
        "errored": errored,
        "pass_rate": round(passed / len(results), 3) if results else 0,
        "p95_latency_seconds": round(_p95(latencies), 2),
        "mean_latency_seconds": round(statistics.fmean(latencies), 2) if latencies else 0,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "cost_per_request_usd": round(cost / len(results), 6) if results else 0,
        "results": results,
    }

    os.makedirs("evals/reports", exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = os.path.join("evals/reports", f"report-{stamp}.json")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=1)

    print(
        f"pass {passed}/{len(results)} | fail {failed} | error {errored} | "
        f"p95 {report['p95_latency_seconds']}s | cost/req {report['cost_per_request_usd']} USD"
    )
    print(f"report: {path}")
    return 0 if failed == 0 and errored == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
