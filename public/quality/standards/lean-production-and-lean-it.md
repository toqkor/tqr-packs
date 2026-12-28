---
type: Standard
title: Lean Production and Lean IT - Principles, 3M Waste, Flow, Pull, and Digital Delivery
description: Womack & Jones 5 principles, TPS pillars, ISO 18404, DOWNTIME vs Poppendieck 7 wastes, Mura/Muri/Kingman, VSM/OEE/SMED/Kanban/Kata, Reinertsen, LITA, Kersten Flow Framework.
tags: [quality, lean, tps, lean-it, vsm, oee, kanban, reinertsen, lita, flow]
status: stable
generated: { by: "agent:tqr", at: "2026-12-14T09:20:00Z" }
verified: []
stale_after: "2027-06-14"
---

# Lean Production and Lean IT Canon

## 1. Foundations, TPS Pillars, and ISO 18404

- **Womack & Jones 5 Lean Principles:** (1) **Value** (defined by customer), (2) **Value Stream** (end-to-end steps from concept to cash), (3) **Flow** (continuous movement without queues/batches), (4) **Pull** (produce only on downstream demand), (5) **Perfection** (relentless elimination of waste).
- **Two TPS Pillars & Respect for People:** **Just-in-Time (JIT)** (right item, right time, right quantity) and **Jidoka** (automation with a human touch; stop on abnormality), resting on **Respect for People** (safety, capability building, kaizen).
- **ISO 18404:2015** defines competency tiers for **Lean** (Lean Practitioner, Lean Leader, Lean Expert) alongside Six Sigma Belts, requiring demonstrated application rather than exam-only certification.

## 2. 3M Waste Taxonomy: Muda, Mura, Muri

- **Muda (Waste):** Non-value-added activity. Type 1 Muda (necessary non-value-added, e.g., regulatory checks) vs. Type 2 Muda (pure waste, eliminate immediately).
- **Mura (Unevenness):** Fluctuation in volume/mix causing alternating starvation and overload; countered by **Heijunka** (leveling) and **EPEI** (Every Part Every Interval).
- **Muri (Overburden):** Pushing people or machines beyond sustainable capacity. By **Kingman's VUT equation**, queue time explodes nonlinearly as utilization $\rho \to 1$ (danger zone $\rho > 80\text{--}85\%$).

| DOWNTIME (8 Production Wastes) | Poppendieck (7 Software Wastes) |
| :--- | :--- |
| **D**efects (scrap, rework) | **Defects** (bugs, escaped regressions) |
| **O**verproduction (making ahead of demand) | **Extra Features** (unused gold-plating) |
| **W**aiting (idle operators/WIP) | **Waiting / Delays** (approvals, CI, reviews) |
| **N**on-utilized talent (ignored ideas/skills) | *(Cross-cutting: lack of autonomy/respect)* |
| **T**ransport (moving materials) | **Handoffs** (ticket/team/knowledge transfer) |
| **I**nventory (excess raw/WIP/FG) | **Partially Done Work** (unmerged branches, untested code) |
| **M**otion (unnecessary operator movement) | **Task Switching** (context-switching across projects) |
| **E**xtra processing (over-specifying) | **Relearning / Extra Processes** (lost knowledge,ceremonies) |

## 3. Lean Production System

- **Takt Time:** $\text{Takt} = \text{Available Production Time} / \text{Customer Demand}$. Pace of demand; cycle time must stay $\le \text{Takt}$.
- **Value Stream Mapping (VSM):** Maps material and information flow. **PCE** (Process Cycle Efficiency) $= \text{VAT} / \text{LT}$ (Value-Added Time / Lead Time); **%C&A** (Percent Complete & Accurate); **RTY** (Rolled Throughput Yield $= \prod Y_i$).
- **Pull & Flow:** **Heijunka** + **EPEI**; **Kanban** supermarket sizing $N = \frac{D \cdot LT \cdot (1 + SS)}{C}$; **One-Piece / Cellular Flow** (U-shaped cells, Yamazumi line balancing).
- **Changeover & Workplace:** **SMED** (Single-Minute Exchange of Die: separate internal/external setup, convert internal to external, streamline); **5S/6S** (Sort, Set in order, Shine, Standardize, Sustain + Safety); **Poka-Yoke** (prevention/detection mistake-proofing).
- **Equipment & Visual Control:** **Jidoka / Andon**; **TPM & OEE** ($\text{OEE} = \text{Availability} \times \text{Performance} \times \text{Quality}$, world-class $\ge 85\%$); **Standard Work** (takt, sequence, standard WIP); **Gemba / Kamishibai / Obeya**; **A3**; **Hoshin Kanri X-Matrix**; **Toyota Kata** (Improvement Kata + Coaching Kata).

## 4. Lean IT & Software Flow

- **Poppendieck (7 Lean Software Principles):** Eliminate waste, amplify learning, decide as late as possible (**Set-Based Design / Last Responsible Moment**), deliver as fast as possible, empower the team, build integrity in, optimize the whole.
- **Reinertsen (Product Development Flow):** **Kingman's formula** ($W_q \propto \frac{\rho}{1-\rho}$); **Economic Batch Size** U-curve (transaction cost + holding cost); **Cost of Delay (CoD)**, **CD3** ($\text{CoD} / \text{Duration}$), **WSJF**.
- **Lean IT Association (LITA) 5 Dimensions:** Customer, Process, Performance, Organization, Behavior & Attitude.
- **Lean Startup / Lean UX:** Build-Measure-Learn, MVP, validated learning, hypothesis-driven UX.
- **Kersten Flow Framework:** 4 Flow Items (**Features, Defects, Risks, Debt**); 5 Flow Metrics (**Flow Velocity, Flow Time, Flow Efficiency, Flow Load, Flow Distribution**).
- **Digital Lean in CI/CD:** **Digital Poka-Yoke** (static analysis, type gates, pre-commit hooks), **Digital Jidoka/Andon** (automated pipeline halt + alert on red build/canary), **Digital SMED** (IaC, containers, ephemeral environments).

## 5. Deep-Dive Manuals & Execution

- Production engineering: [`../methodologies/lean-production-operational-manual.md`](../methodologies/lean-production-operational-manual.md)
- IT & software flow: [`../methodologies/lean-it-and-software-flow-manual.md`](../methodologies/lean-it-and-software-flow-manual.md)
- Pipeline & runbook: [`../workflows/lean-vsm-kaizen-pipeline.md`](../workflows/lean-vsm-kaizen-pipeline.md) · [`../runbooks/lean-vsm-oee-and-it-flow-runbook.md`](../runbooks/lean-vsm-oee-and-it-flow-runbook.md)
- Mapping & anti-patterns: [`../playbooks/lean-production-vs-lean-it-playbook.md`](../playbooks/lean-production-vs-lean-it-playbook.md)
