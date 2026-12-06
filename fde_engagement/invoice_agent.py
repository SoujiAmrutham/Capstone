"""Deterministic invoice extraction and evidence-based review recommendation."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Mapping


@dataclass(frozen=True)
class InvoiceFields:
    supplier: str | None
    invoice_id: str | None
    invoice_date: str | None
    po_id: str | None
    currency: str | None
    total: Decimal | None


@dataclass(frozen=True)
class PurchaseOrder:
    po_id: str
    supplier: str
    currency: str
    maximum_total: Decimal


@dataclass(frozen=True)
class Contract:
    supplier: str
    currency: str
    maximum_total: Decimal


@dataclass(frozen=True)
class ReviewResult:
    status: str
    fields: InvoiceFields
    findings: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        fields = asdict(self.fields)
        if self.fields.total is not None:
            fields["total"] = str(self.fields.total)
        return {"status": self.status, "fields": fields, "findings": list(self.findings)}


_FIELD = {
    "supplier": re.compile(r"(?im)^\s*Supplier\s*:\s*(.*?)\s*$"),
    "invoice_id": re.compile(r"(?im)^\s*Invoice\s*(?:ID|No\.?)\s*:\s*([A-Za-z0-9._/-]+)\s*$"),
    "invoice_date": re.compile(r"(?im)^\s*Invoice\s*Date\s*:\s*(\d{4}-\d{2}-\d{2})\s*$"),
    "po_id": re.compile(r"(?im)^\s*(?:PO|Purchase Order)\s*(?:ID|No\.?)?\s*:\s*([A-Za-z0-9._/-]+)\s*$"),
    "total": re.compile(
        r"(?im)^\s*(?:Total|Invoice Total)\s*:\s*([A-Z]{3})\s+(-?\d+(?:\.\d{1,2})?)\s*$"
    ),
}


def _capture(text: str, key: str) -> str | None:
    match = _FIELD[key].search(text)
    return match.group(1).strip() if match else None


def extract_invoice(text: str) -> InvoiceFields:
    """Extract only recognized labeled fields; do not infer missing values."""
    supplier = _capture(text, "supplier")
    invoice_id = _capture(text, "invoice_id")
    invoice_date = _capture(text, "invoice_date")
    if invoice_date:
        try:
            date.fromisoformat(invoice_date)
        except ValueError:
            invoice_date = None

    po_id = _capture(text, "po_id")
    total_match = _FIELD["total"].search(text)
    currency: str | None = None
    total: Decimal | None = None
    if total_match:
        currency = total_match.group(1)
        try:
            total = Decimal(total_match.group(2))
        except InvalidOperation:
            total = None

    return InvoiceFields(
        supplier=supplier or None,
        invoice_id=invoice_id or None,
        invoice_date=invoice_date,
        po_id=po_id or None,
        currency=currency,
        total=total,
    )


def review_invoice(
    text: str,
    purchase_orders: Mapping[str, PurchaseOrder],
    contracts: Mapping[str, Contract],
) -> ReviewResult:
    """Compare extracted fields with reference records and abstain on uncertainty."""
    fields = extract_invoice(text)
    findings: list[str] = []
    required = {
        "supplier": fields.supplier,
        "invoice_id": fields.invoice_id,
        "invoice_date": fields.invoice_date,
        "po_id": fields.po_id,
        "currency": fields.currency,
        "total": fields.total,
    }
    for name, value in required.items():
        if value is None:
            findings.append(f"missing_or_invalid_{name}")

    if fields.total is not None and fields.total <= Decimal("0"):
        findings.append("non_positive_total")

    po = purchase_orders.get(fields.po_id or "")
    contract = contracts.get(fields.supplier or "")
    if fields.po_id and po is None:
        findings.append("purchase_order_not_found")
    if fields.supplier and contract is None:
        findings.append("contract_not_found")

    if po is not None and fields.supplier:
        if fields.supplier.casefold() != po.supplier.casefold():
            findings.append("supplier_does_not_match_purchase_order")
    if contract is not None and fields.supplier:
        if fields.supplier.casefold() != contract.supplier.casefold():
            findings.append("supplier_does_not_match_contract")
    if po is not None and fields.currency and fields.currency != po.currency:
        findings.append("currency_does_not_match_purchase_order")
    if contract is not None and fields.currency and fields.currency != contract.currency:
        findings.append("currency_does_not_match_contract")
    if fields.total is not None and po is not None and fields.total > po.maximum_total:
        findings.append("total_exceeds_purchase_order")
    if fields.total is not None and contract is not None and fields.total > contract.maximum_total:
        findings.append("total_exceeds_contract")

    return ReviewResult(
        status="matched" if not findings else "needs_review",
        fields=fields,
        findings=tuple(findings),
    )
