# Full FDE Engagement Simulation

An illustrative end-to-end FDE engagement for supplier invoice review in a
mid-sized financial services company. It includes discovery, scope, solution
design, deployment and operations, adoption, and productization.

> **Scenario boundary:** This is a simulated engagement, not a record of actual
> interviews, customer data, or validated savings. Persona notes and baseline
> numbers below are explicit planning hypotheses. Confirm them with the
> customer during discovery before treating them as facts or commitments.

## Deliverables

1. [Discovery](discovery.md) — stakeholder map, current-state workflow,
   synthesized persona interview hypotheses, measurable problem statement,
   and constraints.
2. [Scoping](scoping.md) — release boundaries, SMART success metrics, risks,
   and exit criteria.
3. [Solution design](solution-design.md) — architecture, technology rationale,
   IAM/data controls, and evaluation strategy.
4. [Deployment and operations](deployment-operations.md) — deployment model,
   IAM/secrets, observability, incident and rollback procedures, and ownership.
5. [Adoption and change management](adoption.md) — training, pilot expansion,
   executive reporting, and stakeholder demo script.
6. [Productization review](productization.md) — reusable components, platform
   gaps, value opportunities, and roadmap.

## Runnable core pattern

The local Python example uses only the standard library and synthetic records.
It extracts invoice fields from sample text, checks them against supplied
purchase-order and contract records, and returns either `matched` or
`needs_review`. It never posts an invoice, changes a ledger, or makes a payment.

```powershell
python -m fde_engagement.run_demo
python -m unittest discover -s fde_engagement/tests -v
python -m fde_engagement.evaluate
```

The benchmark dataset and generated baseline report are in this directory.
The benchmark tests deterministic synthetic examples; it is not evidence of
production accuracy. See [evaluation plan](solution-design.md#evaluation-plan)
for how to establish a representative, approved golden set.

## File map

| File | Purpose |
|---|---|
| `discovery.md` | Discovery artifacts and explicitly hypothetical persona notes |
| `scoping.md` | First-release scope, SMART targets, risk, exit gates |
| `solution-design.md` | Architecture, technical/security design, evaluation |
| `architecture.svg` | Solution architecture diagram |
| `deployment-operations.md` | Deployment, runbooks, and operational responsibilities |
| `adoption.md` | Pilot, training, communications, and demo script |
| `productization.md` | Reusable capabilities and roadmap |
| `invoice_agent.py` | Typed extraction, comparison, and safe review decision |
| `benchmark.json` / `evaluate.py` | Synthetic golden examples and evaluation runner |
| `tests/` | Focused tests for extraction and decision guardrails |
