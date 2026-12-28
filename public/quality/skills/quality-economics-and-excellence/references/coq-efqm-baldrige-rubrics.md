---
type: Reference
title: "PAF Cost of Quality, Deming Funnel Rules, EFQM RADAR & Baldrige Rubrics"
description: "Reference formulas and scoring matrices for Campanella PAF CoQ/COPQ, ISO 10014:2021 ROI, Deming's 4 Funnel Rules, EFQM 2020/2025 RADAR, and Malcolm Baldrige 1,000-point assessments."
tags: [tqr, quality, reference, coq, copq, efqm, baldrige, deming, rubrics]
status: stable
generated: { by: "agent:qm-skills-plugin", at: "2026-12-15T08:15:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain-reference
tqr_version: "2027.01.03"
---

# CoQ (PAF), Deming Funnel & Excellence Model Rubrics

## 1. Campanella PAF Cost of Quality (CoQ) Equations

$$\text{CoGQ} = P + A, \qquad \text{COPQ} = IF + EF, \qquad \text{Total CoQ} = P + A + IF + EF$$
$$\text{CoQ\%} = \frac{\text{Total CoQ}}{\text{Revenue}} \times 100\%, \qquad \text{COPQ Share} = \frac{IF + EF}{\text{Total CoQ}} \times 100\%, \qquad \text{Prevention Share} = \frac{P}{\text{Total CoQ}} \times 100\%$$

| Band | CoQ % of Revenue | COPQ Share of CoQ | Diagnostic Signal |
| :--- | :---: | :---: | :--- |
| **World-Class** | `< 5%` | `< 35%` | Prevention-dominant; Poka-Yoke & robust design embedded |
| **Mature** | `5% – 10%` | `35% – 55%` | Balanced appraisal & prevention; selective COPQ pockets |
| **Reactive** | `10% – 15%` | `55% – 70%` | Inspection-heavy; chronic rework and fire-fighting |
| **Critical** | `> 15%` | `> 70%` | Severe COPQ hemorrhage; executive intervention required |

- **1-10-100 Leverage Principle:** Defect prevented in design costs `1x`, caught in internal test/inspection costs `10x`, escaped to customer/production costs `100x+`.

## 2. Deming's 4 Funnel Rules (Tampering Variance Multiplier)

| Rule | Operator Action | Statistical Consequence | Management Analogue |
| :---: | :--- | :--- | :--- |
| **Rule 1** | Do not adjust for common-cause variation | Minimum variance $\sigma^2$ | Stable process managed via SPC + system redesign |
| **Rule 2** | Offset next aim by $-x_t$ from target | Variance doubles ($2\sigma^2$) | Reacting to every monthly KPI dip/spike |
| **Rule 3** | Aim opposite last drop from origin | Exploding oscillation | Over-correcting inventory / headcount swings |
| **Rule 4** | Aim directly at last drop | Unbounded random walk | Informal "watch-me" onboarding; copy-of-copy drift |

## 3. EFQM 2020/2025 Model (1,000 Points) & RADAR Matrix

| Pillar | Criterion | Weight | RADAR Focus |
| :--- | :--- | :---: | :--- |
| **Direction (200)** | 1. Purpose, Vision & Strategy | 100 | Sound & integrated approaches aligned with ecosystem |
| | 2. Organisational Culture & Leadership | 100 | Value-driven leadership, adaptability, ideation |
| **Execution (400)** | 3. Engaging Stakeholders | 100 | Customers, people, investors, society, partners |
| | 4. Creating Sustainable Value | 200 | Design, delivery, experience, lifecycle sustainability |
| | 5. Driving Performance & Transformation | 100 | Risk, data/analytics, digital & circular transformation |
| **Results (400)** | 6. Stakeholder Perceptions | 200 | Scope, relevance, trends (`>=3` yrs), targets, comparisons |
| | 7. Strategic & Operational Performance | 200 | Financial/CoQ, delivery, sustainability, predictive links |

- **RADAR Scoring Bands:** `0-20%` Anecdotal · `25-45%` Emerging · `50-65%` Structured & Deployed · `70-85%` Benchmarkable & Learning · `90-100%` Role Model.

## 4. Malcolm Baldrige Excellence Framework (1,000 Points)

| Category | Points | Scoring Dimension |
| :--- | :---: | :--- |
| 1. Leadership | 120 | **ADLI** (Approach, Deployment, Learning, Integration) |
| 2. Strategy | 85 | **ADLI** |
| 3. Customers | 85 | **ADLI** |
| 4. Measurement, Analysis & Knowledge Management | 90 | **ADLI** |
| 5. Workforce | 85 | **ADLI** |
| 6. Operations | 85 | **ADLI** |
| 7. Results (Product/Process, Customer, Workforce, Leadership, Financial/Market) | 450 | **LeTCI** (Levels, Trends, Comparisons, Integration) |

- **Baldrige Maturity Bands:** `< 250` Early · `250-450` Systematic · `450-650` Aligned & Learning · `650-800` Integrated Industry Leader · `> 800` World-Class Role Model.
