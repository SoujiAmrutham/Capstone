"""Standard-library HTTP API for the multi-agent support demonstrator."""

from __future__ import annotations

import json
import logging
import os
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import unquote, urlparse

from agents.model import ModelError
from agents.orchestrator import Supervisor
from memory.store import MemoryStore
from ops.observability import configure_logging
from security.guardrails import InputError, validate_chat_input

logger = configure_logging()
store = MemoryStore()
supervisor = Supervisor(store)


class RequestHandler(BaseHTTPRequestHandler):
    server_version = "SupportCapstone/1.0"

    def log_message(self, format: str, *args: object) -> None:
        logger.info("http_access", extra={"event": {"detail": format % args}})

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> object:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError as exc:
            raise InputError("Invalid Content-Length") from exc
        if length < 1 or length > 16_384:
            raise InputError("Request body must be between 1 and 16384 bytes")
        try:
            return json.loads(self.rfile.read(length))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise InputError("Request body must contain valid JSON") from exc

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            self._send_json(200, {"status": "ok"})
            return
        prefix = "/sessions/"
        if parsed.path.startswith(prefix):
            session_id = unquote(parsed.path[len(prefix):])
            if not session_id or "/" in session_id:
                self._send_json(400, {"error": "Invalid session ID"})
                return
            session = store.get_session(session_id)
            if session is None:
                self._send_json(404, {"error": "Session not found"})
            else:
                self._send_json(200, session)
            return
        self._send_json(404, {"error": "Not found"})

    def do_POST(self) -> None:
        started = time.perf_counter()
        request_id = str(uuid.uuid4())
        parsed = urlparse(self.path)
        try:
            if parsed.path == "/chat":
                request = validate_chat_input(self._read_json())
                result = supervisor.handle(
                    request.session_id, request.customer_id, request.message
                )
                self._send_json(
                    200,
                    {
                        "request_id": request_id,
                        "intent": result.intent,
                        "agent": result.agent,
                        "response": result.response,
                        "tool_result": result.tool_result,
                    },
                )
                logger.info(
                    "request_complete",
                    extra={
                        "event": {
                            "request_id": request_id,
                            "session_id": request.session_id,
                            "intent": result.intent,
                            "agent": result.agent,
                            "status": 200,
                            "duration_ms": round((time.perf_counter() - started) * 1000, 2),
                        }
                    },
                )
                return

            if parsed.path.startswith("/approvals/"):
                if self.headers.get("X-Role") != "supervisor":
                    self._send_json(403, {"error": "Supervisor role required"})
                    return
                actor_id = self.headers.get("X-Actor-Id", "")
                if not actor_id or len(actor_id) > 64:
                    self._send_json(400, {"error": "Valid X-Actor-Id header required"})
                    return
                approval_id = unquote(parsed.path[len("/approvals/"):])
                result = supervisor.tools.approve_refund(approval_id, actor_id)
                self._send_json(200, result)
                return
            self._send_json(404, {"error": "Not found"})
        except InputError as exc:
            self._send_json(400, {"error": str(exc), "request_id": request_id})
        except PermissionError as exc:
            self._send_json(403, {"error": str(exc), "request_id": request_id})
        except LookupError as exc:
            self._send_json(404, {"error": str(exc), "request_id": request_id})
        except ValueError as exc:
            self._send_json(409, {"error": str(exc), "request_id": request_id})
        except ModelError:
            logger.exception("model_request_failed", extra={"event": {"request_id": request_id}})
            self._send_json(502, {"error": "Configured response model request failed", "request_id": request_id})
        except Exception:
            logger.exception("request_failed", extra={"event": {"request_id": request_id}})
            self._send_json(500, {"error": "Internal server error", "request_id": request_id})


def main() -> None:
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    server = ThreadingHTTPServer((host, port), RequestHandler)
    logger.info("server_started", extra={"event": {"host": host, "port": port}})
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logger.info("server_stopping")
    finally:
        server.server_close()
        store.close()


if __name__ == "__main__":
    main()
