---
type: Standard
title: Industrial Quality - TPS, GM BIQ, Ford 8D, AIAG Core Tools, QFD/Taguchi, Six Sigma & Gurus
description: Toyota Production System, GM GMS/BIQ, Ford 8D, AIAG Core Tools (FMEA 2019), QFD/Kano/Taguchi robust design, Six Sigma DMAIC/DMADV, Office Kaizen, quality gurus and Lean toolset.
tags: [quality, qms, tps, lean, six-sigma, 8d, aiag, kaizen, qfd, taguchi, kano]
status: stable
generated: { by: "agent:qm-standards-gaps", at: "2026-12-15T08:25:00Z" }
verified: []
stale_after: "2027-06-15"
tqr_version: "2027.01.03"
---

# Industrial Quality Canon

## 1. Toyota Production System (TPS)

Two pillars: **Just-in-Time** (pull, takt, kanban, one-piece flow) and **Jidoka** (automation with a human touch). Foundation: Heijunka, standardized work, Kaizen.

| Element | Meaning |
| :--- | :--- |
| **Jidoka / Andon** | Machine/worker stops on abnormality; visual/audible cord signals immediate swarm |
| **Poka-Yoke** | Mistake-proofing: prevention (impossible error) or detection (instant alert) |
| **Heijunka / JIT** | Level volume/mix; produce only what is needed, when needed, in exact quantity |
| **Genchi Genbutsu** | Go and see the actual place (gemba) and actual object |
| **Nemawashi / A3** | Consensus-building prior to decision; one-page PDCA problem-solving story |
| **Toyota Kata** | Improvement Kata (direction, current/target condition, experiments) + Coaching Kata |

Eight wastes (*muda*): defects, overproduction, waiting, non-utilized talent, transport, inventory, motion, extra processing; plus *mura* (unevenness) and *muri* (overburden).

## 2. General Motors & Ford 8D

- **GM GMS & Built-In Quality (BIQ L1–L5):** L1 detect at station & stop; L2 contain at station; L3 detect downstream; L4 end-of-line audit; L5 customer/field escape. Shift detection to L1.
- **Shainin Red X:** isolate dominant cause ("Red X") driving "Green Y" output via component search, paired comparison, multi-vari, variable search.
- **Ford 8D:** D0 emergency response, D1 team, D2 IS/IS-NOT problem statement, D3 interim containment, D4 root cause & escape point, D5 permanent corrective action selection, D6 implement & validate, D7 systemic recurrence prevention, D8 team recognition.

## 3. AIAG Core Tools (IATF 16949:2016) & Robust Design (QFD / Kano / Taguchi)

| Tool | Purpose & Normative Baseline |
| :--- | :--- |
| **APQP (3rd Ed.) & Control Plan** | Five phases: plan, product design, process design, validation, feedback/CA; standalone Control Plan |
| **PPAP (4th Ed.)** | 18 elements; submission levels 1–5; production part approval |
| **AIAG-VDA FMEA (2019)** | Seven-step approach; replaces RPN-only ranking with **Action Priority (H/M/L)** |
| **MSA (4th Ed.) & SPC (2nd Ed.)** | ANOVA Gage R&R (`%GRR <= 10%`, `ndc >= 5`), bias/linearity/stability; control charts & Cp/Cpk/Pp/Ppk |
| **Kano + QFD (4-Phase HoQ)** | Classify VoC (M/O/A/I/R + decay law); cascade WHATs → HOWs → Parts → Process → Control Plan |
| **Taguchi Robust Design & Inversion-Based AFA** | System → Parameter → Tolerance Design; Loss $L(y)=k(y-m)^2$, S/N ratios, L4/L8/L9 arrays, inverted failure discovery |

Full formulas & DOE protocol: [`../ccm/standards/qfd_kano_taguchi_robust_design.md`](../ccm/standards/qfd_kano_taguchi_robust_design.md) (`tqr quality taguchi`, `tqr quality msa`).

## 4. Six Sigma (ISO 18404:2015)

- Origin: Motorola (Bill Smith, 1986); target 3.4 DPMO at 1.5$\sigma$ shift.
- **DMAIC:** Define (charter, VoC/Kano, CTQ) → Measure (MSA, baseline) → Analyze (root cause, hypothesis tests) → Improve (DOE/Taguchi, pilot) → Control (control plan, SPC).
- **DMADV (DFSS):** Define, Measure, Analyze, Design (QFD/Robust Design), Verify. Belts: Yellow, Green, Black, Master Black (ISO 18404:2015 competence tiers).

## 5. Quality Gurus & Classical Pillars

| Guru | Enduring Engineering Contribution |
| :--- | :--- |
| **Shewhart / Deming** | Control charts, PDSA, 14 Points, System of Profound Knowledge, 94/6 rule, **4 Funnel Rules** (anti-tampering) |
| **Juran / Feigenbaum / Campanella** | Quality Trilogy, Pareto, Total Quality Control, **PAF Cost of Quality & COPQ Iceberg** |
| **Crosby / Ishikawa** | Zero Defects, price of nonconformance; Fishbone, **7 QC tools**, quality circles |
| **Taguchi / Akao / Kano** | Quadratic Loss Function, S/N Robust Design, Orthogonal Arrays; QFD HoQ; Kano 5-category VoC |
| **Ohno / Shingo / Lareau** | TPS (JIT + Jidoka); Poka-Yoke, SMED, Zero QC; **Office Kaizen** (white-collar/administrative waste elimination) |

## 6. Lean, Excellence & Supporting Systems

- **Lean & 5S/6S:** Value, Value Stream, Flow, Pull, Perfection (VSM); Sort, Set in order, Shine, Standardize, Sustain (+ Safety); **Office Kaizen** extends 5S/VSM/visual management to administrative & knowledge workflows.
- **TPM:** OEE = Availability $\times$ Performance $\times$ Quality; autonomous maintenance; 8 pillars.
- **TQM, EFQM 2020/2025, Baldrige & Hoshin Kanri:** Policy deployment via X-Matrix & Catchball; RADAR / 1,000-pt self-assessment — see [`../ccm/standards/cost_of_quality_and_excellence_models.md`](../ccm/standards/cost_of_quality_and_excellence_models.md) & [`../playbooks/excellence-models-efqm-baldrige-tqm-playbook.md`](../playbooks/excellence-models-efqm-baldrige-tqm-playbook.md).

## 7. Application & Sources

- Workflows & Runbooks: [`../workflows/8d-capa-root-cause-pipeline.md`](../workflows/8d-capa-root-cause-pipeline.md) · [`../runbooks/andon-8d-incident-response.md`](../runbooks/andon-8d-incident-response.md) · [`../runbooks/spc-fmea-capability-check.md`](../runbooks/spc-fmea-capability-check.md) · [`../runbooks/qfd-kano-and-taguchi-doe-runbook.md`](../runbooks/qfd-kano-and-taguchi-doe-runbook.md).
- Deep dive: [`../methodologies/toyota-gm-industrial-excellence.md`](../methodologies/toyota-gm-industrial-excellence.md) · [Lean Enterprise Institute](https://www.lean.org/lexicon-terms/) · [AIAG Core Tools](https://www.aiag.org/quality/automotive-core-tools) · [ASQ](https://asq.org/quality-resources/lean).
