---
type: Reference
title: Deep Research 2026 — Scientific Knowledge Management, Ontologies, and Methodological Standards
description: Multi-lens primary-source synthesis covering Frascati FORD, OpenAlex 4-tier taxonomy, FAIR/FDO, PRISMA/Cochrane/GRADE, Pearl Causal Hierarchy, COS TOP/Registered Reports, and formal/Ukrainian nomenclatures.
tags: [science, deep-research, ontology, fair, prisma, grade, causality, openalex, frascati, dstu-3966]
status: draft
generated: { by: "antigravity:sci-deep-research", at: "2026-12-15T14:00:00Z" }
verified: []
stale_after: "2027-06-15"
tqr_version: "2027.01.03"
---

# Deep Research 2026: Scientific Knowledge Management & Ontologies

## 1. Taxonomic & Scientometric Classification (Frascati FORD & OpenAlex)

### 1.1 OECD Frascati Manual (FORD)
Chapter 3 of the *OECD Frascati Manual 2015* defines the **Fields of Research and Development (FORD)** classification for categorizing R&D units and outputs by subject matter into **6 broad Level-1 fields**:
1. Natural Sciences
2. Engineering and Technology
3. Medical and Health Sciences
4. Agricultural and Veterinary Sciences
5. Social Sciences
6. Humanities and the Arts

