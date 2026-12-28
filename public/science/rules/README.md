---
type: Reference
title: "Science Rules & Axiom Registry (160 Rules across 8 Rulebooks)"
description: "L1/L2 progressive-disclosure router for 160 scientific, causal, statistical, synthesis, cognitive, archival, legal, terminological, and AI4Science/SOTA rules (SCI-R001..SCI-R160) across SRB-01..SRB-08."
tags: [tqr, science, rules, ccm, okf, causality, statistics, prisma, psychometrics, legal]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:15:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: rules
x-tqr-version: "2027.01.03"
---

# Science Rules & Axiom Registry (`v1.1.0`)

**Spine:** 160 verifiable rules (`SCI-R001..SCI-R160`) partitioned across 8 modular rulebooks (`SRB-01..SRB-08`) plus a machine-queryable JSON catalog (`science_rules_catalog.json`).

## JIT Rulebook Routing Matrix

| ID | Rulebook | Rules | Core Focus |
| :---: | :--- | :---: | :--- |
| `SRB-01` | [`01-epistemic-falsification-and-causality.md`](01-epistemic-falsification-and-causality.md) | `SCI-R001..R020` | Popperian falsification, Pearlian SCM/DAGs, confounding, colliders |
| `SRB-02` | [`02-experimental-design-and-statistical-power.md`](02-experimental-design-and-statistical-power.md) | `SCI-R021..R040` | Pre-registration, power, SESOI/TOST, multiplicity, missing data |
| `SRB-03` | [`03-systematic-review-and-evidence-synthesis.md`](03-systematic-review-and-evidence-synthesis.md) | `SCI-R041..R060` | PRISMA 2020, PICO, RoB 2, GRADE, heterogeneity, publication bias |
| `SRB-04` | [`04-cognitive-bias-and-psychometric-validity.md`](04-cognitive-bias-and-psychometric-validity.md) | `SCI-R061..R080` | COSMIN, reliability ($\omega$/ICC), CFA, invariance, ICD-11/DSM-5-TR |
| `SRB-05` | [`05-historiography-ego-documents-and-archival-criticism.md`](05-historiography-ego-documents-and-archival-criticism.md) | `SCI-R081..R100` | External/internal criticism, archival provenance, calendar/anachronism |
| `SRB-06` | [`06-data-provenance-reproducibility-and-peer-review.md`](06-data-provenance-reproducibility-and-peer-review.md) | `SCI-R101..R120` | FAIR data, seeds, retraction screening, `author != verifier` |
| `SRB-07` | [`07-prosopography-legal-and-terminology-hygiene.md`](07-prosopography-legal-and-terminology-hygiene.md) | `SCI-R121..R140` | Prosopography, statutory freshness, conflict of laws, DSTU 3966, orthography 2026 |
| `SRB-08` | [`08-ai4science-fair4rs-and-multiverse-reproducibility.md`](08-ai4science-fair4rs-and-multiverse-reproducibility.md) | `SCI-R141..R160` | AI Co-Scientist, FAIR4RS, RO-Crate 1.2, Croissant 1.0, CONSORT 2025, PRISMA-trAIce, DML/SBI/Multiverse, CIDOC-CRM, Akoma Ntoso, UA corpora |

- **Machine-Queryable Catalog:** [`science_rules_catalog.json`](science_rules_catalog.json) (`160` rules).
- **L1 Router:** [`../ccm/README.md`](../ccm/README.md)
