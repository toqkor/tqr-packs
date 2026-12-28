---
type: Standard
title: AI4Science, RO-Crate 1.2, FAIR4RS, Croissant 1.0 & PID Graph Standard
description: L3 operational standard for multi-agent AI Co-Scientist falsification loops, FAIR4RS software compliance, RO-Crate 1.2 packaging, MLCommons Croissant 1.0, DataCite 4.6, and ORCID/ROR PID graphs.
tags: [science, ai4science, fair4rs, ro-crate, croissant, datacite, orcid, ror]
status: draft
generated: { by: "agent:sci-sota-webgap", at: "2026-12-15T15:40:00Z" }
verified: []
stale_after: "2027-06-15"
tqr_version: "2027.01.03"
---

# AI4Science, RO-Crate 1.2, FAIR4RS, Croissant 1.0 & PID Graph Standard

## 1. Principle
Agentic scientific discovery and computational research artifacts MUST be **reproducible, machine-actionable, and cryptographically verifiable**. Raw code repositories and unverified AI-generated hypotheses are insufficient; every computational study MUST bind software, data, and provenance into a persistent-identifier (PID) graph.

## 2. Multi-Agent AI4Science Controls
1. **Role Separation:** Separate **Hypothesis Generator**, **Adversarial Critic/Falsifier**, and **Tournament Ranker** (`Elo` pairwise adjudication) so no agent self-validates.
2. **Semantic Entropy & FMEA:** Track cross-sample semantic variance on mechanistic claims and apply Failure Mode and Effects Analysis (FMEA) before wet-lab or downstream execution.
3. **Zero-Trust Grounding:** Reject unverified DOIs, hijacked identifiers, and out-of-distribution tool outputs; tag ungrounded claims `UNVERIFIED`.

## 3. FAIR4RS (Research Software) Mandates
- **Findable & Accessible:** Assign a persistent software PID (Zenodo DOI or Software Heritage `SWHID`) beyond mutable Git URLs (`ReSA Actionable FAIR4RS`).
- **Interoperable & Reusable:** Include `CITATION.cff` or `codemeta.json`, explicit SPDX license, and pinned dependency lockfiles (`pyproject.toml` / container digest).

## 4. Packaging & Dataset Metadata Stack
- **RO-Crate 1.2 (`w3id.org/ro/crate/1.2`):** Package outputs with `ro-crate-metadata.json` (JSON-LD), declaring Profile Crates, Detached Crates (API-served), Inter-Crate references, and FAIR Signposting headers.
- **MLCommons Croissant 1.0 (`mlcommons.org/croissant/1.0`):** Describe ML datasets across four layers: Dataset Metadata, Resource (`cr:FileObject`, `cr:FileSet` with `sha256`), Structure (`cr:RecordSet`, `cr:Field`), and Semantic (splits, labels).
- **DataCite 4.6 & ORCID/ROR PID Graph:** Bind creators (`ORCID iD`), affiliations (`ROR ID`), grants/projects (`resourceTypeGeneral: Award | Project`), biological/core inputs (`RRID`, `CSTR`), and translations (`IsTranslationOf` / `HasTranslation`).

## 5. Verification Gate
- Reject ML datasets missing `dct:conformsTo: "http://mlcommons.org/croissant/1.0"` or SHA-256 digests.
- Reject research software workflows lacking a pinned environment, SPDX license, or resolvable PID.
- Verify every cited DOI, ORCID, and ROR resolves to canonical primary metadata (`author != verifier`).

## 6. Minimal Compliance Checklist
1. **AI4Science:** Generator != Falsifier != Ranker; FMEA logged.
2. **FAIR4RS:** Software DOI/`SWHID` + `CITATION.cff` + SPDX license.
3. **RO-Crate 1.2 / Croissant 1.0:** Valid JSON-LD + SHA-256 manifests.
4. **PID Graph:** `ORCID` + `ROR` + `DataCite 4.6` relations linked.
