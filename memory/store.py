"""Persistent session context, working memory, and audit trail."""

from __future__ import annotations

import json
import os
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class MemoryStore:
    def __init__(self, path: str | None = None) -> None:
        self.path = path or os.getenv("CAPSTONE_DB", "data/capstone.db")
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._db = sqlite3.connect(self.path, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._db.execute("PRAGMA foreign_keys = ON")
        self._initialize()

    def _initialize(self) -> None:
        with self._lock, self._db:
            self._db.executescript(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    customer_id TEXT NOT NULL,
                    working_memory_json TEXT NOT NULL DEFAULT '{}',
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL REFERENCES sessions(session_id),
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS audit_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    actor_id TEXT NOT NULL,
                    details_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS refund_approvals (
                    approval_id TEXT PRIMARY KEY,
                    customer_id TEXT NOT NULL,
                    order_id TEXT NOT NULL,
                    amount TEXT NOT NULL,
                    status TEXT NOT NULL,
                    requested_at TEXT NOT NULL,
                    requested_by TEXT NOT NULL,
                    approved_at TEXT,
                    approved_by TEXT
                );
                """
            )

    def add_message(self, session_id: str, customer_id: str, role: str, content: str) -> None:
        with self._lock, self._db:
            row = self._db.execute(
                "SELECT customer_id FROM sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
            if row and row["customer_id"] != customer_id:
                raise ValueError("Session belongs to a different customer")
            self._db.execute(
                """INSERT INTO sessions(session_id, customer_id, updated_at)
                   VALUES(?, ?, ?)
                   ON CONFLICT(session_id) DO UPDATE SET updated_at = excluded.updated_at""",
                (session_id, customer_id, _now()),
            )
            self._db.execute(
                "INSERT INTO messages(session_id, role, content, created_at) VALUES(?, ?, ?, ?)",
                (session_id, role, content, _now()),
            )

    def update_working_memory(self, session_id: str, key: str, value: object) -> None:
        with self._lock, self._db:
            row = self._db.execute(
                "SELECT working_memory_json FROM sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
            if row is None:
                return
            memory = json.loads(row["working_memory_json"])
            memory[key] = value
            self._db.execute(
                "UPDATE sessions SET working_memory_json = ?, updated_at = ? WHERE session_id = ?",
                (json.dumps(memory), _now(), session_id),
            )

    def get_session(self, session_id: str) -> dict[str, Any] | None:
        with self._lock:
            session = self._db.execute(
                "SELECT * FROM sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
            if session is None:
                return None
            messages = self._db.execute(
                """SELECT role, content, created_at FROM messages
                   WHERE session_id = ? ORDER BY id DESC LIMIT 20""",
                (session_id,),
            ).fetchall()
            result = dict(session)
            result["working_memory"] = json.loads(result.pop("working_memory_json"))
            result["messages"] = [dict(message) for message in reversed(messages)]
            return result

    def audit(self, event_type: str, actor_id: str, details: dict[str, object]) -> None:
        with self._lock, self._db:
            self._db.execute(
                "INSERT INTO audit_events(event_type, actor_id, details_json, created_at) "
                "VALUES(?, ?, ?, ?)",
                (event_type, actor_id, json.dumps(details), _now()),
            )

    def create_refund(
        self, approval_id: str, customer_id: str, order_id: str, amount: str
    ) -> None:
        with self._lock, self._db:
            self._db.execute(
                """INSERT INTO refund_approvals
                   (approval_id, customer_id, order_id, amount, status, requested_at, requested_by)
                   VALUES(?, ?, ?, ?, 'pending', ?, ?)""",
                (approval_id, customer_id, order_id, amount, _now(), customer_id),
            )
            self._db.execute(
                "INSERT INTO audit_events(event_type, actor_id, details_json, created_at) "
                "VALUES(?, ?, ?, ?)",
                (
                    "refund.requested",
                    customer_id,
                    json.dumps({"approval_id": approval_id, "order_id": order_id, "amount": amount}),
                    _now(),
                ),
            )

    def approve_refund(self, approval_id: str, actor_id: str) -> dict[str, Any]:
        with self._lock, self._db:
            row = self._db.execute(
                "SELECT * FROM refund_approvals WHERE approval_id = ?", (approval_id,)
            ).fetchone()
            if row is None:
                raise LookupError("Approval request not found")
            if row["status"] != "pending":
                raise ValueError("Approval request is not pending")
            if row["requested_by"] == actor_id:
                raise PermissionError("Requester cannot approve their own refund")
            self._db.execute(
                """UPDATE refund_approvals SET status = 'approved', approved_at = ?,
                   approved_by = ? WHERE approval_id = ?""",
                (_now(), actor_id, approval_id),
            )
            details = {
                "approval_id": approval_id,
                "order_id": row["order_id"],
                "amount": row["amount"],
            }
            self._db.execute(
                "INSERT INTO audit_events(event_type, actor_id, details_json, created_at) "
                "VALUES(?, ?, ?, ?)",
                ("refund.approved", actor_id, json.dumps(details), _now()),
            )
        return {**details, "status": "approved", "approved_by": actor_id}

    def close(self) -> None:
        with self._lock:
            self._db.close()
