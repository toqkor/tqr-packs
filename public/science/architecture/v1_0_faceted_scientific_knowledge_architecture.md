---
type: Reference
title: "Faceted Scientific Knowledge Architecture (v1.0.0)"
description: "6-facet architecture for organizing, evaluating, and verifying scientific, cognitive, historical, and legal knowledge in TQR."
tags: [tqr, science, architecture, facets, causality, grade, prisma, provenance]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:10:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: architecture
x-tqr-memory-class: semantic
x-tqr-version: "2027.01.03"
---

# Faceted Scientific Knowledge Architecture (`v1.0.0`)

## 1. Six Orthogonal Knowledge Facets
Every scientific artifact or claim in `domain:science` is indexed across six orthogonal facets:

1. **Epistemic Discipline:** `empirical_experimental`, `observational_epidemiological`, `cognitive_psychometric`, `formal_mathematical`, `prosopographical_historiographical`, `legal_normative`.
2. **Causal & Inferential Layer (`Pearl`):** `associational` ($P(Y|X)$), `interventional` ($P(Y|do(X))$), `counterfactual` ($P(Y_x|X', Y')$), `normative_interpretive`.
3. **Evidence Certainty & Bias Tier:** `GRADE` (`High`, `Moderate`, `Low`, `Very Low`), `RoB 2` (`Low`, `Some Concerns`, `High`), or Archival/Legal (`Primary Attested`, `Corroborated Secondary`, `Inferred`, `Unverified`).
4. **Temporal & Edition Freshness (`ScientificEditionAndFreshnessGuard`):** Active edition/statute date, retraction status, and *tempus regit actum* validity window.
5. **Jurisdiction & Linguistic Register:** Jurisdiction (`UA`, `EU`, `International`), terminology standard (`DSTU 3966`, `ICD-11`, `DSM-5-TR`), and orthography (`orthography 2026`).
6. **Verification State (`author != verifier`):** `draft`, `extracted`, `independently_verified`, `abstained`.

## 2. Two-Stage Pipeline Separation
- **Stage A — Epistemic Lock (`domain:science`):** Screen sources, compute estimators, construct DAGs, verify archival/statutory provenance, and lock numerical/factual claims.
- **Stage B — Presentation / Serialization:** Route human-facing narratives to `domain:eloquence` (`ISO 24495-1`, `orthography 2026`) or machine-facing outputs to `.quipu` / `.qloom` / `JSON` without altering locked facts.

## 3. Abstention & Quarantine Gate
Claims failing DOI/archival resolution, exhibiting unmitigated collider/confounder bias, or relying on repealed statutes/retracted papers are quarantined as `ABSTAINED` or `UNVERIFIED` and never promoted to `stable`.
