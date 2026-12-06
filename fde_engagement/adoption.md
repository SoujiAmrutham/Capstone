# 5. Adoption and change management

## Training plan

| Audience | Format | Content | Readiness check |
|---|---|---|---|
| AP/procurement reviewers | 60-minute hands-on workshop plus job aid | Queue workflow, evidence inspection, corrections, reason codes, escalation, manual fallback | Complete 3 practice cases and identify when to abstain |
| Approvers/compliance | 45-minute control walkthrough | Recommendation vs approval, evidence/audit view, segregation of duties, incident escalation | Approve a simulated case through existing policy; audit evidence retrievable |
| IT/service desk | 60-minute runbook exercise | Health dashboard, source outage, feature flag, rollback, access escalation | Tabletop exercise meets recovery checklist |
| Executives | 20-minute outcome briefing | Pilot boundaries, guardrails, measured impact, decision gates | Sponsor confirms target and expansion criteria |

Provide accessible quick-reference material, office hours during the first
two weeks, and a named champion in each pilot team. Training emphasizes that
automation is a recommendation, not an authority, and users must inspect
evidence and report incorrect outputs.

## Pilot rollout sequence

1. **Discovery and baseline (weeks 1-2):** interview stakeholders, map current
   process, sample volumes, time a representative cohort, approve data and
   evaluation protocol.
2. **Shadow mode (weeks 3-4):** process approved copies without showing
   recommendations to decision makers; compare to adjudicated outcomes and
   tune only through versioned review.
3. **Assisted queue (weeks 5-6):** one team, narrow invoice cohort, human
   review of every case; daily issue review and manual fallback.
4. **Controlled expansion (weeks 7-8):** expand only after scoping exit
   criteria pass; monitor quality by layout/vendor and sample decisions.
5. **Scale decision:** CFO, compliance, AP, IT, and security review measured
   results, incident history, quality confidence, total costs, and support
   capacity before any broader release.

Expansion criteria and pause conditions are specified in [scoping.md](scoping.md).

## Executive communication and dashboard

- Weekly one-page update: cohort/denominator, median active review time vs
  baseline, clean-match precision, exception/abstention rate, audit
  completeness, adoption, availability, incidents, costs, and decisions
  required.
- Monthly steering review: trend and confidence intervals, subgroup outcomes,
  user feedback, net-benefit model, risks, change log, next gate.
- Dashboard labels estimated vs directly measured values; no unqualified
  “hours saved” claims. Exclude personal data and invoice content.
- Escalate immediately for any control breach, high-severity incident, or
  quality guardrail breach; do not wait for the weekly meeting.

## Final stakeholder demo script (15 minutes)

1. **2 min — problem and boundaries:** state baseline is a hypothesis until
   measured; reiterate no automatic payment/posting.
2. **3 min — clean synthetic invoice:** show extracted fields, source
   evidence, PO/contract versions, comparison result, and audit trail.
3. **3 min — exception examples:** show amount over contract, wrong supplier,
   missing invoice ID, and stale/missing source; observe `needs_review`.
4. **2 min — human disposition:** demonstrate correction/reason capture and
   attributable audit record; do not use real financial data in the demo.
5. **2 min — operational view:** show quality/latency/queue metrics, drift
   alert example, feature flag, and manual fallback.
6. **3 min — decisions:** ask CFO about benefit threshold, compliance about
   control acceptance, AP about workflow usability, and IT/security about
   readiness blockers. Record owners and dates for actions.
