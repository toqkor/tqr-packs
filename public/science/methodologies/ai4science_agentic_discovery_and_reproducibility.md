---
type: Reference
title: "AI4Science Agentic Discovery & Reproducibility Methodology"
description: "100% English methodology for multi-agent AI Co-Scientist hypothesis tournaments, semantic entropy checks, FAIR4RS software compliance, RO-Crate 1.2, Croissant 1.0, DataCite 4.6, and Multiverse/DML/SBI rigor."
tags: [science, methodology, ai4science, fair4rs, ro-crate, croissant, datacite, multiverse, dml, sbi]
status: draft
generated: { by: "agent:sci-sota-webgap", at: "2026-12-15T15:45:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: methodologies
x-tqr-version: "2027.01.03"
---

# AI4Science Agentic Discovery & Reproducibility Methodology

## 1. Multi-Agent Co-Scientist Architecture
Autonomous or semi-autonomous scientific discovery systems MUST separate generative exploration from adversarial refutation and ranking:

1. **Generation Agent:** Proposes falsifiable hypotheses grounded in verified primary literature and explicit causal mechanisms.
2. **Reflection / Falsification Agent (`Generator != Critic`):** Attempts Popperian refutation, checks physical/chemical/statistical plausibility, and screens for *corrosive hallucinations* (substantive errors that corrupt downstream experiments).
3. **Proximity & Diversity Agent:** Clusters candidate hypotheses to prevent mode collapse into narrow local optima.
4. **Tournament Ranking Agent:** Runs pairwise simulated scientific debates scored via Elo ratings; test-time compute scales through iterative tournament rounds.
5. **Evolution & Meta-Review Agents:** Mutate surviving hypotheses and synthesize failure modes via Failure Mode and Effects Analysis (FMEA) before any physical or clinical execution.

## 2. Hallucination Firewalls & Semantic Uncertainty
- **Semantic Entropy Tracking:** Sample multiple independent reasoning trajectories; when semantic variance across equivalent formulations spikes, classify the hypothesis as `INCONCLUSIVE` rather than confident.
- **Zero-Trust Citation Resolution:** Every DOI, PubMed ID, arXiv ID, ORCID, and ROR reference MUST resolve against authoritative registries (Crossref, OpenAlex, PubMed, ROR API). Unresolved references or hijacked DOIs are `QUARANTINED`.
- **PRISMA-trAIce & RAISE Compliance:** In evidence synthesis, LLMs may assist screening or extraction only under mandatory human-in-the-loop (HITL) adjudication, with full disclosure of model ID, prompt templates, and human-AI agreement metrics.

## 3. FAIR4RS, RO-Crate 1.2, Croissant 1.0 & PID Graphs
- **FAIR4RS (Research Software):** Raw source repositories are insufficient. Release software with a persistent Zenodo DOI or Software Heritage `SWHID`, `CITATION.cff` / `codemeta.json`, SPDX license, and deterministic dependency lockfiles.
- **RO-Crate 1.2 Packaging:** Bundle computational experiments in `ro-crate-metadata.json` (JSON-LD) declaring Profile Crates, Detached Crates (for API-served objects), Inter-Crate references, and FAIR Signposting headers.
- **MLCommons Croissant 1.0:** Publish ML datasets with `dct:conformsTo: "http://mlcommons.org/croissant/1.0"`, mapping `cr:FileObject` (with `sha256`), `cr:FileSet`, `cr:RecordSet`, `cr:Field`, and explicit train/validation/test splits.
- **DataCite 4.6 & ORCID/ROR:** Link outputs to researcher `ORCID iD`, institutional `ROR ID`, funding `Award`/`Project` DOIs, and experimental `RRID`/`CSTR` identifiers.

## 4. Causal, Simulation & Multiverse Robustness
- **Double/Debiased Machine Learning (DML):** Estimate causal target parameters under high-dimensional confounding using Neyman-orthogonal score functions and $K$-fold cross-fitting to eliminate regularization bias.
- **Simulation-Based Inference (SBI):** When likelihoods are intractable, validate neural posterior or likelihood-ratio estimators via Simulation-Based Calibration (SBC) before reporting credible intervals.
- **Multiverse & Specification-Curve Analysis:** Evaluate analytical fragility across all pre-specified, defensible, non-redundant model specifications; report median effect, IQR, and share of specifications supporting the hypothesis.

## 5. Regulatory & Pre-Registration Bounds
- **CONSORT 2025 & SPIRIT 2025:** Harmonize trial protocols (34 items) and trial reports (30 items) with open-science data/code sharing and `RoB 2` alignment.
- **PCI Registered Reports & APA JARS:** Target Stage-1 In-Principle Acceptance (`IPA`) prior to data collection and adhere to `JARS-Quant` / `JARS-Qual` reporting tables.
- **EU AI Act Article 2(6) vs. Annex III:** Pure scientific R&D systems qualify for the Article 2(6) exemption only while excluded from commercial placement or real-world Annex III high-risk psychometric/legal deployment.
