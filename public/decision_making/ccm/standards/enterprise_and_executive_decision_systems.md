---
type: Standard
title: "enterprise & Executive Decision Systems (8-Axis Taxonomy, Rights, Capital & Hygiene)"
description: "10th L3 standard for domain:decision_making synthesizing the 8-axis enterprise decision taxonomy, RAPID/DACI/Vroom-Yetton/Waterline/Believability rights, Rumelt/Martin/Wardley/Thorndike/Real-Options/EVPI/WSJF/Kepner-Tregoe solvers, and MAP/WRAP/Resulting hygiene mapped to tqr-decide enterprise and tqr-decide parliament --preset enterprise."
tags: [tqr, decision_making, enterprise, executive, rapid, evpi, wsjf, kepner_tregoe, real_options, map, wrap]
status: stable
generated: { by: "agent:domain-architect", at: "2026-12-11T12:28:00Z" }
verified:
  - { by: "agent:domain-architect", at: "2026-12-11T12:28:00Z" }
stale_after: "2027-06-11"
ccm_layer: standard
tqr_version: "2026.12.11"
---

# enterprise & Executive Decision Systems

## 1. 8-Axis enterprise Decision Taxonomy
Every enterprise decision is classified across 8 orthogonal axes before solver routing:
1. **Horizon:** Strategic (1–5 yr) | Tactical (quarter/12-Week Year) | Operational (daily/weekly).
2. **Simon Programmability:** Programmed (SOP/Code Node) | Semi-Programmed (MCDA/WSJF) | Non-Programmed Wicked (Tribunal/Parliament).
3. **Reversibility & Real Options:** `TWO_WAY_DOOR` (fast probe, Defer/Tranche/Expand/Abandon) vs `ONE_WAY_DOOR` (`WAITING_HUMAN` + Pre-Mortem).
4. **Governance Topology:** Individual | Dyad | Committee | Westminster Parliament (`tqr-decide parliament --preset enterprise`) | Market/Auction.
5. **Uncertainty Level (`L1–L4`):** Clear Future | Alternate Futures | Range of Futures | True Ambiguity.
6. **Cynefin Domain:** Clear | Complicated | Complex | Chaotic.
7. **Cadence:** Crisis (OODA) | 12-Week Year | Quarterly OKR | Annual Hoshin.
8. **Stakeholder Externalities:** Internal unit economics vs customer/regulatory/EU AI Act spillovers.

## 2. Organizational Decision-Rights & Governance
- **Role Clarity:** **Bain RAPID** (Recommend, Agree, Perform, Input, Decide) and **DACI** (Driver, Approver, Contributor, Informed); avoid RACI diffusion on `ONE_WAY_DOOR` bets.
- **Vroom–Yetton–Jago (`select_vroom_yetton_style`):** Deterministic selection of `AI`, `AII`, `CI`, `CII`, or `GII` based on decision quality requirement, leader information sufficiency, problem structure, and team buy-in need.
- **W.L. Gore Waterline Principle:** Below-the-waterline (`ONE_WAY_DOOR` existential) choices require consultation; above-the-waterline (`TWO_WAY_DOOR`) choices execute locally (`A14` VSM `S1`).
- **Ray Dalio Believability-Weighted Meritocracy (`believability_weighted_vote`):** Weight expert votes by domain track-record credibility; flag divergence between believability-weighted consensus and naive mean.
- **Amazon & Sloan Hygiene:** 6-Pager + PR/FAQ narrative clarity, Single-Threaded Owner (`S1`), Disagree & Commit after `Decide`, and **Alfred Sloan Mandatory Dissent Rule** (table a formal counter-thesis when premature unanimity appears to prevent Janis Groupthink & Abilene Paradox).

## 3. Strategic, Capital Allocation, Product & Pricing Solvers
- **Strategy & Mapping:** **Rumelt Strategy Kernel** (Diagnosis, Guiding Policy, Coherent Action), **Roger Martin Playing to Win & WWHTBT** (What Would Have To Be True?), **Wardley Mapping** (evolutionary stage vs value chain), and **Porter Trade-Offs** (what we explicitly choose *not* to do).
- **Capital Allocation & Real Options (`evaluate_staged_real_option`):** **Thorndike 5-Lever Capital Allocation** ($\text{ROIC} > \text{WACC}$, EVA). Compare static all-in NPV against staged MVE/tranche Real Options with explicit abandonment rights.
- **Value of Information (`compute_evpi_evsi`):** Compute $\text{EMV}^*$, Expected Value with Perfect Information ($\text{EVwPI}$), $\text{EVPI} = \text{EVwPI} - \text{EMV}^*$, and Expected Value of Sample Information ($\text{EVSI}$) before paying for research/probes.
- **Product & Prioritization:** **Goldratt Throughput Accounting** (subordinate to constraint, ignore sunk costs), **Reinertsen WSJF / `CD3`** ($\frac{\text{Userenterprise_opsValue} + \text{TimeCriticality} + \text{RROE}}{\text{JobDuration}}$) and **RICE** (`rank_wsjf_rice`), **Kano** delighters vs must-haves, **Cooper Stage-Gate** vs **Ries Innovation Accounting** (10 Pivot Types).
- **Kepner–Tregoe (`solve_kepner_tregoe`):** Hard boolean `MUST` knockout $\to$ weighted `WANT` utility $\to$ Adverse Consequences ($\text{probability} \times \text{severity}$) risk-adjusted ranking.
- **Pricing:** **Van Westendorp** Price Sensitivity Meter, **Gabor–Granger** elasticity, and **Value-Based 10x Wedge** ($\text{Pain} \ge 5\times$).

## 4. Behavioral & Executive Decision Hygiene
- **Kahneman–Sibony MAP & Outside View:** Mediating Assessments Protocol (score independent dimensions blindly before holistic synthesis) + Reference Class Forecasting (anchor on base rates).
- **Kahneman–Klein RPD Boundary:** Trust expert intuition *only* in high-validity environments with rapid, unambiguous feedback.
- **Heath WRAP:** *Widen* your options (Vanishing Options Test), *Reality-test* assumptions (Ooching), *Attain distance* (10/10/10, Successor Test), and *Prepare to be wrong* (Tripwires / Kill-Switches).
- **Annie Duke Resulting Immunity & Ulysses Contracts:** Separate decision quality from outcome luck (`resulting`), and pre-commit automated kill-switches (`14-day Kill`) before emotional attachment forms.

## 5. CLI & Parliamentary Mapping
- **Quantitative Solvers:** `tqr-decide enterprise --mode {evpi,wsjf,kt,believability,vroom-yetton,real-option,demo} --json` (`src/tqr/decision/enterprise.py`).
- **Multi-Faction Debate:** `tqr-decide parliament --topic "<enterprise decision>" --preset enterprise --emit-bridges --json`.
