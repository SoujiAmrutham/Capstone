# Deployment and operations

## Local Compose deployment

1. Copy `.env.example` to `.env`; keep `OPENAI_API_KEY` empty for the offline mode.
2. Run `docker compose up --build`.
3. Check `http://localhost:8000/health` and send a sample request from the README.
4. Stop with `docker compose down`. The named `capstone-data` volume is retained; `docker compose down -v` removes the demo database.

Compose reads `.env` for the optional model credential and mounts a persistent SQLite data volume. Do not commit `.env`. The image runs as a non-root user and has a health check.

## Observability and operations

- Structured JSON request logs go to stdout, with request ID, session ID, specialist, result status, and duration. Avoid logging message bodies or credentials.
- SQLite `audit_events` records support requests and refund lifecycle actions. Restrict access to the DB and logs; configure retention and backups to meet applicable privacy rules.
- Use `/health` for liveness. Configure deployment-level startup/readiness probes and alert on 5xx rate, model failures, latency, and persistent storage failures.
- This process is single-instance for the SQLite database. For multi-replica scaling, move sessions, approvals, and audit storage to a managed transactional database before scaling out. Keep the tool API stateless and horizontally scalable.

## Secrets and production hardening

Inject model credentials through a secret manager or orchestrator secret, not a checked-in file or image layer. Use a scoped key and rotation. Terminate TLS at a trusted ingress, enforce authenticated customer identity and supervisor roles, add per-customer rate limits, and use managed encrypted persistence. Replace the simulated backend with least-privilege business APIs and idempotent refund commands.

## Release, backup, and rollback

Build an immutable image tagged by commit SHA; run tests and the evaluation benchmark before promotion. Back up the database before schema changes and test restore. Deploy a new image gradually while monitoring errors and latency. On regression, route traffic back to the previous image tag; do not roll back a schema change without a tested backward-compatible migration or database restore. Reconcile any pending approvals before resuming business actions.