Primary sources:
- [OECD Frascati Manual 2015 Overview](https://www.oecd.org/en/about/projects/frascati/frascati-2015-cover.html)
- [OECD Frascati Manual 2015 (DOI)](https://doi.org/10.1787/9789264239012-en)

### 1.2 OpenAlex 4-Tier Classification
Developed with CWTS Leiden University using citation-network clustering, LLM-assisted labeling, and ASJC alignment, OpenAlex structures scholarly works into a 4-tier hierarchy:
- **4 Domains** (`1` Life Sciences, `2` Social Sciences, `3` Physical Sciences, `4` Health Sciences): [OpenAlex Domains API](https://api.openalex.org/domains)
- **26 Fields** (e.g., `17` Computer Science, `27` Medicine): [OpenAlex Fields API](https://api.openalex.org/fields)
- **252 Subfields** (used for Field-Weighted Citation Impact normalization, e.g., `2718` Health Informatics): [OpenAlex Subfields API](https://api.openalex.org/subfields)
- **~4,516 Topics** (up to 3 topics assigned per work; highest-scoring is `primary_topic`): [OpenAlex Topics API](https://api.openalex.org/topics)

Primary sources:
- [OpenAlex Topics Entity Documentation](https://docs.openalex.org/api-entities/topics)
- [OpenAlex Sample Field Endpoint (CS)](https://api.openalex.org/fields/17)
- [OpenAlex Sample Subfield Endpoint](https://api.openalex.org/subfields/2718)
- [OpenAlex Sample Topic Endpoint](https://api.openalex.org/topics/T11636)
- [OpenAlex Works Domain Filter Example](https://api.openalex.org/works?filter=primary_topic.domain.id:1)
- [OpenAlex Works Topic Filter Example](https://api.openalex.org/works?filter=topics.id:T11636)
- [Priem et al. (2022) OpenAlex Preprint (DOI)](https://doi.org/10.48550/arXiv.2205.01833)

---

## 2. FAIR Principles, FAIR Digital Objects (FDO), and Provenance Graphs

### 2.1 FAIR Guiding Principles
Wilkinson et al. (2016) established the **FAIR** principles (**F**indable, **A**ccessible, **I**nteroperable, **R**eusable) to ensure machine-actionability of scientific data and metadata without prescribing a single implementation stack.
- [Wilkinson et al. (2016) Nature Scientific Data (DOI)](https://doi.org/10.1038/sdata.2016.18)
- [GO FAIR Principles Reference](https://www.go-fair.org/fair-principles/)
- [FDO Forum Specifications](https://fairdo.org/specifications/)

### 2.2 FAIR Digital Objects & Semantic Web Provenance
The **FDO Forum** operationalizes FAIR by defining a **FAIR Digital Object** as a bit sequence bound to a globally unique, persistent, resolvable identifier (PID) that resolves to a machine-actionable **FDO Record** referencing an **FDO Profile** and **FDO Type**. Interoperable packaging and provenance rely on:
- **W3C PROV-O** (OWL2 provenance ontology: `Entity`, `Activity`, `Agent`): [W3C PROV-O Recommendation](https://www.w3.org/TR/prov-o/)
- **RO-Crate** (JSON-LD + Schema.org research object packaging): [RO-Crate Specification](https://www.researchobject.org/ro-crate/)
- **W3C DCAT 3** (data catalog interoperability): [W3C DCAT 3 Specification](https://www.w3.org/TR/vocab-dcat-3/)
- **DCMI Terms** & **Schema.org Dataset**: [DCMI Metadata Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/) | [Schema.org Dataset](https://schema.org/Dataset)

---

## 3. Evidence Synthesis & Causal Inference

### 3.1 PRISMA 2020, Cochrane Handbook, and GRADE Certainty
- **PRISMA 2020** governs transparent reporting of systematic reviews and meta-analyses (27-item checklist and flow diagrams): [Page et al. (2021) BMJ (DOI)](https://doi.org/10.1136/bmj.n71) | [EQUATOR PRISMA Portal](https://www.equator-network.org/reporting-guidelines/prisma/)
- **Cochrane Handbook** defines methodological standards for intervention reviews, Risk of Bias assessment, and synthesis: [Cochrane Handbook](https://training.cochrane.org/handbook)
- **GRADE** rates certainty of evidence across four tiers (**High, Moderate, Low, Very Low**), downgrading for risk of bias, inconsistency, indirectness, imprecision, and publication bias, and upgrading observational evidence for large effects, dose-response gradients, or opposing residual confounding: [GRADE Handbook](https://gdt.gradepro.org/app/handbook/handbook.html)

### 3.2 Bradford Hill Viewpoints & Judea Pearl's Causal Hierarchy
- **Bradford Hill (1965)** articulated nine epidemiological viewpoints (strength, consistency, specificity, temporality, biological gradient, plausibility, coherence, experiment, analogy) for assessing causal claims from observational associations: [Hill (1965) Proc R Soc Med (DOI)](https://doi.org/10.1177/003591576505800503)
- **Judea Pearl's 3-Rung Causal Hierarchy** formalizes epistemic limits:
  1. **Rung 1 — Association (`P(y|x)`):** Passive observation and correlation.
  2. **Rung 2 — Intervention (`P(y|do(x))`):** Experimental manipulation and `do`-calculus on Directed Acyclic Graphs (DAGs).
  3. **Rung 3 — Counterfactuals (`P(y_x | x', y')`):** Retrospective individual-level structural counterfactuals.
  - [Pearl (2019) Commun. ACM (DOI)](https://doi.org/10.1145/3241036)

---

## 4. Open Science, Replication Safeguards, and Statistical Power

- **COS TOP Guidelines** provide 8 modular transparency standards (citation, data, analytic methods, research materials, design/analysis transparency, preregistration of studies, preregistration of analysis plans, replication) across 3 implementation levels: [COS TOP Guidelines](https://cos.io/initiatives/top-guidelines) | [Nosek et al. (2015) Science (DOI)](https://doi.org/10.1126/science.aab2374)
- **Registered Reports** split peer review into Stage 1 (pre-data-collection protocol review yielding In-Principle Acceptance) and Stage 2 (adherence verification), neutralizing *p*-hacking, HARKing, and publication bias: [COS Registered Reports](https://cos.io/initiatives/registered-reports)
- **Statistical Power & False-Positive Risk:** Underpowered designs depress Positive Predictive Value (PPV) and inflate observed effect sizes ("Winner's Curse"):
  - [Ioannidis (2005) PLOS Medicine (DOI)](https://doi.org/10.1371/journal.pmed.0020124)
  - [Button et al. (2013) Nature Reviews Neuroscience (DOI)](https://doi.org/10.1038/nrn3475)

---

## 5. Formal Nomenclatures & Ukrainian Scientific Terminology

### 5.1 International Discipline Nomenclatures
- **Chemistry:** [IUPAC Gold Book Terms](https://goldbook.iupac.org/terms)
- **Zoology:** [ICZN International Code of Zoological Nomenclature](https://www.iczn.org/the-code)
- **Algae, Fungi, and Plants:** [IAPT International Code of Nomenclature (ICN)](https://www.iapt-taxon.org/nomen)
- **Human Genetics:** [HUGO HGNC Gene Nomenclature Guidelines](https://www.genenames.org/about/guidelines)

### 5.2 Ukrainian Scientific Terminology & Orthography
- **DSTU 3966:2009** (*Terminolohichna robota. Zasady i pravyla rozroblennya standartiv na terminy ta vyznachennya ponyat*) governs Ukrainian term formation, avoidance of synonymy/calques, and alignment with international standards: [DSTU 3966:2009 Catalog Entry](https://online.budstandart.com/ua/catalog/doc-item?id=51805)
- **Natsionalna komisiya zi standartiv derzhavnoyi movy** & **NAN Ukrayiny** oversee the state language standard (*Ukrayinskyy orthography*, 2019/2026 codification): [National Commission Exam Portal](https://exam.mova.gov.ua/)
