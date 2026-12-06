# 1. Discovery

## Engagement framing

**Customer problem:** A mid-sized financial services company manually checks
supplier invoices against purchase orders (POs) and contracts. This consumes
staff time, creates inconsistent review decisions, and makes audit evidence
difficult to assemble.

**Evidence status:** The customer scenario is supplied by the capstone brief.
The stakeholder concerns and interview notes below are synthesized
*interview hypotheses* for planning a discovery conversation. No real
interviews, workflow observations, customer records, or time study were
performed. Validate or replace every hypothesis in a real engagement.

## Stakeholder map

| Persona / role | Influence | Primary concern | Discovery question |
|---|---:|---|---|
| CFO / economic sponsor | High | Quantified processing cost, cash controls, measurable benefit | What are invoice volumes, fully loaded review costs, and the cost of exceptions? |
| Compliance officer / control owner | High | Evidence, explainability, segregation of duties, retention | Which policy and regulatory controls must each decision satisfy? |
| Procurement users / daily operators | Medium-high | Usable exception queue, trust, minimal duplicate entry | Where do reviewers lose time and what evidence do they need on screen? |
| AP manager / process owner | High | Throughput, queue ownership, month-end service levels | What are the current volumes, SLA, rework rate, and escalation paths? |
| IT / security / data owners | High | Data residency, access, integration, operational risk | Which environments, identity provider, and approved data stores are available? |
| Legal / vendor management | Medium | Contract source of truth, vendor terms, liability | Who owns the authoritative contract and amendment records? |

## Current-state workflow

```mermaid
flowchart LR
  A[Invoice arrives by email or portal] --> B[AP user identifies supplier and invoice]
  B --> C[Find PO in procurement system]
  C --> D[Find applicable contract and amendments]
  D --> E[Manually compare supplier, identifiers, dates, currency, amounts]
  E --> F{Clear match?}
  F -- Yes --> G[Record approval and evidence]
  F -- No --> H[Email buyer or supplier; gather missing evidence]
  H --> I[Re-review and resolve discrepancy]
  I --> F
  G --> J[Enter or release invoice in finance system]
```

**Hypotheses to validate:** queue arrival and prioritization may be manual;
evidence may be spread across systems; exception resolution may rely on email;
approval and payment release are distinct actions. Map the real process,
system boundaries, and all handoffs with AP and procurement before designing
integrations.

## Synthesized persona interview notes (hypotheses, not actual interviews)

### CFO / finance sponsor

- **Hypothesis:** Wants a defensible business case tied to review minutes,
  exception rework, and late-payment/discount impacts—not an AI demo alone.
- **Hypothesis:** Will reject “savings” that count faster extraction but ignore
  human verification and operating costs.
- **Validate:** Monthly invoice volume by type; cost per review; baseline
  turnaround; cost of errors; benefit hurdle; acceptable payback period.

### Compliance officer / control owner

- **Hypothesis:** Needs a traceable record of input document version, extracted
  fields, source evidence, comparison rules, reviewer identity, and final
  decision.
- **Hypothesis:** Wants the system to route ambiguous cases to an authorized
  human and prohibit autonomous payment release.
- **Validate:** Retention schedule, audit sample requirements, approval matrix,
  acceptable evidence, data residency, model/vendor restrictions.

### Procurement/AP daily user

- **Hypothesis:** Trust requires showing the exact invoice/PO/contract evidence
  beside each field and explaining why an item was flagged.
- **Hypothesis:** Users will resist an extra dashboard that duplicates entry
  or produces too many low-value alerts.
- **Validate:** Shadow a representative shift; measure clicks, time, exception
  categories, handoffs, current tools, accessibility, and preferred workflow.

## Measurable problem statement

**Draft for validation:** “For the agreed invoice cohort, reduce median
hands-on review time by at least 30% from a measured four-week baseline within
an eight-week controlled pilot, while maintaining at least 99% precision for
automatically classified clean matches, routing every uncertain or policy
exception to a human, and recording complete evidence for 100% of decisions.”

The four-week baseline and targets are planning values, not known customer
facts. Confirm volume, cohort, baseline, confidence intervals, definitions,
and feasibility with stakeholders before locking the pilot charter.

## Constraints and non-negotiables

- The finance/ERP system remains the system of record.
- No autonomous posting, approval, or payment; a human authorized by existing
  policy owns final disposition and any release action.
- Every outcome must be explainable with source references, rule version,
  reviewer/action history, and timestamps.
- Customer-approved identity, data residency, encryption, retention, and
  vendor/model policies govern all processing.
- The initial release is read-only, narrow, observable, and reversible.
- Minimize data; do not send invoice data to an unapproved external model.
- Establish baseline and a labeled validation set before claiming savings or
  production readiness.
