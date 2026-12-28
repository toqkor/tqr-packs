---
type: Standard
title: "Enterprise Governance, VSM S1-S5 & EU AI Act Compliance"
description: "4-Role tqr-enterprise approval chain, Beer VSM S1-S5 subsidiarity, 5-Layer Proposal Rationale L1-L5, and EU AI Act Art. 12/14/15 provenance."
tags: [tqr, decision_making, enterprise, vsm, eu_ai_act, governance, adr]
status: stable
generated: { by: "agent:domain-architect", at: "2026-12-11T12:15:00Z" }
verified:
  - { by: "agent:domain-architect", at: "2026-12-11T12:15:00Z" }
stale_after: "2027-06-11"
ccm_layer: standard
tqr_version: "2026.12.11"
---

# Enterprise Governance & EU AI Act

## 1. 4-Role `tqr-enterprise` Approval Chain (`TWO_WAY_DOOR`)
Per [`rules/enterprise-swarm-approval.md`](../../../../rules/enterprise-swarm-approval.md):
- **Senior Manager:** `corp-ceo-chief-of-staff` / `corp-coo-operations` (strategic & risk alignment)
- **Tech Lead:** `corp-vp-engineering` / `corp-staff-principal-ic` (architecture & feasibility)
- **Product Owner:** `corp-cpo-product` (user value & unit economics)
- **Project Manager:** `corp-director-pmo` (scope, timeline & dependencies)
- **QA Veto (`READ_ONLY`):** `corp-vp-qa-reliability` (independent verification gate)
- **`ONE_WAY_DOOR` Escalation:** Any irreversible legal, capital, security, or production-data commitment MUST pause in `WAITING_HUMAN` with a completed Pre-Mortem.

## 2. Viable System Model (`VSM S1–S5`, Axiom `A14`)
- **S1 (Operations):** Local autonomous execution within approved guardrails.
- **S2 (Coordination):** Anti-oscillation, locking, Bernstein disjointness.
- **S3 / S3* (Control & Audit):** Resource allocation, `tqr-decide` telemetry, sporadic deep audits.
- **S4 (Intelligence):** Horizon scanning, `research/`, scenario simulation.
- **S5 (Policy / Identity):** Constitutional Axioms `A01–A15` and Founder `ONE_WAY_DOOR` veto.

## 3. 5-Layer Proposal Rationale (`L1–L5`)
Every formal decision ADR MUST document:
1. **L1 Problem & Causal Diagnosis:** Root cause (`do(X)`), affected metrics, non-negotiable constraints.
2. **L2 Options & Invention Bypass:** $\ge 3$ distinct alternatives + ideation_core Diamond bypass if trade-off exists.
3. **L3 Quantitative Crucible:** BWM weights, TOPSIS/VIKOR scores, Conformal/CVaR/Kelly tail-risk metrics.
4. **L4 Dialectical Stress-Test:** Tribunal objections, fallacy audit, Pre-Mortem failure modes.
5. **L5 Execution, Kill-Criteria & Provenance:** Owner, rollback plan (`TWO_WAY_DOOR`), trigger metrics, EU AI Act trail.

## 4. EU AI Act Provenance (Art. 12, 14, 15)
- **Art. 12 (Record-Keeping):** Immutable JSONL/YAML decision logs with timestamps, inputs, model versions, and scores.
- **Art. 14 (Human Oversight):** Explicit `door_type`, `human_approver`, and `WAITING_HUMAN` stop-points.
- **Art. 15 (Accuracy, Robustness & Cybersecurity):** Conformal bounds, sensitivity perturbation, and `decision_gate_hook.py` fail-open linting.
