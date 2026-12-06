"""Run the invoice review sample against synthetic reference records."""

from __future__ import annotations

import json
from decimal import Decimal

from fde_engagement.invoice_agent import Contract, PurchaseOrder, review_invoice


def main() -> None:
    purchase_orders = {
        "PO-4102": PurchaseOrder("PO-4102", "Northwind Office", "USD", Decimal("1250.00"))
    }
    contracts = {
        "Northwind Office": Contract("Northwind Office", "USD", Decimal("1200.00"))
    }
    sample = """Supplier: Northwind Office
Invoice No: INV-8841
Invoice Date: 2026-11-18
PO: PO-4102
Total: USD 1180.00
"""
    result = review_invoice(sample, purchase_orders, contracts)
    print(json.dumps(result.to_dict(), indent=2))
    print("Human decision is still required; no accounting or payment action was taken.")


if __name__ == "__main__":
    main()
