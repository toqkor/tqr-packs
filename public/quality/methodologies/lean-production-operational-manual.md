---
type: Reference
title: "Lean Production Operational Manual"
description: "Engineering formulas, VSM symbols & math, Yamazumi line balancing, Kanban card sizing, SMED 4 stages, OEE & Six Big Losses, Poka-Yoke taxonomy, TPM 8 pillars, Hoshin Kanri, Toyota Kata, ISO 18404."
tags: [quality, lean, production, vsm, smed, oee, kanban, tpm, kata, iso-18404]
status: stable
generated: { by: "agent:tqr", at: "2026-12-14T09:20:00Z" }
verified: []
stale_after: "2027-06-14"
---

# Lean Production Operational Manual

## 1. Takt Time, Cycle Time, and Yamazumi Line Balancing

- **Takt Time:** $\text{Takt} = \frac{\text{Net Available Operating Time per Shift}}{\text{Customer Demand per Shift}}$.
- **Planned Cycle Time ($C_p$):** Set slightly below Takt (typically $0.85\text{--}0.95 \times \text{Takt}$) to absorb minor variation.
- **Yamazumi Chart:** Stacked bar chart of operator cycle time broken into **VA** (Value-Added), **NVA-R** (Necessary Non-Value-Added), and **Waste** against the Takt line.
  - **Line Balancing Efficiency:** $\text{LBE} = \frac{\sum C_i}{n \cdot C_{\max}} \times 100\%$, where $n$ is workstation count and $C_{\max}$ is bottleneck cycle time.
  - **Theoretical Minimum Stations:** $n_{\min} = \lceil \frac{\sum C_i}{\text{Takt}} \rceil$.
  - **Rebalancing:** Eliminate waste first, then redistribute elemental work across stations so every station $\le \text{Takt}$, or flex-staff U-shaped cells.

## 2. Value Stream Mapping (VSM) & Flow Math

- **Standard VSM Data Box:** Cycle Time ($C/T$), Changeover Time ($C/O$), Uptime ($\%$), Operators ($OP$), Shifts, Batch Size, Scrap/Yield ($\%$), **%C&A** (Percent Complete & Accurate).
- **Process Cycle Efficiency (PCE):** $\text{PCE} = \frac{\sum \text{VAT}}{\text{Total Lead Time}} \times 100\%$. Typical un-lean batch manufacturing: $1\text{--}5\%$; world-class Lean: $> 25\%$.
- **Rolled Throughput Yield (RTY):** $\text{RTY} = \prod_{i=1}^{k} Y_i$, where $Y_i$ is First Pass Yield (FPY) at step $i$. Exposes hidden rework loops masked by Final Yield.
- **Little's Law in VSM:** $\text{LT} = \frac{\text{WIP}}{\text{Throughput}}$.

## 3. Kanban Pull & Supermarket Sizing

- **Two-Card System:** Withdrawal (Move) Kanban authorizes transport from supermarket; Production Kanban authorizes replenishment.
- **Kanban Card Formula:**
  $$N = \left\lceil \frac{D \cdot LT \cdot (1 + SS)}{C} \right\rceil$$
  where $D$ = average daily demand, $LT$ = replenishment lead time (days), $SS$ = safety stock factor (e.g., $0.10\text{--}0.20$), $C$ = container quantity.
- **Heijunka & EPEI:** Level mix and volume in a Heijunka box. $\text{EPEI} = \frac{\text{Total Changeover Time Available}}{\text{Sum of Changeovers per Cycle}}$; drives batch-size reduction via SMED.

## 4. SMED (Single-Minute Exchange of Die) — 4 Stages

1. **Stage 0 — Observe & Measure:** Video-record current changeover from last good part of batch $A$ to first good part of batch $B$.
2. **Stage 1 — Separate Internal vs. External:** Internal = machine must be stopped; External = can be done while machine runs (fetching tools, pre-heating).
3. **Stage 2 — Convert Internal to External:** Pre-staging dies, quick-release clamps, standardized die heights, parallel operations.
4. **Stage 3 — Streamline All Elements:** Eliminate adjustments (use fixed stops/pins), standardize fasteners, one-turn locks.

## 5. TPM, OEE, and the Six Big Losses

$$\text{OEE} = \text{Availability} \times \text{Performance} \times \text{Quality}$$

- $\text{Availability} = \frac{\text{Run Time}}{\text{Planned Production Time}}$ (Losses: **1. Breakdowns**, **2. Setup/Adjustments**).
- $\text{Performance} = \frac{\text{Ideal Cycle Time} \times \text{Total Count}}{\text{Run Time}}$ (Losses: **3. Small Stops/Idling**, **4. Reduced Speed**).
- $\text{Quality} = \frac{\text{Good Count}}{\text{Total Count}}$ (Losses: **5. Startup Rejects**, **6. Production Rejects**).
- **World-Class OEE:** $\ge 85\%$ ($A \ge 90\%, P \ge 95\%, Q \ge 99\%$).
- **TPM 8 Pillars:** Autonomous Maintenance (Jishu Hozen), Focused Improvement (Kobetsu Kaizen), Planned Maintenance, Quality Maintenance, Early Equipment Management, Training & Education, Safety/Health/Environment, TPM in Administration.

## 6. Poka-Yoke Taxonomy & Jidoka

- **Poka-Yoke Levels:**
  - *Level 1 (Prevention/Control):* Physically impossible to make the error (asymmetric connectors, interlocks).
  - *Level 2 (Detection/Shutdown):* Error detected immediately and machine stops (optical sensors, torque-angle shutoff).
  - *Level 3 (Warning/Alarm):* Visual/audible alert (andon light, buzzer); weakest because human can ignore.
- **Jidoka:** Autonomation — machine detects abnormality, stops automatically, and signals via **Andon**; separates human from machine watching.

## 7. Hoshin Kanri, Toyota Kata, and ISO 18404

- **Hoshin Kanri X-Matrix:** Aligns 3–5 year Breakthrough Objectives $\leftrightarrow$ Annual Objectives $\leftrightarrow$ Top-Level Priorities/Projects $\leftrightarrow$ Metrics/Targets $\leftrightarrow$ Owners via **Catchball** (bidirectional negotiation).
- **Toyota Kata:**
  - *Improvement Kata:* (1) Understand direction/challenge, (2) Grasp current condition, (3) Establish next target condition, (4) Iterate toward target condition via rapid PDCA experiments.
  - *Coaching Kata:* 5-question routine asked by coach to build scientific thinking.
- **ISO 18404:2015:** Defines Lean competency tiers (**Lean Practitioner**, **Lean Leader**, **Lean Expert**) requiring verified workplace application of VSM, 5S, SMED, Poka-Yoke, and Kaizen.
