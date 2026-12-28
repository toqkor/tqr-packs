---
type: Reference
title: "Toyota, GM & Industrial Excellence Manual"
description: "Deep-dive on TPS, GM GMS and Built-In Quality, Ford 8D, AIAG Core Tools, Lean Six Sigma, TQM and Hoshin Kanri, with operating guidance."
tags: [quality, tps, gm, biq, 8d, aiag, lean, six-sigma, tqm, hoshin-kanri]
status: stable
generated: { by: "agent:domain-arch", at: "2026-12-14T08:00:00Z" }
verified: []
stale_after: "2027-06-14"
---

# Toyota, GM & Industrial Excellence Manual

Summary tables: [`../standards/industrial-tps-gm-six-sigma.md`](../standards/industrial-tps-gm-six-sigma.md).

## 1. TPS Operating Logic

1. **Takt time** = available time / demand sets the beat. **Pull** via kanban supermarkets; replenish on consumption.
2. **Heijunka box** levels mix; reduces mura and buffer inventory.
3. **Standardized work** = takt, work sequence, standard WIP. It is the baseline; Kaizen improves it, then re-standardize.
4. **Jidoka in practice:** define abnormality conditions, stop rule, who responds, escalation time. Andon response target: team leader within seconds; supervisor on unresolved cycle.
5. **Poka-yoke design ladder:** eliminate (design out) > prevent (physical) > detect-and-stop > detect-and-warn > inspect.
6. **A3 thinking:** one sheet, left side problem understanding, right side countermeasures; reviewed through coaching, not approval theater. Nemawashi precedes the A3 review.
7. **Toyota Kata:** weekly five-question coaching cycle: target condition, actual condition, obstacles, next step, when can we see what we learned.
8. **Genchi Genbutsu:** problem statements require direct observation at the gemba; reports alone are not evidence.

## 2. GM Built-In Quality

| BIQ Level | Detection point | Response |
| :--- | :--- | :--- |
| 1 | In-station, by operator or machine | Stop, fix at source |
| 2 | Next station verifies previous | Reject back, no pass-on |
| 3 | In-process downstream check | Contain, trace |
| 4 | End-of-line audit/test | Sort, rework, root cause |
| 5 | Customer/field | Recall/warranty, 8D |

Operating rule: each defect found at level N triggers a project to move detection to level N-1. Track escapes by level.

**Shainin Red X:** funnel candidate causes via multi-vari, component search, B vs. C; confirm with full factorial; lock with control plan.

## 3. Ford 8D Operating Rules

- D2 uses IS/IS-NOT across what/where/when/how many.
- D3 containment must have verified effectiveness (sort results, certified stock).
- D4 yields two causes: **occurrence** and **escape**. Verify by on/off experiment.
- D5/D6 choose countermeasure by verified effect, not intuition; validate with data.
- D7 updates FMEA, control plan, work instructions, and horizontal deployment to similar processes.
- Closure criteria: no recurrence over agreed window, documents updated, lessons shared.

## 4. AIAG Core Tools Flow

APQP phases generate: DFMEA → PFMEA → control plan → MSA → initial process study (Ppk) → PPAP. FMEA and control plan are living documents updated upon every field or internal failure (feedback loop). Customer-specific requirements (CSR) override defaults.

## 5. Lean Six Sigma Integration

- Lean removes waste and lead time; Six Sigma reduces variation. Use Lean first on flow (VSM), Six Sigma when variation limits capability.
- Project selection: CTQ tied to VOC, financial benefit validated by finance, scope achievable in 3-6 months.
- DMAIC tollgates: charter approved, baseline sigma verified (MSA), root causes proven statistically, pilot results, control plan handed to process owner.

## 6. TQM and Hoshin Kanri

- **TQM pillars:** customer focus, total involvement, process-centered, integrated system, strategic approach, continual improvement, fact-based decisions, communication.
- **Hoshin Kanri:** vision → 3-5 year objectives → annual breakthrough objectives → means → metrics; catchball negotiates feasibility across levels; X-matrix; monthly and annual reviews (PDCA on strategy).

## 7. Common Pitfalls

Tool-first deployment without respect for people; andon pulled but never answered; 8D closed with "operator error"; Cpk computed on unstable or unmeasured data; kaizen without standardization.

## 8. Sources

- [Lean Enterprise Institute](https://www.lean.org/lexicon-terms/)
- [ASQ Six Sigma](https://asq.org/quality-resources/six-sigma)
- [AIAG-VDA FMEA Handbook](https://www.aiag.org/quality/automotive-core-tools/fmea)
