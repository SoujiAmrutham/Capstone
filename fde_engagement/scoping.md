# 2. Scoping

## First-release scope

### In scope

- One agreed business unit, invoice format cohort, and currency set.
- Controlled ingestion of customer-approved invoice copies, initially through
  a pilot upload/staging location or read-only integration.
- Extraction of supplier, invoice ID/date, PO ID, currency, and total amount.
- Comparison to customer-approved PO and contract snapshots with visible
  field-level evidence and deterministic configurable tolerances.
- Outcome labels: `matched` (candidate for human verification) or
  `needs_review` with explicit reason codes.
- Reviewer queue, correction capture, human decision, and immutable decision
  audit record.
- Read-only pilot reporting, evaluation, monitoring, and rollback.

### Out of scope

- Autonomous invoice approval, accounting entry, payment, vendor bank changes,
  or supplier communication.
- Replacing ERP, procurement, contract lifecycle, or records-management
  systems.
- General contract interpretation, fraud determination, tax advice, or
  unsupported document formats/languages.
- Broad rollout across all entities, vendors, jurisdictions, and currencies.
- Training a foundation model on customer data or unapproved third-party
  processing.
- Promising savings before baseline and pilot measurement.

## SMART success metrics

Targets are **pilot hypotheses** pending customer baseline, risk acceptance,
and statistical review. All metrics are calculated on the declared cohort and
reported with denominators.

| Type | Metric and target | Measurement / owner |
|---|---|---|
| Primary | Reduce median active reviewer minutes per in-scope invoice by ≥30% versus the measured four-week baseline by pilot week 8 | Workflow timestamps and sampled time study; AP process owner |
| Guardrail | 0 autonomous approval/payment actions; 100% of mismatches, missing critical fields, low-confidence results, or policy exceptions enter human review | Decision audit and exception queue; compliance control owner |
| Quality | Clean-match precision ≥99% and critical-field exact match ≥99.5% on a blinded, adjudicated representative validation set before expanding automation suggestions | Gold labels and independent adjudication; evaluation lead |
| Completeness | 100% of pilot outcomes include source document/version, field evidence, rule version, timestamp, actor, and final disposition | Automated audit completeness check; compliance |
| Adoption | ≥80% of invited pilot reviewers use the queue weekly and ≥70% of eligible invoices are processed through it by week 6 | Product telemetry; AP manager |
| Business | Demonstrate a positive projected annual net benefit after software, integration, review, and operations costs using measured volumes by pilot close | CFO-approved value model; finance sponsor |
| Reliability | ≥99.5% monthly availability during pilot service hours and p95 queue response <5 seconds, excluding source-system outages | Service metrics; IT service owner |

Do not treat a missed target as permission to weaken controls. Re-scope,
improve, or stop based on the risk review.

## Risk assessment

| Risk | Likelihood / impact | Mitigation and owner |
|---|---|---|
| Incorrect clean-match classification | Medium / Critical | High precision threshold; deterministic checks; blind set; human verification; kill switch. Compliance + product |
| Poor scans/layout variation | High / High | Cohort restriction, image-quality gate, abstain on uncertain fields, track format coverage. AP + engineering |
| Wrong/missing PO or contract source | Medium / High | Read-only authoritative source, freshness/version checks, show source metadata, fail closed. Procurement + IT |
| Sensitive financial data exposure | Low-medium / Critical | Data minimization, approved region, encryption, private connectivity, least privilege, retention/deletion. Security |
| Automation bias / user over-trust | Medium / High | Label candidates not approvals, show evidence and uncertainty, training, sampled double-review. AP + compliance |
| Integration delay / source instability | Medium / Medium | Staged file-based pilot, explicit dependencies, reconciliation, operational fallback. IT |
| Benefit case overstated | Medium / High | Baseline time study and net-cost model including exceptions and run costs. CFO sponsor |
| Audit gap or mutable evidence | Low-medium / Critical | Append-only event history, access separation, retention lock where required, periodic audit test. Compliance + IT |

## Exit criteria

**Pilot entry:** named executive, process, data, and control owners; signed
scope; approved DPIA/security review; validated data flow; labeled gold set;
baseline protocol; training and fallback documented; kill switch tested.

**Expand:** quality and guardrail targets pass on the agreed blind set and
sampled live cohort; audit completeness is 100%; no unresolved critical
security/control issues; users meet adoption threshold; reliability and
fallback pass; CFO validates net-benefit model; compliance signs off.

**Pause/rollback:** any unauthorized financial side effect, confirmed
high-severity data exposure, critical audit gap, critical-field precision
below threshold, or inability to fall back. Route work to the established
manual process until the accountable owners authorize restart.
