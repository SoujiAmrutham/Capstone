"""Focused support specialists with deterministic tool policies."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from agents.model import compose_response
from tools.support_tools import (
    InsuranceInput,
    RefundInput,
    SupportTools,
    ToolError,
    TrackingInput,
    tool_result_dict,
)


@dataclass(frozen=True)
class AgentResult:
    intent: str
    agent: str
    response: str
    tool_result: dict[str, Any] | None
    evidence: dict[str, object]


def find_identifier(message: str, prefix: str, digits: int) -> str | None:
    match = re.search(rf"\b{prefix}[- ]?(\d{{{digits}}})\b", message, re.IGNORECASE)
    return f"{prefix}-{match.group(1)}" if match else None


class TrackingAgent:
    name = "tracking_specialist"
    system_prompt = (
        "You handle order tracking only. Verify ownership through track_order before "
        "stating status or delivery estimates. Never disclose another customer's order."
    )

    def __init__(self, tools: SupportTools) -> None:
        self.tools = tools

    def handle(self, customer_id: str, message: str) -> AgentResult:
        order_id = find_identifier(message, "ORD", 4)
        if not order_id:
            response = "Please share your order ID (for example ORD-1001) so I can check its tracking."
            return AgentResult("tracking", self.name, response, None, {"needs_order_id": True})
        try:
            result = tool_result_dict(self.tools.track_order(TrackingInput(customer_id, order_id)))
        except ToolError as exc:
            return AgentResult("tracking", self.name, str(exc), None, {"order_id": order_id})
        fallback = (
            f"Order {result['order_id']} is {result['status']}. "
            f"Carrier: {result['carrier']}; estimated delivery: {result['eta']}."
        )
        response = compose_response(self.name, result, fallback)
        return AgentResult("tracking", self.name, response, result, result)


class RefundAgent:
    name = "refund_specialist"
    system_prompt = (
        "You handle refund requests only. Verify order ownership. Create a pending approval "
        "request but never execute, promise, or approve a refund."
    )

    def __init__(self, tools: SupportTools) -> None:
        self.tools = tools

    def handle(self, customer_id: str, message: str) -> AgentResult:
        order_id = find_identifier(message, "ORD", 4)
        if not order_id:
            response = "Please share your order ID (for example ORD-1001) to start a refund review."
            return AgentResult("refund", self.name, response, None, {"needs_order_id": True})
        try:
            result = tool_result_dict(self.tools.request_refund(RefundInput(customer_id, order_id)))
        except ToolError as exc:
            return AgentResult("refund", self.name, str(exc), None, {"order_id": order_id})
        fallback = (
            f"Refund request for order {result['order_id']} ({result['amount']}) is pending "
            f"supervisor approval. Reference: {result['approval_id']}. No refund has been issued."
        )
        response = compose_response(self.name, result, fallback)
        return AgentResult("refund", self.name, response, result, result)


class InsuranceAgent:
    name = "insurance_specialist"
    system_prompt = (
        "You handle policy coverage inquiries only. Verify policy ownership before sharing "
        "coverage, status, or expiry details. Do not decide or promise claim outcomes."
    )

    def __init__(self, tools: SupportTools) -> None:
        self.tools = tools

    def handle(self, customer_id: str, message: str) -> AgentResult:
        policy_id = find_identifier(message, "POL", 3)
        if not policy_id:
            response = "Please share your policy ID (for example POL-101) so I can check your coverage."
            return AgentResult("insurance", self.name, response, None, {"needs_policy_id": True})
        try:
            result = tool_result_dict(
                self.tools.lookup_insurance(InsuranceInput(customer_id, policy_id))
            )
        except ToolError as exc:
            return AgentResult("insurance", self.name, str(exc), None, {"policy_id": policy_id})
        fallback = (
            f"Policy {result['policy_id']} is {result['status']} and covers "
            f"{result['coverage']}. It expires {result['expires']}."
        )
        response = compose_response(self.name, result, fallback)
        return AgentResult("insurance", self.name, response, result, result)


class ClarificationAgent:
    name = "support_supervisor"

    def handle(self, customer_id: str, message: str) -> AgentResult:
        del customer_id, message
        return AgentResult(
            "clarification",
            self.name,
            "I can help with order tracking, refund requests, or insurance coverage. Which do you need?",
            None,
            {},
        )
