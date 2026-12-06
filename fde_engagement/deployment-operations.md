# 4. Deployment and operations

## Deployment model

**Recommendation:** private-cloud/VPC deployment in the customer's approved
region, integrated privately with the existing document, procurement, and
contract systems. This is a proposed pilot topology, not a deployed service.
It balances data residency, enterprise identity, managed encryption, and
integration with the company's systems. Use an on-premises OCR/runtime only
if policy requires it and the customer can operate it. Do not select SaaS
document processing until security, legal, retention, and subprocessor review
is complete.

The pilot runs in a segregated non-production environment with synthetic or
approved masked data. Production pilot processing remains read-only. Separate
development, test, and production accounts/projects; use private network
endpoints, egress restrictions, and infrastructure-as-code reviewed by IT.

## IAM and secrets

- Workforce sign-in through enterprise IdP (OIDC/SAML), MFA, conditional
  access, and centralized offboarding.
- Roles: reviewer, approver (existing policy role), audit reader, service
  operator, security administrator. Enforce least privilege and separation of
  duties; no shared accounts.
- Workload identity for services; read-only service roles for source systems.
  No service role can approve, post, or pay invoices.
- Store credentials in enterprise secret manager; rotate automatically where
  supported, log secret access, and never inject secrets into source or images.
- Quarterly access recertification and time-bound privileged access.

## Observability

Emit structured, access-controlled records with correlation ID, document
reference (opaque ID), stage, version, result/reason code, latency, actor,
and source freshness. Do not log document contents, bank information, or
secrets. Capture:

- **Metrics:** intake count, queue age, stage latency, extraction coverage,
  abstention, reviewer corrections, mismatch types, false-clean-match
  sampling, uptime, dependency error rates.
- **Traces:** correlation through intake, extraction, PO/contract lookup, rule
  evaluation, and review save; redact sensitive attributes.
- **Audit:** immutable input/version reference, extracted values and evidence
  references, rule/version, recommendation, human edits/disposition, identity,
  and timestamps under the approved retention schedule.
- **Alerts:** unauthorized access, missing audit events, source staleness,
  queue backlog/SLA breach, rising exceptions, quality threshold breach,
  service errors/latency, and unexpected egress.

## Rollback and incident response

### Rollback

1. Disable new intake/recommendations with the feature flag; preserve
   correlation and audit evidence.
2. Route invoices to the established manual workflow; reconcile the queue so
   no item is lost or processed twice.
3. Pin the previous signed application/rule/OCR versions. Do not roll back
   schema or decision records destructively.
4. Verify source connectivity, audit completeness, quality tests, and a
   canary cohort before the accountable owners authorize restart.
5. Notify AP, compliance, IT, and sponsor; document cause, impact, and
   recovery evidence.

### Incident playbook

- **Suspected data exposure:** security incident channel immediately; disable
  affected access/egress, preserve logs, engage privacy/legal, follow customer
  notification obligations.
- **Incorrect recommendation/control breach:** halt recommendations, freeze
  affected versions, identify and re-review the impacted cohort, notify
  compliance and AP, record corrective actions.
- **Source outage or stale PO/contract:** stop classification for affected
  records; queue for manual review and show source timestamp.
- **Availability/queue outage:** use manual fallback and reconcile on recovery.

## Operational ownership

| Activity | Accountable | Responsible / consulted |
|---|---|---|
| Business outcomes and funding | CFO sponsor | AP manager, product owner |
| Control policy and expansion approval | Compliance officer | Internal audit, legal |
| Daily queue and manual fallback | AP process owner | Procurement reviewers |
| Service, integrations, SLO, backup | IT service owner | Platform/engineering |
| Access, threat response, incident lead | Security owner | IT, privacy/legal |
| Evaluation, release evidence, drift | Product/evaluation owner | AP, compliance, engineering |

Name real individuals and escalation contacts in the pilot runbook before
launch. The roles above are scenario roles, not actual named owners.
