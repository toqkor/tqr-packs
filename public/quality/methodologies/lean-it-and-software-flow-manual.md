---
type: Reference
title: "Lean IT and Software Flow Manual"
description: "Poppendieck 7 principles & 22 tools, Reinertsen queueing/batch-size/CD3/WSJF math, LITA 5-dimension ITSM operating model, Kersten Flow Framework, SDLC/CI-CD VSM with %C&A and RTY, digital Jidoka/Andon/SMED."
tags: [quality, lean-it, software-flow, reinertsen, poppendieck, lita, kersten, cicd, vsm]
status: stable
generated: { by: "agent:tqr", at: "2026-12-14T09:20:00Z" }
verified: []
stale_after: "2027-06-14"
---

# Lean IT and Software Flow Manual

## 1. Poppendieck: 7 Principles & 22 Thinking Tools

| Principle | Core Thinking Tools |
| :--- | :--- |
| **1. Eliminate Waste** | Seeing waste (7 software wastes), Value Stream Mapping |
| **2. Amplify Learning** | Feedback loops, Iterations, Synchronization, **Set-Based Development** |
| **3. Decide as Late as Possible** | Options thinking, **Last Responsible Moment (LRM)**, Making decisions |
| **4. Deliver as Fast as Possible** | Pull systems, **Queueing theory**, Cost of Delay |
| **5. Empower the Team** | Self-determination, Motivation, Leadership, Expertise |
| **6. Build Integrity In** | Perceived integrity, Conceptual integrity, Refactoring, Testing |
| **7. Optimize the Whole** | Measurements (avoid sub-optimization), Contracts (shared risk) |

## 2. Reinertsen: Product Development Flow & Queueing Math

- **Kingman's VUT Equation (Queue Time):**
  $$W_q \approx \left(\frac{\rho}{1 - \rho}\right) \cdot \left(\frac{c_a^2 + c_s^2}{2}\right) \cdot t_s$$
  where $\rho$ = utilization, $c_a, c_s$ = coefficients of variation of arrivals and service times, $t_s$ = mean service time.
  - **Operational Rule:** Above $\rho = 80\text{--}85\%$, $\frac{\rho}{1-\rho}$ explodes ($\rho=0.80 \Rightarrow 4\times$; $\rho=0.95 \Rightarrow 19\times$). Never run knowledge-work teams at $100\%$ utilization.
- **Economic Batch Size (U-Curve):** Total Cost $= \text{Transaction Cost}(B) + \text{Holding Cost}(B)$. Reducing transaction cost (automated CI/CD, IaC) shifts the U-curve minimum left to tiny batches (trunk-based development, small PRs).
- **Cost of Delay (CoD) & Prioritization:**
  - **CD3 (Cost of Delay Divided by Duration):** $\text{CD3} = \frac{\text{CoD (\$/week)}}{\text{Duration (weeks)}}$. Maximizes economic value delivered per unit of bottleneck time.
  - **WSJF (Weighted Shortest Job First):** $\text{WSJF} = \frac{\text{User/enterprise Value} + \text{Time Criticality} + \text{Risk Reduction/Opportunity Enablement}}{\text{Job Size}}$.

## 3. Lean IT Association (LITA) — 5 Dimensions

1. **Customer:** Define value from user/enterprise perspective; Voice of the Customer (VoC) and Critical to Quality (CTQ) trees.
2. **Process:** End-to-end ITSM/SDLC Value Stream Mapping; eliminate handoffs, approval queues, and ticket ping-pong.
3. **Performance:** Operationalize KPIs (MTTR, Lead Time, %C&A, First Contact Resolution) tied to customer outcomes.
4. **Organization:** Visual management (Kanban/Obeya boards), daily stand-ups, skills matrices, cross-functional squads.
5. **Behavior & Attitude:** Servant leadership, gemba walks (go see actual incidents/code), blameless Kaizen mindset.

## 4. Mik Kersten Flow Framework

- **4 Flow Items (Mutually Exclusive, Collectively Exhaustive):**
  1. **Features** (new enterprise value)
  2. **Defects** (quality/bug fixes)
  3. **Risks** (security, compliance, governance)
  4. **Debt** (technical/architectural debt)
- **5 Flow Metrics:**
  - **Flow Velocity:** Completed flow items per period.
  - **Flow Time:** Elapsed time from work-start to release (includes wait + active time).
  - **Flow Efficiency:** $\frac{\text{Active Time}}{\text{Flow Time}} \times 100\%$ (software typically $5\text{--}15\%$; target $> 25\%$).
  - **Flow Load:** Active WIP count (must be capped via WIP limits).
  - **Flow Distribution:** Ratio of Features / Defects / Risks / Debt (prevents feature-factory debt collapse).

## 5. SDLC & CI/CD Value Stream Mapping

Map every stage from *Idea/Ticket* $\to$ *Design* $\to$ *Code* $\to$ *PR Review* $\to$ *CI Build* $\to$ *QA/Staging* $\to$ *Prod Deploy*:
- Measure **Process Time (PT)**, **Lead Time (LT)**, **%C&A** (e.g., % of PRs passing CI/review on first submission without rework), and **RTY** ($\prod \text{\%C\&A}_i$).
- **Digital Poka-Yoke:** Pre-commit hooks, strict type-checking, linters, schema validators, SAST/DAST gates that make invalid states unmergeable.
- **Digital Jidoka & Andon:** Automated CI/CD pipeline halt on test/canary failure; immediate Slack/PagerDuty Andon alert; swarm to fix before merging new work.
- **Digital SMED:** Containerization, Infrastructure as Code (IaC), ephemeral preview environments, feature flags (decouple deploy from release).
