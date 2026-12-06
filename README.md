# Medhas Academy | Module 14 Capstone

This repository contains two independent capstone projects. For the **Full FDE Engagement Simulation**, start at [fde_engagement/README.md](fde_engagement/README.md). For the **Production Multi-Agent Customer Support** project, follow the instructions below.

## Production Multi-Agent Customer Support

A runnable customer-support service for order tracking, refund requests, and insurance inquiries. A supervisor routes each request to a focused specialist; typed tools query a simulated backend; SQLite stores session context, working memory, and an audit trail. Refunds are requests only until a supervisor approves them.

The project runs locally with the Python standard library and simulated data. It does not need an API key. Set `OPENAI_API_KEY` to optionally use an OpenAI-compatible model for response wording; the model receives only the specialist's verified facts and has no tools or ability to authorize actions. Routing and business rules remain deterministic.

## Architecture

```text
HTTP client
    │
    ▼
Input validation + request logging ── Supervisor/router
                                         ├── Tracking specialist ── tracking tool ── simulated orders
                                         ├── Refund specialist ──── request tool ──── pending approval
                                         └── Insurance specialist ─ policy tool ───── simulated policies
    │                                              │
    ├── SQLite session + working memory            └── optional, tool-less response composer
    └── SQLite audit events
```

See [diagrams/architecture.svg](diagrams/architecture.svg), [security/threat-model.md](security/threat-model.md), and [ops/deployment.md](ops/deployment.md).

## Requirements and quick start

- Python 3.10+
- No third-party Python packages for local use
- Docker and Docker Compose are optional

```powershell
python -m unittest discover -s tests -v
python eval/run_eval.py
python app.py
```

The service listens on `http://localhost:8000`. Try the demo customer:

```powershell
Invoke-RestMethod -Method Post http://localhost:8000/chat `
  -ContentType 'application/json' `
  -Body '{"session_id":"demo-1","customer_id":"customer-1","message":"Where is order ORD-1001?"}'
```

Try a refund request:

```powershell
Invoke-RestMethod -Method Post http://localhost:8000/chat `
  -ContentType 'application/json' `
  -Body '{"session_id":"demo-1","customer_id":"customer-1","message":"Please refund order ORD-1001"}'
```

It returns a pending approval ID and does **not** issue the refund. Approve with the supervisor-only endpoint:

```powershell
Invoke-RestMethod -Method Post http://localhost:8000/approvals/APPROVAL_ID `
  -Headers @{ 'X-Role' = 'supervisor'; 'X-Actor-Id' = 'supervisor-1' }
```

In this local simulation, the role header is a demonstration boundary, not production authentication. Replace it with identity-provider backed authorization before deployment.

Other routes: `GET /health`; `GET /sessions/{session_id}`. Errors use JSON and appropriate HTTP status codes. The API binds to `0.0.0.0:8000`; configure `HOST` and `PORT` as needed.

## API contract

`POST /chat` accepts `{"session_id":"...","customer_id":"...","message":"..."}`. It returns `request_id`, `intent`, `agent`, `response`, and `tool_result`. Use only the seeded IDs documented in [tools/backend.py](tools/backend.py): customer-1 owns ORD-1001/ORD-1002 and POL-101; customer-2 owns ORD-2001 and POL-202.

`GET /sessions/{session_id}` returns that session's working memory and recent conversation. `POST /approvals/{approval_id}` requires `X-Role: supervisor` and `X-Actor-Id`; an approver cannot approve their own request.

## Evaluation

```powershell
python eval/run_eval.py
```

The benchmark has 24 cases including successful tool lookups, missing/unknown IDs, cross-customer access attempts, and prompt-injection-style requests. The script prints and writes `eval/results.json` with intent accuracy, expected-outcome accuracy, request latency, and local estimated cost. The offline simulated provider costs $0; optional hosted-model charges are not included in that local benchmark.

## Configuration

Copy `.env.example` to `.env` for Compose or set environment variables directly. `OPENAI_API_KEY` is optional; when configured, the response composer calls the OpenAI Chat Completions API using `OPENAI_MODEL` and `OPENAI_BASE_URL`. Never commit credentials. SQLite defaults to `data/capstone.db`; set `CAPSTONE_DB` to change it. Logs are JSON on stdout.

## Deployment and operations

Run `docker compose up --build`; the API is exposed on port 8000 and SQLite data persists in the `capstone-data` volume. See [ops/deployment.md](ops/deployment.md) for health checks, secrets, scaling, backup, monitoring, and rollback notes. The included in-memory simulated business backend and SQLite store are for a demonstrator; production deployment should replace them with authorized business APIs and managed, encrypted storage.

## Repository map

| Path | Purpose |
|---|---|
| `agents/` | Supervisor, specialist agents, optional constrained response model |
| `tools/` | Typed tool inputs/outputs and simulated business backend |
| `memory/` | Persistent session context, working memory, and audit records |
| `security/` | Validation and threat model |
| `eval/` | 24-case benchmark, runner, and baseline results |
| `ops/` | Structured logging and deployment runbook |
| `tests/` | Offline unit and integration tests |
| `diagrams/` | System architecture illustration |
