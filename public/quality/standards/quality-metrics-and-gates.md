---
type: Standard
title: Quality Metrics, Formulas and Gates
description: Capability indices, MSA %GRR/ndc, GUM uncertainty/TUR, Taguchi Loss & S/N, sigma/DPMO, FMEA Action Priority, PAF CoQ/COPQ, Little's Law, DORA thresholds and nonconformity gates.
tags: [quality, qms, metrics, spc, cpk, msa, gum, taguchi, coq, dpmo, fmea, dora]
status: stable
generated: { by: "agent:qm-standards-gaps", at: "2026-12-15T08:25:00Z" }
verified: []
stale_after: "2027-06-15"
tqr_version: "2027.01.03"
---

# Quality Metrics, Formulas and Hard Gates

Compute deterministic metrics via `tqr quality {spc|msa|taguchi|coq}` or `qualitas`.

## 1. Metrology (VIM/GUM) & MSA Gates (Precondition to SPC)

| Metric | Formula | Pass Gate | Conditional | Fail / Block |
| :--- | :--- | :---: | :---: | :---: |
| **GUM Combined $u_c$** | $u_c = \sqrt{\sum (c_i u_i)^2}$ ($u_A=s/\sqrt{n}$, rect $u_B=a/\sqrt{3}$) | Budget documented | — | Unstated uncertainty |
| **Expanded $U$ & TUR** | $U = k \cdot u_c$ ($k=2$ ~95%); $\text{TUR} = \text{Tol}/(2U)$ | $\text{TUR} \ge 4:1$ | Guard-banded (ILAC-G8) | No decision rule (17025 cl. 7.8.6) |
| **AIAG MSA %GRR** | $\sigma_{\text{GRR}} / \text{StudyVar}$ or $6\sigma_{\text{GRR}}/\text{Tol}$ | $\le 10\%$ | $10\% < \text{\%GRR} \le 30\%$ | $> 30\%$ (block SPC/PPAP) |
| **MSA ndc / Kappa** | $\text{ndc} = \lfloor 1.41 (\sigma_{\text{part}}/\sigma_{\text{GRR}}) \rfloor$ | $\text{ndc} \ge 5$, $\kappa \ge 0.90$ | $\kappa \in [0.75, 0.90)$ | $\text{ndc} < 5$ or $\kappa < 0.75$ |

Details: [`../ccm/standards/metrology_gum_haccp_and_gxp_compliance.md`](../ccm/standards/metrology_gum_haccp_and_gxp_compliance.md).

## 2. Process Capability & Taguchi Robust Design

Let $USL/LSL$ = spec limits, $\mu$ = mean, $\sigma_w$ = within-subgroup sigma, $\sigma_o$ = overall sigma, $m$ = target:
- **$C_p$** $= (USL - LSL)/(6\sigma_w)$ · **$C_{pk}$** $= \min[(USL-\mu)/(3\sigma_w), (\mu-LSL)/(3\sigma_w)]$.
- **$P_p$** $= (USL - LSL)/(6\sigma_o)$ · **$P_{pk}$** $= \min[(USL-\mu)/(3\sigma_o), (\mu-LSL)/(3\sigma_o)]$.
- **AIAG Gates:** $P_{pk} \ge 1.67$ initial (PPAP); $C_{pk} \ge 1.33$ ongoing; $1.00\text{–}1.33$ conditional (100% inspection); $< 1.00$ reject/contain. Precondition: control chart in control (no tampering per Deming Funnel Rules) + MSA pass.
- **Taguchi Quadratic Loss:** $L(y) = k(y - m)^2$ ($k = A_0/\Delta_0^2$); expected loss $E[L(y)] = k[\sigma^2 + (\mu - m)^2]$.
- **Taguchi S/N (maximize dB):** NB $10\log_{10}(\bar{y}^2/s^2)$; SB $-10\log_{10}(\frac{1}{n}\sum y_i^2)$; LB $-10\log_{10}(\frac{1}{n}\sum 1/y_i^2)$. Details: [`../ccm/standards/qfd_kano_taguchi_robust_design.md`](../ccm/standards/qfd_kano_taguchi_robust_design.md).

## 3. Defects, Sigma & FMEA Action Priority

