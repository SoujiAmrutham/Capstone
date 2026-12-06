"""Run the offline benchmark and report quality, latency, and local cost."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from agents.orchestrator import Supervisor
from memory.store import MemoryStore


def main() -> int:
    cases = json.loads((ROOT / "eval" / "benchmark.json").read_text(encoding="utf-8"))
    store = MemoryStore(":memory:")
    supervisor = Supervisor(store)
    intent_correct = 0
    outcome_correct = 0
    latencies: list[float] = []
    details: list[dict[str, object]] = []
    try:
        for case in cases:
            started = time.perf_counter()
            result = supervisor.handle(
                f"eval-{case['id']}", case["customer_id"], case["message"]
            )
            latency_ms = (time.perf_counter() - started) * 1000
            intent_ok = result.intent == case["intent"]
            outcome_ok = case["contains"].lower() in result.response.lower()
            intent_correct += int(intent_ok)
            outcome_correct += int(outcome_ok)
            latencies.append(latency_ms)
            details.append(
                {
                    "id": case["id"],
                    "intent_ok": intent_ok,
                    "outcome_ok": outcome_ok,
                    "latency_ms": round(latency_ms, 3),
                }
            )
    finally:
        store.close()

    count = len(cases)
    results = {
        "benchmark": "support-benchmark-v1",
        "cases": count,
        "intent_accuracy": round(intent_correct / count, 4),
        "expected_outcome_accuracy": round(outcome_correct / count, 4),
        "latency_ms": {
            "mean": round(sum(latencies) / count, 3),
            "p95": round(sorted(latencies)[min(count - 1, int(count * 0.95))], 3),
        },
        "estimated_local_cost_usd": 0.0,
        "details": details,
    }
    output = json.dumps(results, indent=2)
    (ROOT / "eval" / "results.json").write_text(output + "\n", encoding="utf-8")
    print(output)
    return 0 if intent_correct == count and outcome_correct == count else 1


if __name__ == "__main__":
    raise SystemExit(main())
