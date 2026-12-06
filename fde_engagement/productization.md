# 6. Productization review

## Reusable components

- Typed extraction schema with evidence references and explicit unknowns.
- Configurable deterministic comparison/rule engine with versioned policy.
- Human review queue and reason-code vocabulary.
- Audit event model, correlation IDs, and evidence-retention adapter.
- Golden-set curation, adjudication, regression, and drift-monitoring
  workflow.
- Secure source-system connectors, identity/role mapping, and operations
  runbooks.
- Adoption materials and value-measurement framework reusable across
  regulated document workflows.

Keep customer-specific contract language, tolerances, mappings, access
policies, and retention configurations isolated and tenant-scoped. Reuse
interfaces and controls; do not reuse one customer's documents, labels, or
confidential policy data for another customer.

## Product opportunities

1. **Evidence-first review workbench:** citations at field level, reviewer
   correction, and transparent decision history.
2. **Connector framework:** read-only ERP, procurement, and contract adapters
   with source freshness and reconciliation.
3. **Policy/rules management:** versioned rules, approval workflow, dry-run,
   impact analysis, and rollback.
4. **Evaluation operations:** secure golden-set labeling, subgroup metrics,
   release gates, and drift alarms.
5. **Control and audit export:** retention-aware reports for internal audit
   and compliance sampling.
6. **Document quality triage:** route unreadable, unsupported, or suspicious
   inputs without attempting to “repair” unknown facts.

## Platform gaps / investment needs

- Robust OCR/layout evidence and confidence calibration across document
  formats/languages.
- Idempotent duplicate detection and reconciliation with authoritative invoice
  state.
- Multi-tenant isolation, managed key separation, retention/deletion proofs,
  and private network deployment patterns.
- Enterprise role integration, immutable audit archive, alerting, and
  operational SLO tooling.
- Human-label workflows and statistically sound subgroup evaluation.
- Change management: accessible UI, correction feedback governance, and
  quality-based feature controls.

## Long-term value and roadmap

| Horizon | Recommendation | Gate |
|---|---|---|
| 0-3 months | Validate baseline; run synthetic then masked shadow cohort; deliver review queue, evidence, and audit | Privacy/security approval; quality baseline; manual fallback |
| 3-6 months | Add approved read-only source connectors, layout coverage, duplicate checks, controlled team expansion | Blind-set precision, audit, adoption, and net-benefit gates |
| 6-12 months | Package reusable connector/rules/evaluation platform; consider other document workflows only after independent control review | Customer-specific risk assessment and support capacity |
| 12+ months | Evaluate narrowly scoped write-back only if business case warrants it | Separate formal control design, dual approval, idempotency, reconciliation, rollback, and executive authorization |

Measure value as end-to-end cost and risk reduction: labor including review
and exception handling, throughput, rework, late fees/discount capture where
measurable, error exposure, and platform operating cost. Do not count
automated classifications as realized savings until a validated process and
staffing impact show it.