- **DPU** = defects/units; **DPO** = defects/(units $\times$ opportunities); **DPMO** = DPO $\times 10^6$; **RTY** = $\prod \text{FPY}_i$.
- **$Z_{\text{long}}$** $= \Phi^{-1}(1 - \text{DPMO}/10^6)$; short-term sigma $= Z_{\text{long}} + 1.5$ ($6\sigma = 3.4$ DPMO; $5\sigma = 233$; $4\sigma = 6,210$; $3\sigma = 66,807$).
- **AIAG-VDA FMEA (2019) Action Priority (AP):** H/M/L from $(S, O, D)$ table — **never rank by legacy RPN ($S\times O\times D$) alone** (equal RPN hides $S=9\text{–}10$). Gate: all High AP items have named owner, action, and target date before release.

## 4. Cost of Quality (Campanella PAF / COPQ) & ISO 10014:2021

- **$\text{Total CoQ} = (P + A)_{\text{CoC}} + (IF + EF)_{\text{COPQ}}$** (Prevention, Appraisal, Internal Failure, External Failure).
- **COPQ Iceberg:** visible scrap/warranty (~4–5% revenue) masks hidden churn/rework/expediting (15–25%+ revenue); 1-10-100 leverage favors Prevention.
- **Gates:** Target Total CoQ $\le 5\text{–}8\%$ revenue, $P/\text{CoQ} \ge 25\%$, $EF/\text{CoQ} \le 10\%$; flag $\text{COPQ} > 15\%$ revenue as `CRITICAL`. Details: [`../ccm/standards/cost_of_quality_and_excellence_models.md`](../ccm/standards/cost_of_quality_and_excellence_models.md).

## 5. Flow Metrics & DORA Benchmarks

- **Little's Law:** $L = \lambda W$ ($W = \text{WIP}/\text{throughput}$) · **Kingman's Law:** cap utilization $\rho \le 0.85$.
- **Flow Efficiency (PCE):** value-add time / total lead time $\times 100\%$ (knowledge work 5–15% typical; $> 40\%$ elite).
- **OEE** = Availability $\times$ Performance $\times$ Quality (world class $\ge 85\%$) · **Takt** = available time / demand.

| DORA Metric (2023–2024 clusters) | Elite | High | Medium | Low |
| :--- | :--- | :--- | :--- | :--- |
| Deployment frequency | Multiple/day | Daily–weekly | Weekly–monthly | Monthly–6 mo |
| Lead time for changes | $< 1$ day | 1 day–1 week | 1 week–1 month | 1–6 months |
| Change failure rate | 0–15% | 16–30% | 16–30% | 16–30%+ |
| Time to restore | $< 1$ hour | $< 1$ day | 1 day–1 week | 1 week–1 month |

## 6. Nonconformity, Edition Guard & Release Gates

| Class | Definition | Gate Action |
| :--- | :--- | :--- |
| **Major NC** | Systemic failure, unmet active requirement, customer/safety/food/GxP risk | Block release/certificate; contain 24h; 8D/CAPA; verified closure (`ONE_WAY_DOOR`) |
| **Minor NC** | Isolated lapse; no systemic impact | Corrective action plan $\le 30$ days; verified at next audit |
| **OFI** | Improvement opportunity | Log in backlog; non-blocking |
| **Edition Violation** | Citing repealed pre-2015/2018 clause as active (`StandardEditionGuard`) | Block document approval; map via edition precedence standard |

**Software gate checklist:** all tests green; coverage non-decreasing; 0 open Sev-1/2; SLO burn in budget; security scan clean of critical; rollback tested; runbook updated ([`../workflows/it-release-quality-gate-pipeline.md`](../workflows/it-release-quality-gate-pipeline.md)).

## 7. Sources

- [AIAG SPC/MSA](https://www.aiag.org/quality/automotive-core-tools) · [JCGM 100 GUM](https://www.bipm.org/en/committees/jc/jcgm/publications) · [NIST e-Handbook](https://www.itl.nist.gov/div898/handbook/pmc/section1/pmc16.htm) · [ASQ CoQ](https://asq.org/quality-resources/cost-of-quality) · [DORA](https://dora.dev/research/)
