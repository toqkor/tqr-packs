---
type: Standard
title: "Deming Variation, Anti-Tampering Funnel Rules, MSA Data-Trust & AIAG-VDA AP Gates"
description: "15th L3 standard for domain:decision_making uniting Deming System of Profound Knowledge, 4 Funnel Rules anti-tampering, enumerative vs analytic studies, AIAG MSA %GRR/ndc data-trust gates before MCDA, and AIAG-VDA 2019 Action Priority vs legacy RPN."
tags: [tqr, decision_making, quality, deming, variation, tampering, msa, spc, fmea, action-priority]
status: stable
generated: { by: "agent:qm-cross-domains", at: "2026-12-15T08:15:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: standard
x-tqr-version: "2027.01.03"
---

# Deming Variation, Anti-Tampering Funnel Rules, MSA & Action Priority Gates

## 1. Deming System of Profound Knowledge (SoPK) & Common vs Special Cause (`F500-80`)
Every operational, metric, or portfolio decision must separate **Common-Cause Variation** (inherent system noise, ~94% of outcomes) from **Special-Cause Variation** (assignable shock outside statistical control limits, ~6%) across Deming's four SoPK lenses: *Appreciation for a System*, *Knowledge about Variation*, *Theory of Knowledge (PDSA)*, and *Psychology*.
- **Type I Mistake (Tampering):** Treating common-cause fluctuation as a special cause and reacting to single data points — strictly increases output variance and wastes resources.
- **Type II Mistake (Neglect):** Treating a genuine special-cause shift (Nelson / Western Electric rule breach) as routine noise and failing to isolate the root cause.

## 2. Deming's 4 Funnel Rules — Formal Anti-Tampering Theorem
When a stable process exhibits white-noise variation $\sigma^2$ around target $T$, ad-hoc reactive adjustments mathematically degrade performance:

| Funnel Rule | Adjustment Policy | Resulting Variance / Behavior | Decision Verdict |
| :--- | :--- | :--- | :--- |
| **Rule 1 (Leave Alone)** | Keep aim fixed at $T$; change system *only* via PDSA | Minimum achievable variance $\sigma^2$ | **REQUIRED** for stable processes |
| **Rule 2 (Compensate Last Error)** | Move aim by $-e_{t-1}$ from current setting | Doubles variance to $2\sigma^2$ (oscillation) | **FORBIDDEN** (knob-twiddling) |
| **Rule 3 (Compensate From Target)** | Move aim to $-z_{t-1}$ relative to $T$ | Exploding symmetric oscillation ($\to \infty$) | **FORBIDDEN** (overcorrection) |
| **Rule 4 (Aim at Last Drop)** | Set aim equal to last observed output $z_{t-1}$ | Random walk drifting infinitely from $T$ | **FORBIDDEN** ("telephone game") |

**Anti-Tampering Gate:** Never retune hyperparameters, pricing, SLAs, or staffing from a single period's variance without a confirmed control-chart special-cause signal (`tqr quality spc`). To shrink common-cause $\sigma^2$, change the underlying system through a bounded `TWO_WAY_DOOR` PDSA experiment.

## 3. Enumerative vs Analytic Studies (Deming 1953 / 1975)
- **Enumerative Study:** Action targets a *static, finite frame* already in existence (e.g., auditing an invoice batch or counting defectives in a shipped lot). Classical probability sampling, confidence intervals, and $p$-values are valid.
- **Analytic Study:** Action targets a *future cause-system* (e.g., choosing a new architecture, venture GTM, or supplier to improve next quarter's outcomes). Static $p$-values do **not** guarantee future validity; require process stability (SPC), subject-matter causal theory (`Pearl do(X)`), replication across strata, and sequential PDSA verification.

## 4. MSA Data-Trust Pre-Gate Before MCDA, Conformal & Kelly Decisions
Garbage telemetry corrupts BWM/TOPSIS/VIKOR rankings, Brier calibration, and Kelly sizing. Before trusting any sensor, rubric, or KPI feed in a decision crucible, run **Measurement System Analysis (AIAG MSA 4th Ed.)** via `tqr quality msa`:
- **Repeatability ($EV$)** = equipment/evaluator self-consistency; **Reproducibility ($AV$)** = between-appraiser/judge disagreement; **Total Gage R&R:** $\sigma_{\text{GRR}} = \sqrt{\sigma_{\text{EV}}^2 + \sigma_{\text{AV}}^2}$, $\%GRR = 100 \times (\sigma_{\text{GRR}} / \sigma_{\text{Total}})$.
- **Number of Distinct Categories:** $\text{ndc} = \lfloor 1.41 \times (\sigma_{\text{Part}} / \sigma_{\text{GRR}}) \rfloor$.
- **Mandatory Data-Trust Thresholds:**
  - `%GRR < 10%` **and** `ndc >= 5`: **ACCEPTABLE** — data trusted for MCDA / Conformal / Kelly.
  - `10% <= %GRR <= 30%` and `ndc >= 5`: **CONDITIONAL** — disclose measurement error band and require risk owner sign-off.
  - `%GRR > 30%` **or** `ndc < 5`: **HARD VETO (UNTRUSTED DATA)** — halt ranking/optimization; remediate rubric, gauge, or instrumentation first.

## 5. AIAG-VDA 2019 Action Priority (`H / M / L`) vs Legacy RPN
Legacy $RPN = S \times O \times D$ violates Axiom `A01` (Zero-Ruin) because multiplication treats Severity, Occurrence, and Detection symmetrically (e.g., catastrophic $S=10, O=2, D=2 \implies RPN=40$ ranks *below* minor $S=4, O=5, D=5 \implies RPN=100$):
- **Mandatory Replacement:** Use **AIAG-VDA 2019 Action Priority (`High` / `Medium` / `Low`)**, which gates hierarchically on **Severity first**, then **Occurrence**, then **Detection**:
  - `AP = High`: Mandatory design/process risk reduction or documented engineering sign-off (`ONE_WAY_DOOR` escalation for $S \in \{9,10\}$ safety/ruin modes).
  - `AP = Medium`: Recommended mitigation or explicit justification in `decision_spec.yaml`.
  - `AP = Low`: Acceptable residual risk; monitor via SPC/telemetry.

## 6. Operational Gate Matrix & Cross-Domain References

| Gate / Standard | Quantitative Floor / Trigger | Deterministic CLI / Engine | Escalation Action |
| :--- | :--- | :--- | :--- |
| **Anti-Tampering (Funnel)** | Zero reactive tweaks on common-cause noise | `tqr quality spc` | Block Rule 2–4 tweaks; open PDSA study |
| **Analytic Causal Check** | Future-process claims require stability + `do(X)` | `tqr-decide causal --json` | Reject static $p$-value extrapolation |
| **MSA Data-Trust Gate** | `%GRR < 10%` (cond. `<=30%`) & `ndc >= 5` | `tqr quality msa` | `%GRR > 30%` or `ndc < 5` -> DATA VETO |
| **AIAG-VDA Action Priority** | `S` prioritized over `O`, `D`; no RPN threshold | `tqr quality fmea` / `decision_gate_hook.py` | `AP=High` / `S>=9` -> `WAITING_HUMAN` |

- **Cross-Domain Corpus & Tunnels:** [`../README.md`](../README.md) · [`../../library/QUALITY_VARIATION_AND_RISK_DECISION_CATALOG.md`](../../library/QUALITY_VARIATION_AND_RISK_DECISION_CATALOG.md) · [`../../../quality/ccm/README.md`](../../../quality/ccm/README.md) · [`../../../ideation/ccm/standards/qfd_kano_taguchi_and_triz_quality.md`](../../../ideation/ccm/standards/qfd_kano_taguchi_and_triz_quality.md).
- **Primary Sources:** W. Edwards Deming, *Out of the Crisis* (1986) & *The New Economics* (1993); W. E. Deming, *On Probability as a Basis for Action* (*Am. Stat.*, 1975); AIAG *Measurement Systems Analysis (MSA)* 4th Ed. (2010); AIAG & VDA *FMEA Handbook* 1st Ed. (2019).
