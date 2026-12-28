---
type: Reference
title: "Pipeline — IT Release Quality Gate"
description: "Commit-to-production pipeline with quality gates using DevOps, SRE and testing strategy."
tags: [quality, workflow, devops, release, sre, testing]
status: stable
generated: { by: "agent:domain-arch", at: "2026-12-14T08:00:00Z" }
verified: []
stale_after: "2027-06-14"
---

# IT Release Quality Gate Pipeline

Metrics: [`../standards/quality-metrics-and-gates.md`](../standards/quality-metrics-and-gates.md). Frameworks: [`../standards/it-phoenix-devops-agile-frameworks.md`](../standards/it-phoenix-devops-agile-frameworks.md).

| Gate | Check | Fail action |
| :--- | :--- | :--- |
| G1 Commit | Lint, type check, secret scan, unit tests (pyramid base) | Block merge (stop the line) |
| G2 Build | Reproducible build, SBOM, dependency vulnerability scan | Fix or waive with owner and date |
| G3 Integration | Contract and integration tests; BDD acceptance | Block promotion |
| G4 Staging | E2E smoke, performance vs. baseline, migration dry-run | Block; investigate |
| G5 Release readiness | Zero open Sev-1/2; risk review; rollback tested; runbook and on-call ready; SLO budget available | Hold release |
| G6 Canary | 1-5% traffic; SLI compare with baseline for set window | Auto rollback |
| G7 Post-release | SLO burn, change failure rate, DORA recorded | Postmortem if incident |

**Rules:**
- Release class: standard (pre-approved, automated) is `TWO_WAY_DOOR`; irreversible data migrations are `ONE_WAY_DOOR` → human approval.
- Red pipeline is fixed before any new work (Jidoka).
- Error budget exhausted → only reliability changes ship.
- Every Sev-1/2 gets a blameless postmortem with tracked actions.
- Gates are code-defined; manual overrides require recorded justification.
