---
type: Reference
title: "Phoenix Project, DevOps, Agile & Delivery Frameworks Manual"
description: "Operational comparison of Three Ways, DevOps/SRE, Waterfall, V-Model, Agile, Scrum, Kanban, Scrumban, XP, SAFe/LeSS, CMMI and ITIL v4."
tags: [quality, devops, agile, scrum, kanban, sre, cmmi, itil, phoenix-project]
status: stable
generated: { by: "agent:domain-arch", at: "2026-12-14T08:00:00Z" }
verified: []
stale_after: "2027-06-14"
---

# Phoenix, DevOps & Agile Delivery Manual

Reference table: [`../standards/it-phoenix-devops-agile-frameworks.md`](../standards/it-phoenix-devops-agile-frameworks.md).

## 1. Operationalizing the Three Ways

| Way | Practices | Observable signal |
| :--- | :--- | :--- |
| Flow | Value stream map, WIP limits, trunk-based development, CI/CD, infrastructure as code, automated environments | Lead time, deployment frequency, queue age |
| Feedback | Telemetry, SLO alerts, automated tests, peer review, production-like staging, canary, swarming | MTTR, change failure rate, escaped defects |
| Learning | Blameless postmortems, game days, chaos experiments, 20% improvement time, internal talks | Experiments per quarter, repeat-incident rate |

**Constraint hunt (TOC):** map the stream (code → build → test → deploy → operate); find the longest queue; fix it; re-measure. In *The Phoenix Project* the constraint is a person (Brent): remove by documenting, automating, cross-training.

## 2. Framework Comparison

| Framework | Unit of work | Cadence | Quality mechanism | Weak when |
| :--- | :--- | :--- | :--- | :--- |
| Waterfall | Phase deliverable | Phase gates | Reviews, formal test phase | Requirements volatile |
| V-Model | Spec-test pair | Level gates | Traceability, verification and validation | Fast learning needed |
| Scrum | Sprint increment | 1-4 weeks | Definition of Done, review, retrospective | Interrupt-driven work |
| Kanban | Flow item | Continuous | WIP limits, policies, cycle-time SLE | No cadence discipline |
| Scrumban | Item with sprint cadence | Hybrid | Planning cadence + WIP | Team wants rigid roles |
| XP | Story | Days | TDD, pairing, CI, refactoring | Needs organizational buy-in |
| SAFe | Feature across ART | 8-12-week PI | Inspect and Adapt, system demo | Heavy overhead for small orgs |
| LeSS | Product backlog item | Sprint | Scrum scaled with minimal roles | Needs org redesign |

## 3. Kanban Mechanics

1. Map the real workflow stages; add **explicit policies** (entry/exit criteria).
2. Set WIP per column by Little's Law: WIP ~ target throughput x target cycle time; start low, adjust.
3. Track cycle-time scatterplot and percentile **service level expectation** (e.g., 85% within 8 days).
4. Read **CFD**: parallel bands = stable; widening band = bottleneck; flat arrival line = starvation.
5. Cadences: replenishment, delivery planning, service delivery review, risk review, operations review.

## 4. Scrum Quality Controls

Definition of Done includes tests, review, docs, deployable. Sprint Review inspects the increment; retrospective produces one tracked improvement. Burn-up and escaped-defect count outrank velocity. Velocity is a planning aid, not a performance target.

## 5. SRE Operating Model

Define SLIs from user journeys; set SLOs from user pain, not infrastructure capability; compute error budget burn rate with multi-window alerts (fast 1h/slow 6h). Policy: budget exhausted → release freeze, reliability work first. Postmortem within 5 enterprise days; action items tracked to closure.

## 6. CMMI and ITIL Use

- CMMI: use as diagnostic of practice areas (e.g., planning, verification, causal analysis). Levels 4-5 need quantitative baselines (process performance models).
- ITIL 4: adopt practices incrementally (incident, problem, change enablement, service level management); keep change authority lightweight for standard changes (pre-approved), elevated for high risk.

## 7. Transition Path

Waterfall → Agile: start with Kanban visualization, add CI, then increments, then retros. Agile → DevOps: shared on-call, deployment automation, SLOs, postmortems. Measure DORA before and after; do not mandate targets.

## 8. Sources

- [The DevOps Handbook resources](https://itrevolution.com/product/the-devops-handbook-second-edition/)
- [Kanban Guide](https://kanbanguides.org/english-scrum-guide/)
- [CMMI Institute](https://cmmiinstitute.com/cmmi)
- [AXELOS ITIL 4](https://www.axelos.com/certifications/itil-service-management)
