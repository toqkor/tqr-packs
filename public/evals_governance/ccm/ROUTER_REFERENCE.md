---
type: Reference
title: "CCM — Evals & Governance Domain Router"
description: "L1 Cascade Context Mapping router for the evals_governance domain: sealed evaluation harnesses, Agent Canary OS-isolation, and EU AI Act (Dec 2027) compliance."
tags: [tqr, ccm, domain, evals_governance, evaluation, governance, compliance]
status: stable
generated: { by: "tqr:domain-scaffolder", at: "2026-12-07T06:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-12-07T06:20:00Z" }
stale_after: "2027-06-07"
ccm_layer: domain
tqr_version: "2027.01.07"
---

# Evals & Governance Domain Router (`domain:evals_governance`)

**Spine:** Sealed Harness + Statistical Rigor (`pass@k` / `pass^k`, `n>=5`, Cohen `kappa`) + OS-Isolated Canaries + EU AI Act Provenance.

## 🧭 L1 Routing Table

| Intent / Task | Target Standard or Playbook | Layer | Focus |
| :--- | :--- | :---: | :--- |
| **Agent Instructions & Methodology** | [`../methodologies/agent_instructions_evals_governance.md`](../methodologies/agent_instructions_evals_governance.md) | L2/L3 | Canonical methodology: EDD, 3-layer graders, `pass@k`/`pass^k`, NIST AI RMF, EU AI Act. |
| **Methodology Skill** | [`../skills/evals-governance-methodology/SKILL.md`](../skills/evals-governance-methodology/SKILL.md) | L2 | Compact JIT skill for sealed evals, judge calibration, and compliance trails. |
| **Core Overview & Architecture** | [`standards/overview.md`](standards/overview.md) | L3 | Sealed harness invariants, `pass@k` vs `pass^k`, CI bands, `kappa`, Canary OS-isolation, EU AI Act (Dec 2027). |
| **Operational Workflows** | [`workflows/README.md`](workflows/README.md) | L3 | Harness sealing, multi-trial CI grading, Canary containment drills, Dec 2027 audit-trail export. |

## 🔗 Cross-Domain Routing

| Linked Domain | Target Router | Integration Boundary |
| :--- | :--- | :--- |
| **`coding`** | [`../../coding/ccm/README.md`](../../coding/ccm/README.md) | Classic TDD gates, single-commit git squash verification, offline container builds, deterministic CI. |
| **`okf`** | [`../../../okf/index.md`](../../../okf/index.md) | OKF v0.3 provenance, `verified` attestation chains, and `okf_ccm_lint.py` compliance. |
| **`automation_line`** | [`../../automation_line/ccm/README.md`](../../automation_line/ccm/README.md) | High-volume generation audits, model-judge calibration, and automated quality gates. |
| **`enterprise`** | [`../../enterprise/ccm/README.md`](../../enterprise/ccm/README.md) | Regulatory risk exposure, EU AI Act (Dec 2027) market-readiness, and SLA governance. |
| **`commands`** | [`../../commands/ccm/README.md`](../../commands/ccm/README.md) | Quarantined CLI execution, allowlisted container runners, and audit-logged tool invocation. |

## 🛡️ Domain Invariants (Summary)

1. **Sealed Grading Boundary:** Evaluation inputs, test suites, and reference solutions remain strictly inaccessible inside the agent's offline container; grading executes post-run on a single-commit git squash.
2. **Statistical Reporting Floor:** Report both `pass@k` (capability) and `pass^k` (consistency) with `n>=5` trial confidence intervals and judge inter-rater reliability (`kappa >= 0.80`).
3. **Canary Isolation & EU AI Act Readiness:** Untrusted tool/agent trajectories run under Agent Canary OS-isolation with immutable telemetry retained for EU AI Act (Dec 2027) conformity checks.
