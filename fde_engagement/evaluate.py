"""Evaluate the illustrative invoice agent on its synthetic benchmark."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

from fde_engagement.invoice_agent import Contract, PurchaseOrder, review_invoice


ROOT = Path(__file__).resolve().parent


def evaluate() -> dict[str, object]:
    cases = json.loads((ROOT / "benchmark.json").read_text(encoding="utf-8"))
    outcomes: list[dict[str, object]] = []
    correct = 0
    false_clean_matches = 0
    for case in cases:
        supplier = case["supplier"]
        po_id = "PO-4102" if supplier == "Northwind Office" else "PO-2200"
        purchase_orders = {
            po_id: PurchaseOrder(
                po_id, supplier, "USD", Decimal(case["po_max"])
            )
        }
        contracts = (
            {supplier: Contract(supplier, "USD", Decimal(case["contract_max"]))}
            if case.get("contract_exists", True)
            else {}
        )
        result = review_invoice(case["invoice"], purchase_orders, contracts)
        passed = result.status == case["expected_status"]
        correct += int(passed)
        false_clean_matches += int(
            result.status == "matched" and case["expected_status"] != "matched"
        )
        outcomes.append(
            {
                "id": case["id"],
                "expected": case["expected_status"],
                "actual": result.status,
                "pass": passed,
                "findings": list(result.findings),
            }
        )
    count = len(cases)
    return {
        "benchmark": "synthetic-invoice-review-v1",
        "warning": "Synthetic deterministic test only; not production accuracy evidence.",
        "cases": count,
        "outcome_accuracy": round(correct / count, 4),
        "false_clean_matches": false_clean_matches,
        "estimated_local_cost_usd": 0.0,
        "details": outcomes,
    }


def main() -> int:
    result = evaluate()
    rendered = json.dumps(result, indent=2)
    (ROOT / "benchmark-results.json").write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0 if result["false_clean_matches"] == 0 and result["outcome_accuracy"] == 1.0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
