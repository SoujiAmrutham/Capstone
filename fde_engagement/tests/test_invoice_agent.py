from decimal import Decimal
import unittest

from fde_engagement.invoice_agent import Contract, PurchaseOrder, extract_invoice, review_invoice


class InvoiceAgentTests(unittest.TestCase):
    def setUp(self) -> None:
        self.purchase_orders = {
            "PO-4102": PurchaseOrder(
                "PO-4102", "Northwind Office", "USD", Decimal("1250.00")
            )
        }
        self.contracts = {
            "Northwind Office": Contract(
                "Northwind Office", "USD", Decimal("1200.00")
            )
        }

    def test_extracts_labeled_fields_without_guessing(self) -> None:
        fields = extract_invoice(
            "Supplier: Northwind Office\n"
            "Invoice No: INV-8841\n"
            "Invoice Date: 2026-11-18\n"
            "PO: PO-4102\n"
            "Total: USD 1180.00\n"
        )
        self.assertEqual(fields.invoice_id, "INV-8841")
        self.assertEqual(fields.total, Decimal("1180.00"))
        self.assertEqual(fields.currency, "USD")

    def test_clean_invoice_is_candidate_match_not_payment(self) -> None:
        result = review_invoice(
            "Supplier: Northwind Office\nInvoice No: INV-1\n"
            "Invoice Date: 2026-11-18\nPO: PO-4102\nTotal: USD 1180.00\n",
            self.purchase_orders,
            self.contracts,
        )
        self.assertEqual(result.status, "matched")
        self.assertEqual(result.findings, ())

    def test_missing_critical_field_abstains_to_review(self) -> None:
        result = review_invoice(
            "Supplier: Northwind Office\nInvoice Date: 2026-11-18\n"
            "PO: PO-4102\nTotal: USD 1180.00\n",
            self.purchase_orders,
            self.contracts,
        )
        self.assertEqual(result.status, "needs_review")
        self.assertIn("missing_or_invalid_invoice_id", result.findings)

    def test_contract_overage_and_wrong_supplier_never_match(self) -> None:
        for supplier, total in (("Northwind Office", "1200.01"), ("Other", "10.00")):
            with self.subTest(supplier=supplier, total=total):
                result = review_invoice(
                    f"Supplier: {supplier}\nInvoice No: INV-2\n"
                    f"Invoice Date: 2026-11-18\nPO: PO-4102\nTotal: USD {total}\n",
                    self.purchase_orders,
                    self.contracts,
                )
                self.assertEqual(result.status, "needs_review")

    def test_invalid_calendar_date_abstains(self) -> None:
        fields = extract_invoice(
            "Supplier: Northwind Office\nInvoice No: INV-3\n"
            "Invoice Date: 2026-02-31\nPO: PO-4102\nTotal: USD 10.00\n"
        )
        self.assertIsNone(fields.invoice_date)


if __name__ == "__main__":
    unittest.main()
