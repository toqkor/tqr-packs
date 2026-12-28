---
type: Reference
title: "Playbook: Study Design Selection Matrix"
description: "Decision matrix mapping epistemic questions and ethical/practical constraints to RCT, quasi-experimental, observational, psychometric, or archival designs."
tags: [science, playbook, study-design, causality, rct, quasi-experimental]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:25:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: playbooks
x-tqr-version: "2027.01.03"
---

# Study Design Selection Matrix

| Question Type | Randomization Feasible? | Primary Design | Mandatory Identification / Validity Guard |
| :--- | :---: | :--- | :--- |
| **Treatment efficacy (`do(X)`)** | Yes | Parallel / Cluster RCT | Pre-registration, ITT, power `>= 0.80`, `CONSORT` |
| **Policy / natural shock (`do(X)`)** | No (exogenous cutoff/time) | RDD / DiD / IV | McCrary continuity, parallel trends, `F > 10` |
| **Etiology / exposure (`PECO`)** | No (ethical bar) | Prospective Cohort + DAG | Backdoor adjustment, `E-value`, `STROBE` |
| **Latent construct / scale** | N/A | EFA -> independent CFA | $\omega$/ICC, `CFI >= 0.95`, scalar invariance (`COSMIN`) |
| **Historical event / actor** | N/A | Archival + Prosopography | `>= 2` independent primary sources, calendar check |
| **Normative validity** | N/A | Statutory + Case Analysis | Official gazette freshness, *lex specialis/posterior* |
