---
type: Standard
title: "Cost of Quality (PAF/COPQ), ISO 10014:2021 & enterprise Excellence Models"
description: "L3 standard covering Feigenbaum/Campanella PAF Cost of Quality, COPQ iceberg, ISO 10014:2021 economic benefits, EFQM 2020/2025 + RADAR, Malcolm Baldrige 1000-pt rubric, and Hoshin Kanri X-Matrix."
tags: [tqr, quality, standard, coq, copq, paf, efqm, baldrige, hoshin-kanri, iso-10014]
status: stable
generated: { by: "agent:qm-standards-gaps", at: "2026-12-15T08:15:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: standards
tqr_version: "2027.01.03"
---

# Cost of Quality (PAF/COPQ) & Organizational Excellence Models

**Spine:** Translate quality from technical defect counts into executive financial language (PAF/COPQ, ISO 10014:2021) and align enterprise improvement via EFQM RADAR, Baldrige, and Hoshin Kanri.

## 1. Feigenbaum / Campanella PAF Cost of Quality Model

$$\text{Total CoQ} = \underbrace{P + A}_{\text{Cost of Conformance (CoC)}} + \underbrace{IF + EF}_{\text{Cost of Poor Quality (COPQ)}}$$

| Category | Definition | Typical Line Items (Industrial & IT) |
| :--- | :--- | :--- |
| **Prevention ($P$)** | Investment to stop defects before occurrence | Quality planning, QFD/DFMEA, training, poka-yoke, TDD/CI design, threat modeling, supplier qualification |
| **Appraisal ($A$)** | Verification & inspection to detect defects | Audits, incoming/in-process testing, calibration/MSA, QA regression, code review, security scanning |
| **Internal Failure ($IF$)** | Defects caught *before* customer delivery | Scrap, rework, re-inspection, MRB/downtime, failed CI builds, pre-release bug fixes, rollbacks in staging |
| **External Failure ($EF$)** | Defects escaping *to* customer / field | Warranty, recalls, returns, SLA penalties, incident war rooms, support surge, churn, legal liability |

- **1-10-100 Rule of Leverage:** $1 spent on Prevention saves ~$10 in Appraisal/Internal Failure and ~$100 in External Failure.
- **COPQ Iceberg:** Visible accounting items (scrap, warranty, rework) represent only **4–5% of revenue**; hidden COPQ (lost sales, brand erosion, engineering firefighting, expedited shipping, excess safety stock, customer churn) typically reaches **15–25%+ of revenue** in unoptimized organizations.
- **Modern Zero-Defect Economics:** Unlike Juran's static 1951 curve (finite optimum below 100% conformance), automated poka-yoke, CI gates, and Taguchi robust design flatten prevention costs so total CoQ minimizes near zero defects.
- **Benchmark Gates:** Healthy mature operations target Total CoQ $\le 5\text{–}8\%$ of revenue with $P / \text{CoQ} \ge 25\%$ and $EF / \text{CoQ} \le 10\%$; flag COPQ $> 15\%$ of revenue as `CRITICAL`.

## 2. ISO 10014:2021 — Realizing Financial & Economic Benefits

**ISO 10014:2021** (superseding ISO 10014:2006) guides top management to convert the 7 ISO 9000:2015 Quality Management Principles into measurable financial ROI (EBITDA, margin, cash conversion, working-capital reduction):
1. Map each QMP to executive KPIs (e.g., *Process Approach* → cycle-time/inventory reduction; *Evidence-Based Decision Making* → lower warranty/rework variance; *Relationship Management* → supplier PPM & total landed cost).
2. Structure improvement enterprise cases with baseline COPQ, prevention CAPEX/OPEX, payback period, and verified post-implementation P&L capture (signed by Finance, not QA alone).

## 3. EFQM Model (2020 / 2025) & RADAR Scoring Logic

The **EFQM Model** evaluates organizational excellence across **3 Pillars / 7 Criteria** (1,000 points total):
- **Direction (200 pts):** (1) Purpose, Vision & Strategy; (2) Organizational Culture & Leadership.
- **Execution (400 pts):** (3) Engaging Stakeholders; (4) Creating Sustainable Value; (5) Driving Performance & Transformation.
- **Results (400 pts):** (6) Stakeholder Perceptions (200 pts); (7) Strategic & Operational Performance (200 pts).

**RADAR Diagnostic Logic (0–100% per criterion attribute):**
- **R — Results:** Scope/relevance, integrity, segmentation, trends (3+ yrs), targets, external comparisons, causal confidence.
- **A — Approach:** Sound rationale, stakeholder-aligned, integrated with strategy.
- **D — Deploy:** Implemented systematically across relevant areas with agility.
- **A&R — Assess & Refine:** Measured, benchmarked, learned from, and improved cyclically.

## 4. Malcolm Baldrige Performance Excellence Framework (1,000-Pt Rubric)

| Cat. | Baldrige Category | Points | Evaluation Dimensions |
| :---: | :--- | :---: | :--- |
| **1** | Leadership | 120 | **Process Items (Cat. 1–6 — ADLI):** Approach, Deployment, Learning, Integration |
| **2** | Strategy | 85 | Strategic development & implementation |
| **3** | Customers | 85 | Voice of customer, engagement |
| **4** | Measurement, Analysis & Knowledge Management | 90 | Performance telemetry, data integrity, KM |
| **5** | Workforce | 85 | Environment, capability, engagement |
| **6** | Operations | 85 | Work processes, operational effectiveness |
| **7** | **Results** | **450** | **Results Items (LeTCI):** Levels, Trends, Comparisons, Integration |

## 5. Hoshin Kanri (Policy Deployment) & X-Matrix

- **X-Matrix Alignment:** Single-page north-south-east-west linkage connecting **(S)** 3–5 yr Breakthrough Objectives → **(W)** Annual Objectives → **(N)** Top Improvement Priorities (Kaizen/Six Sigma/CoQ projects) → **(E)** Quantified Metrics/Targets + **Named Owners**.
- **Catchball:** Bidirectional negotiation between executives and process owners to validate feasibility before committing targets (eliminates top-down mandate theater).
- **Bowling Chart:** Monthly red/green tracking of actual vs target KPIs; any red cell triggers an A3 countermeasure, never blame (Deming 94/6 + 4 Funnel Rules anti-tampering).

## 6. Tooling & Cross-Domain Tunnels

- Quantify PAF/COPQ ratios & prevention leverage via `qualitas coq` / `tqr quality coq`.
- Runbook & Playbook: [`../../runbooks/cost-of-quality-paf-and-copq-audit.md`](../../runbooks/cost-of-quality-paf-and-copq-audit.md) · [`../../playbooks/excellence-models-efqm-baldrige-tqm-playbook.md`](../../playbooks/excellence-models-efqm-baldrige-tqm-playbook.md) · Skill: [`../../skills/quality-economics-and-excellence/SKILL.md`](../../skills/quality-economics-and-excellence/SKILL.md).
- enterprise P&L & Strategy bridge: [`../../../enterprise/ccm/README.md`](../../../enterprise/ccm/README.md).
