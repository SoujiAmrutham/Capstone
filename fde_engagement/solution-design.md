# 3. Solution design

## Architecture

See [architecture.svg](architecture.svg).

1. **Controlled intake:** authenticated staging API or approved document
   repository; malware/type/size checks; immutable document ID and version.
2. **Extraction service:** OCR/layout adapter and field extractor returning
   values, confidence, and source page/bounding-box evidence. The included
   sample uses deterministic regexes on synthetic text.
3. **Policy/comparison engine:** reads versioned PO and contract snapshots;
   applies deterministic identity, amount, currency, date, and tolerance rules.
4. **Review workbench:** displays source evidence, findings, and versions;
   users correct fields and record disposition with human identity.
5. **Audit/evaluation store:** append-only decision events and access logs;
   golden-set and live-quality monitoring.
6. **Integration boundary:** read-only ERP/procurement/contract adapters for
   pilot; no write-back or payment interface in release one.

## Technology choices

| Concern | Choice | Rationale / boundary |
|---|---|---|
| Core matching | Typed Python service with deterministic rules | Testable, explainable, low operational complexity; no model decides policy |
| Document OCR | Customer-approved managed OCR or approved private OCR service | Select only after residency, retention, quality, and procurement review |
| API/workbench | Existing internal application platform where feasible | Avoid parallel identity and user workflow; prototype can use a small API |
| Data and audit | Managed relational database plus immutable/retention-controlled audit archive | Transactions for review state; independent evidence retention |
| Runtime | Private cloud/VPC in an approved region, containerized | Private connectivity and deployment control; choose final provider with IT |
| Identity | Enterprise OIDC/SAML IdP, group-to-role mapping, MFA | Central lifecycle, least privilege, attributable human action |
| Secrets | Cloud secret manager / enterprise vault | Rotation, audit, no credentials in code/images |
| Telemetry | OpenTelemetry-compatible traces/metrics/logs to approved SIEM/APM | Correlation and alerting without logging invoice contents |

The sample requires Python 3.10+ and only the standard library. Production
vendor choices are recommendations to validate, not installed or configured
integrations.

## Security and control plan

- **IAM:** federated workforce identity, MFA, short-lived service identities,
  separate developer/operator/reviewer/approver roles, just-in-time privileged
  access, quarterly access reviews. Service accounts read only the required
  PO/contract fields and cannot create payments.
- **Approval:** system produces a review recommendation only. Existing
  segregation-of-duties applies to reviewer, approver, and payment releaser.
  Any future write-back requires a separate control assessment, explicit
  approval, idempotency, and reconciliation.
- **Data handling:** classify invoices and contracts; minimize extracted
  fields; use customer-approved region; prohibit unapproved model training;
  document subprocessors; set purpose-based retention and verified deletion.
- **Encryption:** TLS 1.2+ in transit, managed KMS-backed encryption at rest,
  key separation/rotation, encrypted backups; do not put secrets or document
  contents in logs.
- **Application controls:** strict schemas, file validation, malware scanning,
  tenant/object authorization, rate limits, output escaping, audit events,
  dependency scanning, secure SDLC, and tested backup/restore.
- **Threats:** document prompt injection, poisoned invoice instructions,
  cross-tenant access, replay/duplicate invoice, source mismatch, OCR
  hallucination, log leakage, and insider misuse. Treat document content as
  untrusted data; it must never change policy or trigger tools.

## Evaluation plan

### Golden set and targets

Build a customer-approved, de-identified or access-controlled set stratified
by supplier, layout, scan quality, currency, PO/contract complexity, and
exception type. Two reviewers label critical fields and outcome independently;
adjudicate disagreements. Freeze a blind holdout and record dataset, rule,
OCR, and model versions. Synthetic examples in `benchmark.json` only test the
sample implementation and do not replace this work.

Pre-pilot planning targets (ratified with compliance): supplier/PO/invoice ID
exact match ≥99.5%, amount and currency exact match ≥99.5%, clean-match
precision ≥99%, 100% recall for defined hard-stop exceptions, and zero
unreviewed low-confidence cases. Report per-field coverage, confusion matrix,
false-clean-match rate, abstention rate, and subgroup/layout results. A
reviewer-confirmed correction remains the source of truth.

### Drift and regression

- Run golden regression on every change to extraction, rules, OCR/model,
  integrations, and configuration; block deployment on a critical regression.
- Sample and independently label live outcomes weekly during pilot; monitor
  error, abstention, exception, missing-field, and layout/vendor distributions.
- Alert on any false clean match in a high-risk slice, precision below
  threshold, missing audit evidence, unusual distribution shift, or source
  freshness breach. Pause suggestions pending review.
- Version and retain test fixtures, prompts (if used), rules, dependencies,
  and evaluation outputs. Never adapt thresholds silently from production data.
- Review changes with AP, compliance, and security; publish a signed release
  report and retain rollback artifact.

## Runnable core agent pattern

`invoice_agent.py` illustrates the bounded agent/tool pattern: extract
structured fields, call a typed deterministic PO/contract comparison tool,
record reason codes, and abstain to a human queue on missing or inconsistent
evidence. It does not use a language model or execute financial actions.
Run `python -m fde_engagement.run_demo` and the tests from the repository root.
