"""Typed, customer-scoped tools for support operations."""

from __future__ import annotations

import re
import uuid
from dataclasses import asdict, dataclass
from typing import Any

from memory.store import MemoryStore
from tools.backend import ORDERS, POLICIES


class ToolError(RuntimeError):
    """A safe, expected business-tool failure."""


@dataclass(frozen=True)
class TrackingInput:
    customer_id: str
    order_id: str


@dataclass(frozen=True)
class TrackingOutput:
    order_id: str
    status: str
    eta: str
    carrier: str


@dataclass(frozen=True)
class InsuranceInput:
    customer_id: str
    policy_id: str


@dataclass(frozen=True)
class InsuranceOutput:
    policy_id: str
    status: str
    coverage: str
    expires: str


@dataclass(frozen=True)
class RefundInput:
    customer_id: str
    order_id: str


@dataclass(frozen=True)
class RefundOutput:
    approval_id: str
    order_id: str
    status: str
    amount: str


def _validate_id(value: str, pattern: str, label: str) -> str:
    normalized = value.strip().upper()
    if not re.fullmatch(pattern, normalized):
        raise ToolError(f"Invalid {label} format")
    return normalized


class SupportTools:
    def __init__(self, store: MemoryStore) -> None:
        self.store = store

    def track_order(self, request: TrackingInput) -> TrackingOutput:
        order_id = _validate_id(request.order_id, r"ORD-\d{4}", "order ID")
        order = ORDERS.get(order_id)
        if order is None or order["customer_id"] != request.customer_id:
            raise ToolError("Order was not found for this customer")
        return TrackingOutput(order_id, order["status"], order["eta"], order["carrier"])

    def lookup_insurance(self, request: InsuranceInput) -> InsuranceOutput:
        policy_id = _validate_id(request.policy_id, r"POL-\d{3}", "policy ID")
        policy = POLICIES.get(policy_id)
        if policy is None or policy["customer_id"] != request.customer_id:
            raise ToolError("Policy was not found for this customer")
        return InsuranceOutput(policy_id, policy["status"], policy["coverage"], policy["expires"])

    def request_refund(self, request: RefundInput) -> RefundOutput:
        order_id = _validate_id(request.order_id, r"ORD-\d{4}", "order ID")
        order = ORDERS.get(order_id)
        if order is None or order["customer_id"] != request.customer_id:
            raise ToolError("Order was not found for this customer")
        approval_id = f"APR-{uuid.uuid4().hex[:12].upper()}"
        self.store.create_refund(approval_id, request.customer_id, order_id, order["amount"])
        return RefundOutput(approval_id, order_id, "pending_approval", order["amount"])

    def approve_refund(self, approval_id: str, actor_id: str) -> dict[str, Any]:
        approval_id = _validate_id(approval_id, r"APR-[A-F0-9]{12}", "approval ID")
        return self.store.approve_refund(approval_id, actor_id)


def tool_result_dict(result: object) -> dict[str, Any]:
    return asdict(result)  # all tool outputs are frozen dataclasses
