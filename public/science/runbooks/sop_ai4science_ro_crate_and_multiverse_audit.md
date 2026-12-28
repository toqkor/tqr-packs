---
type: Runbook
title: "SOP: AI4Science, RO-Crate 1.2, FAIR4RS & Multiverse Audit"
description: "Step-by-step Standard Operating Procedure for auditing AI4Science discovery pipelines, FAIR4RS software, RO-Crate 1.2 / Croissant 1.0 bundles, DataCite 4.6 / ORCID / ROR PID graphs, and DML/SBI/Multiverse robustness."
tags: [science, runbook, sop, ai4science, ro-crate, fair4rs, croissant, multiverse, dml]
status: draft
generated: { by: "agent:sci-sota-webgap", at: "2026-12-15T15:55:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: runbooks
x-tqr-version: "2027.01.03"
---

# SOP: AI4Science, RO-Crate 1.2, FAIR4RS & Multiverse Audit

## 1. Trigger & Scope
Execute this SOP whenever a computational study, ML dataset, AI-assisted hypothesis pipeline, or high-dimensional causal/simulation analysis is prepared for synthesis or peer-review verification (`SRB-06`, `SRB-08`).

## 2. Pre-Flight Checklist (`Stage 0`)
1. Confirm `author != verifier` separation (`SCI-R101`) and `Generator != Critic` isolation (`SCI-R141`).
2. Run `science_knowledge_engine.py verify-citations` on all DOIs, URLs, ORCIDs, and ROR IDs; quarantine any search redirects or bare domain roots (`SCI-R150`).
3. Verify EU AI Act Article 2(6) research exemption bounds if the artifact involves psychometric or legal scoring (`SCI-R157`).

## 3. Execution Steps
### Step 1: AI4Science Hypothesis & Hallucination Audit
- Inspect tournament logs (Elo rankings, reflection/falsification critiques) and verify that FMEA was executed prior to downstream experimental steps (`SCI-R142`).
- Check semantic entropy across >= 3 independent model samples for key mechanistic claims; downgrade high-variance claims to `INCONCLUSIVE`.

### Step 2: FAIR4RS & Packaging Validation
- Verify research software has a Zenodo DOI or Software Heritage `SWHID`, `CITATION.cff` / `codemeta.json`, SPDX license, and pinned lockfile (`SCI-R143`).
- Validate `ro-crate-metadata.json` against RO-Crate 1.2 (Profile Crates, Detached Crates, FAIR Signposting) (`SCI-R144`).
- For ML datasets, validate Croissant 1.0 JSON-LD (`cr:FileObject` SHA-256, `cr:FileSet`, `cr:RecordSet`, `cr:Field`, explicit splits) (`SCI-R145`).
- Confirm DataCite 4.6 metadata (`Award`, `Project`, `RRID`, `CSTR`, `IsTranslationOf`) linked to `ORCID iD` and `ROR ID` (`SCI-R146`).

### Step 3: Causal, Simulation & Multiverse Robustness
- For DML estimators: verify Neyman-orthogonal scores, $K$-fold cross-fitting, and positivity/overlap (`SCI-R151`).
- For SBI models: verify Simulation-Based Calibration (SBC) rank uniformity (`SCI-R152`).
- Run `science_knowledge_engine.py multiverse-checklist` and confirm pre-specified, defensible analytical forks with median effect and IQR reported (`SCI-R153`).

## 4. Acceptance & Abstention Criteria
- **PASS (`VERIFIED`):** All PIDs resolve, RO-Crate/Croissant SHA-256 digests match, and multiverse/DML/SBC checks pass independent review.
- **ABSTAIN (`UNVERIFIED` / `QUARANTINED`):** Missing software PID/license, unresolved citations, or uncalibrated SBI posteriors.
