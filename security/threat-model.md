# Security review and threat model

## Scope and trust boundaries

This demonstrator has an unauthenticated HTTP boundary, a deterministic router, customer-scoped simulated tools, an optional hosted response composer, and a local SQLite database. The sample supervisor role header is intentionally not production authentication. Seed records and the simulated backend are not real customer data.

## Threats and controls

| Threat | Control in this project | Production requirement |
|---|---|---|
| Oversized, malformed, or control-character input | JSON shape, ID, length, and control-character validation in `security/guardrails.py` | Rate limits, schema gateway, abuse monitoring |
| Cross-customer order/policy lookup | Every business tool checks the record's `customer_id`; failures reveal no record details | Obtain identity from authenticated claims, never caller-supplied identity |
| Prompt injection causing unauthorized action | Routing/tool execution is deterministic; response model receives only verified facts and has no tools; refund always waits for a separate approval | Adversarial model testing, policy engine, independent authorization |
| Unauthorized or self-approved refund | Separate supervisor endpoint; role check; requester cannot approve own request; state transition is one-way | OIDC/RBAC, signed identity claims, dual control and transaction limits |
| Secret exposure | API key read from environment; no key in logs or source | Secret manager, rotation, scoped credentials, TLS |
| Unsafe or untraceable operations | JSON request logs and durable audit events for refund creation/approval | Central protected log storage, retention policy, alerting |
| Database loss or concurrent multi-replica writes | SQLite persistence is adequate for a local single-instance demo | Managed database, encrypted backups, migrations, HA and access control |

## Known limitations and release gates

- `X-Role` is spoofable; do not expose the demo approval endpoint as a real authorization boundary.
- The in-memory backend is illustrative and cannot issue a real refund.
- SQLite is configured for a single API instance; no distributed locking or tenant-level database encryption is included.
- Optional model output is not treated as an authorization or tool instruction. If the hosted API fails, the request returns an error instead of silently switching behavior.
- Before production: replace sample identity with authenticated claims, use real least-privilege service credentials, add rate limiting, encrypt and retain data according to policy, run dependency/image scanning, and conduct abuse and recovery tests.
