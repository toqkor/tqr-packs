---
type: Reference
title: "SOP: End-to-End Decision Crucible"
description: "6-stage operational SOP from decision_spec.yaml intake through MCDA, tail-risk, tribunal, and 5-Layer ADR sign-off."
tags: [tqr, decision_making, sop, crucible, mcda]
status: stable
generated: { by: "agent:domain-architect", at: "2026-12-11T12:18:00Z" }
verified:
  - { by: "agent:domain-architect", at: "2026-12-11T12:18:00Z" }
stale_after: "2027-06-11"
ccm_layer: workflow
tqr_version: "2026.12.11"
---

# End-to-End Decision Crucible SOP

1. **Stage 0 — Intake & Classification:** Populate [`decision_spec.yaml`](../../materials/templates/decision_spec.yaml) with Cynefin domain, Uncertainty Level (`L1–L4`), `door_type` (`TWO_WAY_DOOR` | `ONE_WAY_DOOR`), causal hypothesis (`do(X)`), and BATNA.
2. **Stage 1 — Non-Compensatory Hard Gates:** Run `A01` Zero-Ruin check, ideation_core 11 Fire Filters, and enterprise Unit-Economics floor. Veto any failing option immediately.
3. **Stage 2 — BWM + Triangulated MCDA:** Elicit Rezaei BWM weights ($\text{CR} \le 0.10$), score via TOPSIS + VIKOR (+ Choquet if criteria interact), and run $\pm 15\%$ weight sensitivity. If trade-off persists, trigger `A03` Invention Bypass.
4. **Stage 3 — Tail-Risk & Conformal Check:** Compute Conformal coverage, Fractional Kelly sizing, and $\text{CVaR}_\alpha$. If $|C_\alpha(x)| > 1$, trigger `A05` Conformal Abstention and gather data.
5. **Stage 4 — Tribunal & Pre-Mortem:** Run [`multi_agent_tribunal_sop.md`](multi_agent_tribunal_sop.md) (`B2/B3`) and [`premortem_and_kill_criteria_sop.md`](premortem_and_kill_criteria_sop.md).
6. **Stage 5 — Governance Sign-Off & Audit Trail:** Emit 5-Layer ADR ([`decision_adr_5layer_template.md`](../../materials/templates/decision_adr_5layer_template.md)). Route `TWO_WAY_DOOR` through 4-role `tqr-enterprise` chain; pause `ONE_WAY_DOOR` in `WAITING_HUMAN`.
