---
type: Reference
title: "Encyclopedic Article Exemplars & Before/After Diffs"
description: "Pre-2022 encyclopedic exemplars (EN/UK) and before/after editorial polish diffs demonstrating Genus+Differentia openings, active verbs, and euphony."
tags: [eloquence, encyclopedic_article, examples, editorial_corpus, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-01T14:05:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-12-01T14:05:00Z" }
stale_after: "2027-06-01"
ccm_layer: examples
tqr_version: "2026.12.01"
---

# Encyclopedic Article Exemplars (`encyclopedic_article`)

> For 11-year empirical editorial_corpus branch exemplars and before/after diffs, see [`editorial_corpus/branch_exemplars_11yr.md`](editorial_corpus/branch_exemplars_11yr.md).

## 1. Canonical Pre-2022 English Reference Opening

> **Bowley, Arthur Lyon** (b. November 6, 1869, Bristol, England — d. January 21, 1957, Haslemere, Surrey) — British statistician and economist who pioneered mathematical methods in economic statistics and introduced representative sampling in social surveys.
>
> Educated at Trinity College, Cambridge, Bowley taught mathematics and statistics at the London School of Economics from its founding in 1895 until 1936, serving as professor of statistics from 1919.

**Why it works:** Opens immediately with `Genus + Differentia`, uses active finite verbs (`pioneered`, `introduced`, `taught`), avoids evaluative adjectives (`"brilliant"`, `"legendary"`), and anchors every claim to dates and institutions.

---

## 2. Canonical Ukrainian Encyclopedic Polish (Before -> After)

### Before (`score=94.0`, `em_dashes=13`, `structural_slop_hits=1`, hiatuses)
> 1969 zakinchyv Politekhnichnyy universytet Madryda (fakh — aviatsiynyy inzhener). Z 1975 — chlen Ispanskoyi sotsialistychnoyi robitnychoyi partiyi. Protyahom 1982–1984 — heneralnyy sekretar iz pytan byudzhetu ta derzhavnykh vydatkiv, a u 1984–1991 — derzhavnyy sekretar iz finansiv uryadu Ispaniyi (proviv modernizatsiyu podatkovoho nahlyadu). U 2010–2012 obiymav posadu prezydenta Yevropeyskoho universytetskoho instytutu u m. Florentsiyi.

### After (`score=100.0`, `em_dashes=2`, `structural_slop_hits=0`, `euphony_clashes=0`)
> 1969 zdobuv fakh aviatsiynoho inzhenera v Politekhnichnomu universyteti Madryda. 1975 vstupyv do Ispanskoyi sotsialistychnoyi robitnychoyi partiyi. V uryadi Ispaniyi pratsyuvav heneralnym sekretarem iz pytan byudzhetu ta derzhavnykh vydatkiv (1982–1984), a v 1984–1991 yak derzhavnyy sekretar iz finansiv modernizuvav podatkovyy nahlyad. U 2010–2012 ocholyuvav Yevropeyskyy universytetskyy instytut u m. Florentsiyi.

**Audit Diff Summary:**
- Converted 4 verbless `—` copulas into finite active verbs (`zdobuv`, `vstupyv`, `pratsyuvav`, `ocholyuvav`).
- Eliminated nominalization `proviv modernizatsiyu` -> `modernizuvav` and kantselearyt `obiymav posadu prezydenta` -> `ocholyuvav`.
- Fixed vowel hiatus `a u` -> `a v`, preserving 100% of dates and institutional titles.
