"""Strict request validation at the API boundary."""

from __future__ import annotations

import re
from dataclasses import dataclass


class InputError(ValueError):
    """A request failed validation."""


@dataclass(frozen=True)
class ChatInput:
    session_id: str
    customer_id: str
    message: str


_SAFE_ID = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


def validate_chat_input(payload: object) -> ChatInput:
    if not isinstance(payload, dict):
        raise InputError("Request body must be a JSON object")
    session_id = payload.get("session_id")
    customer_id = payload.get("customer_id")
    message = payload.get("message")
    if not isinstance(session_id, str) or not _SAFE_ID.fullmatch(session_id):
        raise InputError("session_id must be 1-64 letters, numbers, underscores, or hyphens")
    if not isinstance(customer_id, str) or not _SAFE_ID.fullmatch(customer_id):
        raise InputError("customer_id must be 1-64 letters, numbers, underscores, or hyphens")
    if not isinstance(message, str) or not message.strip():
        raise InputError("message must be a non-empty string")
    if len(message) > 2000:
        raise InputError("message must be at most 2000 characters")
    if any(ord(char) < 32 and char not in "\t\n\r" for char in message):
        raise InputError("message contains unsupported control characters")
    return ChatInput(session_id, customer_id, message.strip())
