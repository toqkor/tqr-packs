---
type: Standard
title: IT Delivery Frameworks - Phoenix Project, DevOps, SRE, Agile, Kanban, CMMI, ITIL
description: Three Ways, Four Types of Work, TOC, DORA, SPACE, SRE, Waterfall/V-Model, Scrum, Kanban, Scrumban, XP, BDD, test strategy, ISTQB, CMMI, ITIL 4, SAFe/LeSS.
tags: [quality, devops, agile, kanban, sre, cmmi, itil, phoenix-project]
status: stable
generated: { by: "agent:tqr", at: "2026-12-14T08:00:00Z" }
verified: []
stale_after: "2027-06-14"
---

# IT Delivery and Software Quality Frameworks

## 1. The Phoenix Project and Theory of Constraints

**Three Ways:** (1) **Flow** left to right: small batches, limit WIP, make work visible, reduce handoffs; (2) **Feedback** right to left: fast, amplified telemetry, swarm problems, build quality at source; (3) **Continual learning and experimentation**: culture of risk-taking, practice, improvement of daily work.

**Four Types of Work:** enterprise projects, internal IT projects, changes, unplanned work (recovery work). Unplanned work is the enemy of planned work.

**Goldratt TOC (Five Focusing Steps):** identify the constraint, exploit it, subordinate everything else, elevate it, repeat (beware inertia). Drum-Buffer-Rope.

## 2. DevOps, DORA, SPACE, SRE

| Four Key Metrics (DORA) | Measures |
| :--- | :--- |
| Deployment frequency | Throughput |
| Lead time for changes | Throughput |
| Change failure rate | Stability |
| Time to restore service (failed deployment recovery time) | Stability |

Thresholds in [`quality-metrics-and-gates.md`](quality-metrics-and-gates.md). Reliability is a fifth DORA dimension in recent reports.

- **SPACE (Forsgren et al.):** Satisfaction, Performance, Activity, Communication/collaboration, Efficiency/flow. Use several dimensions; never a single productivity number.
- **SRE (Google):** **SLI** (measured), **SLO** (target), **SLA** (contract); **error budget** = 1 - SLO; if budget exhausted, freeze features and fund reliability. Toil under 50%. **Blameless postmortems:** timeline, impact, contributing factors, what went well, action items with owners.

## 3. Plan-Driven Models

- **Waterfall (Royce 1970):** requirements, design, implementation, verification, maintenance. Fit: stable, regulated, fixed-scope. Risk: late integration and feedback.
- **V-Model:** each left-side phase pairs with a right-side test level: requirements to acceptance, architecture to system, design to integration, code to unit. Fit: safety-critical, traceability-heavy (DO-178C, ISO 26262, IEC 62304).

## 4. Agile Family

- **Agile Manifesto (2001):** 4 values, 12 principles.
- **Scrum:** roles (Product Owner, Scrum Master, Developers); events (Sprint, Planning, Daily, Review, Retrospective); artifacts with commitments (Product Backlog/Product Goal, Sprint Backlog/Sprint Goal, Increment/Definition of Done).
- **Kanban (Anderson):** visualize, limit **WIP**, manage flow, explicit policies, feedback loops, improve collaboratively. **Little's Law:** L = lambda x W (avg WIP = throughput x avg cycle time). **CFD** (cumulative flow diagram) shows bottlenecks (widening bands). **STATIK:** Systems Thinking Approach to Introducing Kanban. Classes of service: expedite, fixed date, standard, intangible.
- **Scrumban:** Scrum cadence + Kanban WIP limits and pull; used for maintenance/support or transition.
- **XP (Beck):** TDD, pair programming, continuous integration, refactoring, small releases, collective ownership, simple design, sustainable pace.
- **BDD/ATDD:** Given/When/Then examples as executable specification (Gherkin, three amigos).
- **Scale:** **SAFe** (ARTs, PI planning, Lean Portfolio), **LeSS** (one backlog, few teams, minimal roles).

## 5. Testing Strategy and Certification

- **Testing Pyramid (Cohn):** many unit, fewer service/integration, few UI/E2E. **Testing Trophy (Dodds):** static analysis base, integration most valuable, few E2E.
- **ISTQB:** seven principles (testing shows presence of defects, exhaustive testing impossible, early testing, defect clustering, pesticide paradox, context dependence, absence-of-errors fallacy); levels unit/integration/system/acceptance; techniques black-box, white-box, experience-based.
- Shift-left, test in production (feature flags, canary), mutation testing for test quality.

## 6. Maturity and Service Management

- **CMMI v2 maturity levels:** 1 Initial, 2 Managed, 3 Defined, 4 Quantitatively Managed, 5 Optimizing. Appraised via SCAMPI.
- **ITIL 4:** Service Value System, Service Value Chain (plan, improve, engage, design and transition, obtain/build, deliver and support); 4 dimensions; guiding principles; practices incl. change enablement, incident, problem management.
- ISO/IEC 20000 certifies service management.

## 7. Selection Heuristics

| Context | Prefer |
| :--- | :--- |
| Unknown, fast-changing requirements | Scrum/XP + DevOps |
| Interrupt-driven operations | Kanban/Scrumban |
| Safety/regulatory proof | V-Model + Agile inside increments |
| Many teams, one product | SAFe or LeSS |
| Maturity audit demanded | CMMI/ITIL mapped to existing practice |

Full matrix: [`../playbooks/framework-decision-matrix.md`](../playbooks/framework-decision-matrix.md). Manual: [`../methodologies/phoenix-devops-agile-delivery.md`](../methodologies/phoenix-devops-agile-delivery.md).

## 8. Sources

- [DORA](https://dora.dev/guides/dora-metrics-four-keys/)
- [Google SRE Book](https://sre.google/sre-book/table-of-contents/)
- [Scrum Guide 2020](https://scrumguides.org/scrum-guide.html)
- [Agile Manifesto](https://agilemanifesto.org/principles.html)
- [ISTQB Foundation](https://www.istqb.org/certifications/certified-tester-foundation-level)
