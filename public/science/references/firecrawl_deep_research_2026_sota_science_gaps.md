---
type: Reference
title: "Deep Research: 2025-2026 State-of-the-Art Scientific Research Gaps for domain:science"
description: "Exhaustive multi-angle synthesis of 2025-2026 SOTA practices across AI4Science, FAIR4RS, RO-Crate 1.2, Croissant 1.0, CONSORT/SPIRIT 2025, PRISMA-trAIce, DML/SBI/Multiverse, CIDOC-CRM, Akoma Ntoso, EU AI Act Art. 2(6), and Ukrainian open corpora."
tags: [science, deep-research, sota-2026, ai4science, fair4rs, ro-crate, consort-2025, prisma-traice, multiverse, cidoc-crm, akoma-ntoso, uacorpus]
status: draft
generated: { by: "agent:sci-sota-webgap", at: "2026-12-15T15:35:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: references
x-tqr-version: "2027.01.03"
---

# Deep Research: 2025-2026 State-of-the-Art Scientific Research Gaps for `domain:science`

## Executive Summary

An audit of `domains/science/` (`v1.0.0`, 140 rules across `SRB-01..SRB-07`, 6 L3 standards, 3 specialized methodologies, 5 runbooks, 3 playbooks, 11 subsystems, and `scripts/science_knowledge_engine.py`) reveals high rigor on classical epistemology (Popper, Pearl `do(X)`, `PRISMA 2020`, `COSMIN`, `DSTU 3966:2009`, `orthography 2026`), but systematic gaps across 2025–2026 state-of-the-art (SOTA) standards and tooling:

1. **AI4Science & Reproducible Packaging:** `domains/science/` lacks operational specs for multi-agent AI Co-Scientist hypothesis tournaments/falsification loops, **FAIR4RS** (FAIR for Research Software) actionable compliance, **RO-Crate 1.2** (June 2025) profile/detached crates and FAIR Signposting, **MLCommons Croissant 1.0** 4-layer ML dataset metadata, **DataCite Schema 4.6** (`Award`, `Project`, `RRID`, `CSTR`, `IsTranslationOf`), and **ORCID/ROR PID Graph** disambiguation.
2. **Clinical, Experimental, Causal & Psychometric SOTA:** The domain references legacy `CONSORT` without **CONSORT 2025** (30-item) and **SPIRIT 2025** (34-item) harmonized open-science guidelines, omits **PRISMA-trAIce** (Dec 2025) and the **Cochrane-Campbell-JBI-CEE Joint AI Position Statement** (RAISE alignment) for LLM-assisted evidence synthesis, and lacks **Double/Debiased Machine Learning (DML)**, **Simulation-Based Inference (SBI)**, **Multiverse & Specification-Curve Analysis**, **APA JARS-Quant/Qual**, and **Peer Community In (PCI) Registered Reports**.
3. **Digital Humanities, Legal AI & Ukrainian Open Infrastructure:** The domain lacks **CIDOC-CRM (ISO 21127:2023)**, **Factoid Prosopography**, **TEI P5**, **IIIF Presentation API 3.0**, **OASIS LegalDocML (Akoma Ntoso)**, **LegalBench**, **EU AI Act Article 2(6)** scientific research exemption vs. **Annex III** high-risk boundaries, and explicit integration with Ukrainian open corpora (**HRAK / GRAC** `uacorpus.org`, **ULIF NASU** `lcorp.ulif.org.ua`, and **NRAT** `nrat.ukrintei.ua`).

## Key Findings

- **AI Co-Scientist Architectures Require Adversarial Falsification & Elo Tournaments:** Google's AI Co-Scientist (2025–2026) scales test-time compute via specialized Generation, Reflection (falsification), Proximity, Ranking (Elo tournament), Evolution, and Meta-Review agents, achieving experimental validation in drug repurposing and antimicrobial resistance. However, without strict grounding, agentic pipelines suffer *corrosive hallucinations*, *citation laundering*, and *AI-writing-for-AI-reviewing* loops.
- **FAIR4RS + RO-Crate 1.2 + Croissant 1.0 + DataCite 4.6 Form the 2026 Provenance Stack:** RO-Crate 1.2 (released June 4, 2025) formalizes Profile Crates, Detached Crates, and FAIR Signposting; MLCommons Croissant 1.0 standardizes ML dataset metadata (`cr:FileObject`, `cr:FileSet`, `cr:RecordSet`, `cr:Field`); DataCite Schema 4.6 introduces `Award`, `Project`, `RRID`, `CSTR`, `IsTranslationOf`, and `Coverage` to link ORCID and ROR into the global PID Graph.
- **CONSORT 2025 & SPIRIT 2025 Harmonize Protocol-to-Publication Open Science:** Published simultaneously in *The BMJ* and *JAMA* (April 2025), CONSORT 2025 (30 items) and SPIRIT 2025 (34 items) mandate open-science data/code sharing, alignment with RoB 2, and consistent protocol-to-report terminology.
- **LLM Evidence Synthesis Demands Zero-Trust Citation Firewalls:** Empirical studies estimate ~150,000 hallucinated citations in 2025 preprints/literature and 14%–68%+ hallucination rates in scholarly LLM tasks. Both the **Cochrane-Campbell-JBI-CEE Joint AI Position Statement** and **PRISMA-trAIce** (Dec 2025) mandate human-in-the-loop (HITL) adjudication, model/prompt disclosure, and primary PID verification.
- **DML, SBI, and Multiverse Analysis Close Causal & Researcher-Degree-of-Freedom Gaps:** Chernozhukov's Double/Debiased Machine Learning (Neyman-orthogonal scores + cross-fitting) prevents regularization bias in high-dimensional confounding; Simulation-Based Inference (SBI) enables likelihood-free posterior estimation; Multiverse & Specification-Curve Analysis expose fragility across analytical choices; **PCI Registered Reports** enforce pre-study In-Principle Acceptance (IPA) aligned with **APA JARS-Quant/Qual**.
- **GLAM, Legal Informatics, and UA Open Corpora Anchor Humanities & Law:** **ISO 21127:2023 (CIDOC-CRM)** + **Factoid Prosopography** + **TEI P5** + **IIIF Presentation API 3.0** separate source observations from historical assertions. **Akoma Ntoso (LegalDocML)** + **LegalBench** structure statutory reasoning, while **EU AI Act Art. 2(6)** carves out pure scientific R&D only when systems are not placed on the market as **Annex III** high-risk psychometric/legal tools. In Ukraine, **HRAK** (>1.7B tokens), **ULIF NASU**, and **NRAT** provide open corpus and academic text verification anchors.

## Detailed Analysis

### 1. AI4Science, FAIR4RS, RO-Crate 1.2, Croissant 1.0 & PID Graphs
- **Multi-Agent Scientific Discovery:** Agentic hypothesis pipelines must separate **Generator** (literature synthesis + hypothesis drafting) from **Critic/Falsifier** (Popperian refutation, semantic entropy checks, FMEA error-propagation mapping) and **Tournament Ranker** (pairwise Elo adjudication).
- **FAIR4RS (RDA / FORCE11 / ReSA):** Raw GitHub repositories fail FAIR4RS compliance. Actionable 2025–2026 guidelines require persistent software DOIs (e.g., Zenodo/Software Heritage SWHID), machine-readable `CITATION.cff` / `codemeta.json`, explicit SPDX licenses, and pinned dependency environments.
- **RO-Crate 1.2 & Croissant 1.0:** Research bundles must package `ro-crate-metadata.json` declaring RO-Crate 1.2 profiles and FAIR Signposting headers, while ML training/evaluation datasets must expose `mlcommons.org/croissant/1.0` JSON-LD descriptors (`FileObject`, `FileSet`, `RecordSet`, `Field`) with SHA-256 checksums.
- **DataCite 4.6 & ORCID/ROR PID Graph:** Every research artifact must bind researchers (`ORCID iD`), institutions (`ROR ID`), grants/projects (`Award`/`Project`), and biological/experimental resources (`RRID`) into a machine-queryable PID Graph.

### 2. Clinical, Experimental, Causal & Psychometric SOTA (2025–2026)
- **CONSORT 2025 & SPIRIT 2025:** Trials and protocols must be audited against the harmonized 34-item SPIRIT 2025 protocol checklist and 30-item CONSORT 2025 reporting checklist, enforcing explicit data-sharing plans, harms reporting, and RoB 2 alignment.
- **PRISMA-trAIce & Joint AI Position Statement:** Any systematic review using LLMs for screening, extraction, or synthesis must comply with RAISE principles and PRISMA-trAIce: exact model version/date, prompt templates, HITL verification logs, and zero-trust Crossref/PubMed/OpenAlex DOI resolution.
- **DML, SBI & Multiverse Analysis:** High-dimensional observational causal inference requires Neyman-orthogonal scores with $K$-fold cross-fitting (DML) to preserve $\sqrt{N}$ asymptotics. Intractable simulators require Simulation-Based Inference (neural posterior/likelihood-ratio estimation) with simulation-based calibration (SBC). Empirical claims must report a **Multiverse / Specification Curve** across defensible analytical forks.
- **APA JARS & PCI Registered Reports:** Quantitative/qualitative manuscripts must satisfy JARS-Quant/JARS-Qual checklists, and confirmatory studies should target Stage-1 peer review (`In-Principle Acceptance`) via PCI Registered Reports.

### 3. Digital Humanities, Legal AI & Ukrainian Open Science Infrastructure
- **GLAM & Prosopography Stack:** Historical/archival pipelines link **IIIF Presentation API 3.0** canvases (high-res manuscripts + W3C Web Annotations) to **TEI P5** XML transcriptions, **Factoid Prosopography** source-bound assertions, and **CIDOC-CRM (ISO 21127:2023)** event-centric knowledge graphs.
- **Legal Informatics & EU AI Act Bounds:** Legislative texts (including EU regulations via AKN4EU) are modeled in **OASIS LegalDocML (Akoma Ntoso)** for temporal point-in-time versioning, evaluated via **LegalBench** statutory reasoning tasks, and screened against **EU AI Act Regulation (EU) 2024/1689**: Article 2(6) exempts sole-purpose scientific R&D, but commercialized or clinical/educational/legal psychometric deployments trigger **Annex III** high-risk obligations.
- **Ukrainian Open Science Corpora:** Linguistic, historiographical, and academic originality audits must integrate **HRAK** (`uacorpus.org`, >1.7B tokens, 1816–present), **ULIF NASU** (`lcorp.ulif.org.ua`, normative lexicography/inflection), and **NRAT** (`nrat.ukrintei.ua`, national dissertation/academic text repository).

## Contrarian Views And Risks

- **Corrosive Hallucinations & Citation Laundering:** LLM-generated hypotheses and reviews frequently exhibit *compound failure modes*—real author names paired with fabricated titles and hijacked DOIs. Automated citation checkers (*CheckIfExist*, *RefChecker*) suffer coverage gaps and metadata parsing failures, making unsupervised automation unsafe.
- **AI-Writing-for-AI-Reviewing Homogenization:** When both authors and reviewers use LLMs, stylistic plausibility crowds out epistemic validity, amplifying dominant-author bias and flooding preprint servers with derivative papers.
- **DML & Multiverse Pitfalls:** Naive DML fails if overlap (positivity) is violated or if ML nuisance learners overfit without cross-fitting. Conversely, poorly bounded Multiverse Analyses can become *multiverse p-hacking* if implausible specifications are included to dilute or inflate robustness.
- **EU AI Act Art. 2(6) Boundary Ambiguity:** Dual-use academic prototypes (e.g., psychometric screening or legal-triage models) risk losing the Art. 2(6) research exemption the moment they are deployed in real-world institutional settings or placed on the market under Annex III.

## Open Questions

1. How should `domain:science` weight automated semantic-entropy scores against human `author != verifier` sign-off in multi-agent hypothesis tournaments?
2. Which deterministic validator (`mlcroissant` CLI vs. `ro-crate-py`) should be pinned as the canonical Stage-0 gate in `science_knowledge_engine.py`?
3. What threshold of specification-curve support (e.g., >= 80% median-consistent specifications) should trigger `INCONCLUSIVE` vs. `VERIFIED` status?

## Sources

1. [Google Research — Accelerating scientific breakthroughs with an AI co-scientist (2025)](https://research.google/blog/accelerating-scientific-breakthroughs-with-an-ai-co-scientist/) — Primary overview of Google's multi-agent AI Co-Scientist architecture (Generation, Reflection, Ranking Elo tournament, Evolution).
2. [Google Blog — Gemini for Science at Google I/O 2026](https://blog.google/innovation-and-ai/technology/research/gemini-for-science-io-2026/) — Institutional adoption and 2026 expansion of AI Co-Scientist workflows.
3. [arXiv:2502.18864 — Towards an AI co-scientist (2025)](https://arxiv.org/html/2502.18864v1) — Technical paper detailing test-time scaling, Elo tournaments, and biomedical validation.
4. [arXiv:2504.08526 — Evaluating Scientific Hallucinations and Tool-Use Failures in AI Scientists (2025)](https://arxiv.org/html/2504.08526v1) — Contrarian analysis of corrosive hallucinations and out-of-distribution tool failures.
5. [FORCE11 — FAIR for Research Software (FAIR4RS) Working Group](https://force11.org/group/fair-4-research-software-fair4rs-working-group-2/) — Governance and community maintenance of FAIR4RS principles.
6. [Zenodo — Introducing the FAIR Principles for Research Software (FAIR4RS v1.0)](https://zenodo.org/records/6623556) — Canonical published FAIR4RS 1.0 specification record.
7. [Research Software Alliance (ReSA) — Actionable Guidelines for FAIR Research Software Task Force (2025-2026)](https://www.researchsoft.org/tf-actionable-fair4rs/) — 2025–2026 operationalization of abstract FAIR4RS principles into concrete compliance steps.
8. [RO-Crate 1.2 Specification (June 2025)](https://www.researchobject.org/ro-crate/specification/1.2/) — Normative specification for RO-Crate 1.2 (Profile Crates, Detached Crates, FAIR Signposting).
9. [Galaxy Project — RO-Crate 1.2 Release Announcement (2025-06-04)](https://galaxyproject.org/news/2025-06-04-ro-crate-1.2-release/) — Summary of backwards compatibility and EuroScienceGateway/FAIR-EASE adoption.
10. [MLCommons — Croissant Working Group](https://mlcommons.org/working-groups/data/croissant/) — Official MLCommons Croissant 1.0 dataset metadata standard hub.
11. [NeurIPS 2024 Datasets & Benchmarks — Croissant: A Metadata Format for ML-Ready Datasets](https://proceedings.neurips.cc/paper_files/paper/2024/file/9547b09b722f2948ff3ddb5d86002bc0-Paper-Datasets_and_Benchmarks_Track.pdf) — Peer-reviewed specification of the 4-layer Croissant architecture.
12. [GitHub — MLCommons Croissant Reference Library (`mlcroissant`)](https://github.com/mlcommons/croissant) — Official validator and Python tooling for Croissant 1.0 JSON-LD descriptors.
13. [DataCite Schema — Official Versions Registry](https://schema.datacite.org/versions.html) — Normative index of DataCite Metadata Schema versions (4.6 and 4.7).
14. [DataCite Blog — Announcing DataCite Metadata Schema 4.6](https://datacite.org/blog/announcing-datacite-metadata-schema-4-6/) — Official release announcement introducing `Award`, `Project`, `RRID`, `CSTR`, and `IsTranslationOf`.
15. [DataCite Metadata Schema 4.6 Documentation — Version Update Notes](https://datacite-metadata-schema.readthedocs.io/en/4.6/introduction/version-update) — Detailed schema changelog including `Coverage` dateType and `Translator` contributorType.
16. [ORCID — Public API Documentation & Services](https://info.orcid.org/what-is-orcid/services/public-api/) — Official ORCID persistent researcher identifier integration documentation.
17. [ROR Documentation — ORCID & PID Graph Interoperability](https://ror.readme.io/docs/orcid) — Official Research Organization Registry guide for linking ROR IDs with ORCID and DOIs.
18. [The BMJ — CONSORT 2025 Statement: Updated Guideline for Reporting Randomised Trials (2025)](https://www.bmj.com/content/389/bmj-2024-081123) — Canonical 30-item CONSORT 2025 reporting standard.
19. [The BMJ — SPIRIT 2025 Statement: Updated Guideline for Protocols of Randomised Trials (2025)](https://www.bmj.com/content/389/bmj-2024-081477) — Canonical 34-item SPIRIT 2025 clinical trial protocol standard.
20. [CONSORT-SPIRIT — Published 2025 Statements Hub](https://www.consort-spirit.org/published-statements) — Harmonized CONSORT 2025 and SPIRIT 2025 resources and checklists.
21. [Cochrane — Setting Standards for Responsible AI Use in Evidence Synthesis (Joint Position Statement)](https://www.cochrane.org/about-us/news/setting-standards-responsible-ai-use-evidence-synthesis) — Joint Cochrane, Campbell, JBI, and CEE AI position statement aligned with RAISE.
22. [JMIR AI — PRISMA-trAIce: Transparent Reporting of Artificial Intelligence in Comprehensive Evidence-Synthesis (Dec 2025)](https://ai.jmir.org/2025/1/e80247) — Discipline-agnostic PRISMA extension for AI-assisted systematic reviews.
23. [arXiv:2602.05930 — Compound Failure Modes of Hallucinated Citations in Academic Literature (2026)](https://arxiv.org/html/2602.05930v1) — Empirical evidence on phantom references, hijacked DOIs, and conference peer-review leakage.
24. [PubMed — Hallucinated Citations as Research Misconduct in Evidence Synthesis (2026)](https://pubmed.ncbi.nlm.nih.gov/41833014/) — Ethical and legal analysis classifying unverified LLM citations as data fabrication.
25. [arXiv:2504.08324 — Ahrens, Chernozhukov, Hansen et al.: Double/Debiased Machine Learning Overview (2025)](https://arxiv.org/abs/2504.08324) — Authoritative guide to Neyman-orthogonal moments and cross-fitting in DML.
26. [Columbia Statistical Modeling — Specification Curve Analysis and the Multiverse](https://statmodeling.stat.columbia.edu/2024/11/12/specification-curve-analysis-and-the-multiverse/) — Methodological critique of multiverse analysis and specification-curve safeguards.
27. [APA Style — Journal Article Reporting Standards (JARS-Quant & JARS-Qual)](https://apastyle.apa.org/jars) — Official APA reporting standards for quantitative, qualitative, and mixed-methods research.
28. [FORRT — Peer Community In (PCI) Registered Reports Glossary & Workflow](https://forrt.org/glossary/english/pci_registered_reports/) — Overview of pre-study Stage-1 peer review and In-Principle Acceptance (IPA).
29. [Peer Community Journal — Author Instructions & PCI Integration](https://peercommunityjournal.org/page/instructions/) — Operational submission and open-science requirements for PCI-recommended articles.
30. [CIDOC-CRM — ISO 21127:2023 Release Announcement](https://cidoc-crm.org/Event/iso-211272023-has-been-released) — Official 3rd edition ISO standard for cultural heritage and historical event ontologies.
31. [IIIF — Presentation API 3.0 Specification](https://iiif.io/api/presentation/3.0/) — JSON-LD 1.1 and W3C Web Annotation standard for digitized manuscripts and archival canvases.
32. [TEI Consortium — TEI P5 Guidelines for Electronic Text Encoding and Interchange](https://tei-c.org/release/doc/tei-p5-doc/en/Guidelines.pdf) — Canonical XML standard for scholarly digital editions and prosopographical markup.
33. [OASIS Open — LegalDocML (Akoma Ntoso) v1.0 Standard](https://www.oasis-open.org/standard/akn-v1-0/) — Official XML standard for legislative, parliamentary, and judicial documents.
34. [arXiv:2510.01474 — Statutory Interpretation and LegalBench Compliance Evaluation (2025)](https://arxiv.org/html/2510.01474v3) — Empirical evaluation of LLM statutory reasoning and legal benchmark limits.
35. [Timelex — Research Exclusions under the EU AI Act (Article 2(6) vs. Annex III)](https://www.timelex.eu/en/blog/research-exclusions-ai-act-fitness-check) — Legal analysis of scientific R&D exemptions versus commercial/high-risk deployment boundaries.
36. [GRAC — General Regionally Annotated Corpus of Ukrainian (uacorpus.org)](https://uacorpus.org/en) — Open Ukrainian reference corpus (>1.7B tokens, 1816–present) with morphological and regional annotation.
37. [ULIF NASU — Linguistic Portal & Dictionaries of Ukraine Online](https://lcorp.ulif.org.ua/dictua/header-link.aspx?to=about) — National Academy of Sciences of Ukraine normative lexicographic and inflectional database.
38. [NRAT — National Repository of Academic Texts (Ukraine)](https://nrat.ukrintei.ua/login/) — State academic text, dissertation, and plagiarism-verification repository managed by UkrINTEI.

## Rerun Inputs

- `workflow: firecrawl-deep-research`
- `depth: exhaustive`
- `scope: domains/science (2025-2026 SOTA gaps)`
- `min_queries: 12`
- `min_canonical_urls: 30`
- `date_utc: 2026-12-15`
