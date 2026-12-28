---
type: Reference
title: "SCI-EX-04: Cognitive Psychometrics and Replication Audit"
description: "Worked audit catching underpowered sample size, p-hacking, and outdated DSM-IV terminology."
tags: [science, examples, psychology, psychometrics, replication]
status: stable
generated: { by: "sci-subsystems", at: "2026-12-15T14:00:00Z" }
verified: []
stale_after: "2027-06-15"
---

# SCI-EX-04: Cognitive Psychometrics & Replication Audit

- **Scenario:** Manuscript claims a novel cognitive priming effect ($N = 28$, $p = 0.047$) and classifies participants using `DSM-IV` criteria.
- **Gate 1 (Statistical Power):** At $N = 28$ (14/group), power to detect a realistic $d = 0.40$ is only $18\%$; Type M (magnitude) exaggeration risk is severe.
- **Gate 2 (Edition Freshness):** `DSM-IV` was superseded by `DSM-5` (2013) and `DSM-5-TR` (2022) / `ICD-11`; diagnostic criteria must be updated or flagged as `historical_reference`.
- **Remediation:** Require preregistered replication with $N \ge 200$ ($80\%$ power at $d = 0.40$), report 95% CI and Bayes Factor $BF_{10}$, and align diagnostic terms to `DSM-5-TR` / `ICD-11`.
