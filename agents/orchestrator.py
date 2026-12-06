"""Supervisor routing and lifecycle coordination for support agents."""

from __future__ import annotations

from memory.store import MemoryStore
from tools.support_tools import SupportTools

from agents.specialists import (
    AgentResult,
    ClarificationAgent,
    InsuranceAgent,
    RefundAgent,
    TrackingAgent,
    find_identifier,
)


class Supervisor:
    def __init__(self, store: MemoryStore) -> None:
        self.store = store
        tools = SupportTools(store)
        self.tools = tools
        self.agents = {
            "tracking": TrackingAgent(tools),
            "refund": RefundAgent(tools),
            "insurance": InsuranceAgent(tools),
        }
        self.clarification = ClarificationAgent()

    def handle(self, session_id: str, customer_id: str, message: str) -> AgentResult:
        lowered = message.lower()
        if find_identifier(message, "POL", 3) or any(
            word in lowered for word in ("insurance", "policy", "coverage", "claim")
        ):
            intent = "insurance"
        elif any(word in lowered for word in ("refund", "return", "money back")):
            intent = "refund"
        elif find_identifier(message, "ORD", 4) and "status" in lowered:
            intent = "tracking"
        elif any(
            word in lowered
            for word in ("track", "where is", "delivery", "shipment", "order status")
        ):
            intent = "tracking"
        else:
            intent = "clarification"

        self.store.add_message(session_id, customer_id, "user", message)
        agent = self.agents.get(intent)
        result = (
            agent.handle(customer_id, message)
            if agent
            else self.clarification.handle(customer_id, message)
        )
        self.store.add_message(session_id, customer_id, "assistant", result.response)
        self.store.update_working_memory(
            session_id,
            "last_request",
            {"intent": result.intent, "agent": result.agent, "evidence": result.evidence},
        )
        self.store.audit(
            "support.request",
            customer_id,
            {"session_id": session_id, "intent": result.intent, "agent": result.agent},
        )
        return result
