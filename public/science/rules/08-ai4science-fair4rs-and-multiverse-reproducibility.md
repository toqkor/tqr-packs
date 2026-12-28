---
type: Rule
trigger: "On any AI4Science pipeline, FAIR4RS software release, RO-Crate/Croissant package, CONSORT/SPIRIT 2025 trial, PRISMA-trAIce synthesis, DML/SBI/Multiverse model, GLAM/Akoma Ntoso artifact, or UA corpus check"
description: "SRB-08: 20 rules (SCI-R141..SCI-R160) governing AI4Science falsification tournaments, FAIR4RS, RO-Crate 1.2, Croissant 1.0, DataCite 4.6, CONSORT/SPIRIT 2025, PRISMA-trAIce, DML/SBI/Multiverse, CIDOC-CRM/Akoma Ntoso, EU AI Act Art. 2(6), and UA open corpora."
tags: [science, rules, ai4science, fair4rs, ro-crate, croissant, consort-2025, prisma-traice, multiverse, dml]
status: draft
generated: { by: "agent:sci-sota-webgap", at: "2026-12-15T15:50:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: rules
x-tqr-version: "2027.01.03"
---

# SRB-08: AI4Science, FAIR4RS & Multiverse Reproducibility (`SCI-R141..SCI-R160`)

- `SCI-R141`: Separate Hypothesis Generator, Adversarial Critic/Falsifier, and Tournament Ranker in AI Co-Scientist pipelines (`Generator != Critic`).
- `SCI-R142`: Track semantic entropy across independent model samples and run FMEA before downstream experimental or clinical execution.
- `SCI-R143`: Enforce FAIR4RS compliance for research software: persistent DOI/`SWHID`, `CITATION.cff`/`codemeta.json`, SPDX license, and pinned lockfiles.
- `SCI-R144`: Package computational research bundles as RO-Crate 1.2 (`ro-crate-metadata.json`) declaring Profile Crates, Detached Crates, and FAIR Signposting.
- `SCI-R145`: Describe ML datasets with MLCommons Croissant 1.0 (`cr:FileObject` with `sha256`, `cr:FileSet`, `cr:RecordSet`, `cr:Field`, and explicit splits).
- `SCI-R146`: Link scholarly outputs using DataCite Schema 4.6 (`Award`, `Project`, `RRID`, `CSTR`, `IsTranslationOf`) alongside `ORCID iD` and `ROR ID`.
- `SCI-R147`: Audit randomized trial protocols against SPIRIT 2025 (34 items) and trial reports against CONSORT 2025 (30 items) with open-science disclosures.
- `SCI-R148`: Enforce PRISMA-trAIce and the Cochrane-Campbell-JBI-CEE Joint AI Position Statement (`RAISE`) for LLM-assisted evidence synthesis.
- `SCI-R149`: Require mandatory human-in-the-loop (HITL) adjudication and full model/prompt logging; never delegate RoB 2 or inclusion decisions to autonomous LLMs.
- `SCI-R150`: Quarantine uncaught hallucinated citations, search-engine redirects, bare domain roots, and hijacked DOIs as integrity failures.
- `SCI-R151`: Use Double/Debiased Machine Learning (DML) with Neyman-orthogonal scores and $K$-fold cross-fitting for high-dimensional nuisance adjustment.
- `SCI-R152`: Validate Simulation-Based Inference (SBI) neural posteriors with Simulation-Based Calibration (SBC) before reporting credible intervals.
- `SCI-R153`: Conduct Multiverse and Specification-Curve Analysis across pre-specified, defensible analytical forks to expose fragility without multiverse p-hacking.
- `SCI-R154`: Enforce APA `JARS-Quant` / `JARS-Qual` reporting checklists and prioritize Stage-1 In-Principle Acceptance via `PCI Registered Reports`.
- `SCI-R155`: Separate source-bound observations from historical assertions in Factoid Prosopography, linking `IIIF 3.0`, `TEI P5`, and `CIDOC-CRM` (`ISO 21127:2023`).
- `SCI-R156`: Encode legislative and judicial corpora in OASIS LegalDocML (`Akoma Ntoso`) with point-in-time temporal URIs and verify reasoning on `LegalBench` tasks.
- `SCI-R157`: Screen AI research tools against EU AI Act Article 2(6) (pure scientific R&D exemption) versus Annex III high-risk psychometric/legal deployment bounds.
- `SCI-R158`: Ground Ukrainian diachronic, regional, and lexicographic claims in `HRAK` (`uacorpus.org`) and `ULIF NASU` (`lcorp.ulif.org.ua`).
- `SCI-R159`: Cross-check Ukrainian dissertations, monographs, and originality/overlap claims against `NRAT` (`nrat.ukrintei.ua`).
- `SCI-R160`: Reject secondary-only web summaries when canonical primary specifications, DOIs, or official statutory gazettes are available.
