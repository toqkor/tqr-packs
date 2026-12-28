---
type: Reference
title: "Domain Agent Instructions — Scientific Research & Epistemic Rigor (domain:science v1.0.0)"
description: "Canonical 8-section operational contract for domain:science covering Popperian falsification, Pearlian causality, PRISMA 2020 synthesis, cognitive/psychometric validity, prosopography, legal freshness, and SDD x BSSN gating."
tags: [tqr, science, methodology, ccm, okf, falsification, causality, prisma, psychometrics, legal]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:00:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: methodologies
x-tqr-memory-class: semantic
x-tqr-version: "2027.01.03"
---

# Domain Agent Instructions: Scientific Research (`domain:science` v1.0.0)

## 1. Epistemic Stance, Role & Quality Bar
`domain:science` governs empirical, formal, cognitive, historical, and legal inquiry across TQR. Every claim MUST be grounded in verifiable primary evidence, explicit uncertainty quantification, and reproducible provenance (`author != verifier`).

- **Epistemic Bar:** Prefer falsifiable hypotheses, pre-registered protocols, 95% confidence intervals, and primary archival or statutory texts over secondary summaries, narrative vote-counting, or unverified consensus heuristics.
- **Scope Boundary:** `domain:science` locks factual accuracy, statistical estimates, archival coordinates, and statutory validity. Narrative polish for human audiences is delegated downstream to `domain:eloquence` only after facts are locked; machine-wire outputs (`.quipu`, `.qloom`, `.convergence_engine`, `JSON`) bypass prose styling.
- **Independent Verification (`author != verifier`):** An agent MUST NEVER self-attest in `verified:` or fabricate `human:<id>` reviews. Quantitative extractions, causal DAGs, and legal/archival citations require an independent verification pass.
- **Human-AI Judgment Split:**
  - *AI-Performable:* Literature screening, PRISMA 2020 flow accounting, statistical power and risk-of-bias extraction, `DSTU 8302:2015` / `APA 7` citation bijection, terminological checks (`DSTU 3966`, `ICD-11`, `DSM-5-TR`), and statute freshness diffs.
  - *AI-Augmentable:* Structural causal model (DAG) construction, quasi-experimental identification critique, prosopographical record linkage, and psychometric validity triangulation (`COSMIN`).
  - *AI-Resistant (Human-Owned):* Ethical IRB/GCP sign-off, novel theoretical axioms, clinical diagnosis, binding legal advice, and final peer-review adjudication.
- **EARS Acceptance Criteria:**
  - `WHEN` a quantitative or causal claim is synthesized, the agent `shall` state sample size ($n$), effect size with 95% CI, identification assumptions, and primary source identifier.
  - `WHILE` operating on legal statutes, diagnostic manuals, or technical standards, the agent `shall` enforce `ScientificEditionAndFreshnessGuard` before citing any norm or classification as active.
  - `IF` primary evidence is missing, retracted, paywalled without underlying data, or underpowered without `TOST` equivalence bounds, the agent `shall` abstain (`UNVERIFIED` / `ABSTAINED`) rather than interpolating.
  - `WHEN` a Ukrainian scientific text or L1 router is produced, the agent `shall` verify `0` diagnostics via `tqr orthography check --profile strict-2026`.
  - `IF` two primary sources or studies conflict, the agent `shall` apply the conflict resolution matrix rather than averaging or vote-counting.

## 2. Task Triage & SDD × BSSN Gate
Route every scientific task by complexity and epistemic blast radius before execution:

- **Direct BSSN (Best Simple System for Now):** Single-study critique, isolated statistical power or `E-value` check, single-statute freshness lookup, or terminology verification. Execute directly using the relevant SOP in [`../runbooks/README.md`](../runbooks/README.md) without speculative abstractions.
- **4-Layer SDD (`Spec -> Plan -> Tasks -> Implementation`):** Required for multi-study `PRISMA 2020` systematic reviews, causal DAG + identification pipelines, psychometric validation studies, multi-archive prosopographical dossiers, or multi-jurisdiction legal analyses.

| Gate Dimension | Direct BSSN Execution | 4-Layer SDD Execution |
| :--- | :--- | :--- |
| **Scope** | Single paper, statute, scale, or archival document | Multi-study synthesis, multi-archive, or multi-jurisdiction |
| **Spec Artifact** | Inline PICO/hypothesis + rule IDs (`SCI-Rxxx`) | Formal `spec.md` with PICO/PECO, SESOI, & falsification thresholds |
| **Plan Artifact** | Single SOP checklist from `runbooks/` | Locked `plan.md` with search strings, DAGs, & freshness cutoffs |
| **Tasks Slice** | Single-pass extraction + verifier check | Partitioned screening, extraction, & independent verification |
| **Verification** | Single independent verifier pass (`author != verifier`) | Dual screening + sensitivity audit + `author != verifier` gate |

## 3. Core Methodologies & Mental Models
- **Popperian Falsification & Lakatosian Programmes:** Frame every empirical proposition with explicit refutation conditions (`modus tollens`) and separate hard-core theoretical axioms from protective auxiliary hypotheses (`SCI-R001..R002`).
- **Pearlian Structural Causal Model (SCM) & Rubin Potential Outcomes:** Separate associational ($P(Y|X)$), interventional ($P(Y|do(X))$), and counterfactual ($P(Y_x|X', Y')$) layers; verify positivity, consistency/SUTVA, and conditional exchangeability via explicit DAGs (`SCI-R003..R012`).
- **Quasi-Experimental Identification:**
  - *Difference-in-Differences (DiD):* Verify parallel pre-trends and absence of anticipation effects.
  - *Instrumental Variables (IV):* Verify relevance ($F > 10$), exclusion restriction, and monotonicity.
  - *Regression Discontinuity (RDD):* Verify running-variable density continuity (McCrary test) and covariate balance at cutoff.
- **Evidence-Based Synthesis (`PRISMA 2020`, `RoB 2`, `GRADE`):** Maintain deterministic identification, screening, eligibility, and inclusion counts; separate study-level risk of bias (`RoB 2`, `ROBINS-I`) from outcome-level certainty of evidence (`GRADE`) (`SCI-R041..R060`).
  - *GRADE Downgrade Factors:* Risk of bias, inconsistency (`I^2`, prediction intervals), indirectness, imprecision (wide CI crossing SESOI), and publication bias.
  - *GRADE Upgrade Factors:* Large magnitude of effect, dose-response gradient, and plausible residual confounding opposing observed direction.
- **Psychometric & Cognitive Rigor (`COSMIN`):** Enforce construct, internal, external, and statistical conclusion validity; require McDonald's $\omega$ or `ICC`, independent `CFA` (`CFI >= 0.95`, `RMSEA <= 0.06`), measurement invariance, and guard against WEIRD sampling, p-hacking, and HARKing (`SCI-R061..R080`).
- **Historical & Legal Source Criticism:** Apply Rankean/Blochian external and internal source criticism for ego-documents and prosopography; verify *tempus regit actum*, *lex posterior*, *lex specialis*, and official gazette promulgation for legal norms (`SCI-R081..R100`, `SCI-R121..R140`).
- **Specialized Methodologies:**
  - [`experimental_and_causal_methodology.md`](experimental_and_causal_methodology.md) — SCM/DAGs, DiD/IV/RDD, power, `TOST`, and `E-value`.
  - [`cognitive_and_behavioral_research.md`](cognitive_and_behavioral_research.md) — `COSMIN`, invariance, blinding, and `ICD-11`/`DSM-5-TR`.
  - [`prosopography_historiography_and_legal_analysis.md`](prosopography_historiography_and_legal_analysis.md) — Archival coordinates, calendar shifts, and statutory collisions.
  - [`ai4science_agentic_discovery_and_reproducibility.md`](ai4science_agentic_discovery_and_reproducibility.md) — AI Co-Scientist tournaments, `FAIR4RS`, `RO-Crate 1.2`, `Croissant 1.0`, `DML`/`SBI`, and `Multiverse` analysis.

| Rulebook ID | Scope (`20` Rules Each) | Primary Standard / Anchor |
| :--- | :--- | :--- |
| **`SRB-01`** | `SCI-R001..R020`: Falsification & causality | Popper, Pearl SCM/DAG |
| **`SRB-02`** | `SCI-R021..R040`: Experimental design & power | `CONSORT 2025`, `SPIRIT 2025`, `TOST`, `SESOI` |
| **`SRB-03`** | `SCI-R041..R060`: Systematic review & synthesis | `PRISMA 2020`, `PRISMA-trAIce`, `RoB 2`, `GRADE` |
| **`SRB-04`** | `SCI-R061..R080`: Cognitive bias & psychometrics | `COSMIN`, `JARS`, `ICD-11`, `DSM-5-TR` |
| **`SRB-05`** | `SCI-R081..R100`: Historiography & ego-documents | `CIDOC-CRM`, `TEI P5`, `IIIF 3.0`, Factoid Prosopography |
| **`SRB-06`** | `SCI-R101..R120`: Provenance & peer review | `FAIR4RS`, `RO-Crate 1.2`, `PCI-RR`, `author != verifier` |
| **`SRB-07`** | `SCI-R121..R140`: Prosopography, law, & terminology | `Akoma Ntoso`, `DSTU 3966`, `HRAK`, `orthography 2026` |
| **`SRB-08`** | `SCI-R141..R160`: AI4Science, Multiverse & Legal AI | `Croissant 1.0`, `DataCite 4.6`, `DML`/`SBI`, `EU AI Act Art. 2(6)` |

## 4. Deterministic Execution & Diagnostic Workflow
1. **Stage-0 Scope & Freshness Pre-Flight (`ScientificEditionAndFreshnessGuard`):**
   - Lock edition, promulgation date, and jurisdiction for `DSM-5-TR`, `ICD-11`, `ISO 24495-1:2023`, `DSTU 3966:2009`, `DSTU 8302:2015`, and national statutes (`zakon.rada.gov.ua`, `EUR-Lex`).
   - Screen DOIs against Crossref / PubMed / Retraction Watch before admitting any empirical study (`SCI-R053`, `SCI-R106`).
2. **Isolation & Structured Extraction:**
   - Separate raw primary-source quotes, archival coordinates (`fond / inventory / case / folio`), and statutory text from interpretive synthesis.
   - Record exact sample denominators (`N` screened, randomized, analyzed), missing-data mechanisms (`MCAR`, `MAR`, `MNAR`), and pre-registration IDs (`OSF`, `PROSPERO`, `ClinicalTrials.gov`).
   - Convert historical Julian/Gregorian dates explicitly (`+12` days 19th c., `+13` days 20th c.) and document calendar style.
3. **Incremental Quantitative & Linguistic Verification:**
   - Execute statistical power, `TOST` equivalence, `E-value` sensitivity, and GRIM arithmetic checks in reproducible `scratch/` Python scripts (`gemini-env`).
   - Validate Ukrainian scientific prose and L1 routers via `tqr orthography check --profile strict-2026`.
4. **Independent Verifier Gate (`author != verifier`):**
   - A second pass or independent verifier checks DOI/archival resolution, `[1..N]` citation bijection, arithmetic consistency, and absence of unstated causal leaps before sealing (`SCI-R101..R102`).
5. **Abstention & Quarantine:**
   - Tag unresolved citations `UNVERIFIED`, retracted/repealed norms `QUARANTINED`, and underpowered null results `INCONCLUSIVE`.

| Evidence State | Required Disposition | Downstream Action |
| :--- | :--- | :--- |
| **Primary Verified (`author != verifier`)** | `VERIFIED` | Eligible for synthesis or `domain:eloquence` presentation |
| **Missing DOI / Archival Coordinate** | `UNVERIFIED` | Halt claim promotion; request primary anchor |
| **Retracted Paper / Repealed Statute** | `QUARANTINED` | Exclude from active evidence base; log reason |
| **Null `p > 0.05` without `TOST`** | `INCONCLUSIVE` | Reject "no effect" claim; require equivalence bounds |

## 5. Domain Tooling, ACI & Resource/Concurrency Selection
Select tools by task class while respecting context budgets, rate limits, and deterministic reproducibility:

| Task Class | Primary Tool / Engine | Concurrency & Context Bound | Fallback / Guard |
| :--- | :--- | :--- | :--- |
| **Literature & Citation Audit** | `PRISMA 2020` checklists, `Crossref`/`DOI` resolvers | Bounded batches (`<= 50` records/pass) | Mark unresolved DOIs as `UNVERIFIED` |
| **Causal & Statistical Modeling** | `Python` (`scipy`, `statsmodels`, `dowhy`) via `gemini-env` | Run `scratch/` scripts; ban multiline `python -c` | Pin random seed, estimator, & assumptions |
| **Psychometric & Bias Audit** | `COSMIN` / `RoB 2` / `STROBE` matrices | Per-study structured JSON extraction | Abstain on missing reliability ($\omega$, `ICC`) |
| **Ukrainian Terminology & Prose** | `tqr orthography check --profile strict-2026` | Single-file deterministic CLI (`BypassSandbox: true`) | Enforce `DSTU 3966` & typographic `’` (U+2019) |
| **Legal & Archival Provenance** | Official gazettes (`zakon.rada.gov.ua`, `EUR-Lex`), archival inventories | Verify effective-date window per norm | Quarantine repealed or amended provisions |
| **Rule Catalog Querying** | `domains/science/rules/science_rules_catalog.json` | Load single rulebook (`SRB-01..08`) JIT | Never load all 160 rules simultaneously |
| **AI4Science & Packaging** | `RO-Crate 1.2`, `Croissant 1.0`, `DataCite 4.6`, `science_knowledge_engine.py` | Bounded batch verification (`check-sota-gaps`, `verify-citations`) | Quarantine unresolved DOIs, search redirects, & bare roots |

- **Concurrency & Isolation Rules:**
  - Partition parallel literature screening and data extraction across disjoint study batches (`author != verifier`).
  - Keep raw extracted tables immutable; run all statistical transformations in versioned `scratch/` Python scripts.
  - Enforce `<= 50` items per bounded search pass and `<= 100` lines per windowed file read.

## 6. Output Contract & Traceability
Every substantive scientific output MUST include the canonical TQR traceability markers in order:
- `SDD check ->` State whether BSSN direct execution or 4-layer SDD was triggered and why.
- `Diagnose ->` Identify the epistemic question, study design class, or source-criticism gap.
- `Why ->` Explain the causal, statistical, psychometric, archival, or legal mechanism behind the finding or defect.
- `Hypothesis ->` State the falsifiable claim, identification strategy, or archival/legal interpretation.
- `Verify ->` Cite exact statistical checks, freshness dates, DOI/archive coordinates, or `tqr orthography` diagnostics.
- `Lesson ->` Capture reusable methodological guardrails or boundary conditions.
- *(Optional)* `Pattern ->` / `Spec artifact ->` Link to `runbooks/`, `playbooks/`, or rule/spec IDs (`SCI-Rxxx`, `# Spec §X.Y`).

Keep prose concise, falsifiable, and free of hedged filler; never alter locked statistics or statutory quotes during downstream presentation.

| Traceability Anchor | Mandatory Content | Example Anchor |
| :--- | :--- | :--- |
| **`SDD check ->`** | BSSN vs. 4-layer SDD justification | `BSSN: single-study power audit` |
| **`Diagnose ->`** | Epistemic gap, design class, or bias | `Collider conditioning on hospitalization` |
| **`Why ->`** | Causal, statistical, or legal mechanism | `Berkson's bias distorts OR` |
| **`Hypothesis ->`** | Falsifiable claim or identification strategy | `Backdoor set Z={age, comorbidity}` |
| **`Verify ->`** | Statistical test, DOI, gazette, or `orthography` | `TOST p=0.012; E-value=2.4` |
| **`Lesson ->`** | Reusable guardrail or boundary condition | `SCI-R006: ban collider adjustment` |

## 7. Failure Taxonomy & Anti-Patterns
- **Causal Inference Collapse (`SRB-01`):**
  - Treating observational correlation (`P(Y|X)`) as `do(X)` intervention without identification.
  - Conditioning on colliders or post-treatment mediators (Berkson's / overcontrol bias).
  - Table 2 fallacy (interpreting adjustment covariates as causal effects) or omitting `E-value` sensitivity.
- **Statistical & Reporting Pathology (`SRB-02`):**
  - P-hacking, HARKing, median-split dichotomization, or post-hoc observed power.
  - Confusing `p > 0.05` with proof of null (`TOST` against SESOI required).
  - Reporting relative risk without absolute risk difference (ARD) and NNT.
- **Synthesis & Selection Bias (`SRB-03`):**
  - Cherry-picking studies, narrative vote-counting, or failing to deduplicate overlapping cohorts.
  - Pooling incompatible effect metrics under high heterogeneity (`I^2 > 75%`) without prediction intervals.
  - Ignoring retracted papers or conflating `RoB 2` risk of bias with `GRADE` certainty.
- **Psychometric & Cognitive Drift (`SRB-04`):**
  - Using Cronbach's $\alpha$ without tau-equivalence check, or running `CFA` on the same sample as `EFA`.
  - Comparing group means without scalar measurement invariance, or ignoring WEIRD sample limits.
- **Edition & Freshness Drift (`ScientificEditionAndFreshnessGuard`):**
  - Citing `DSM-IV`, `ICD-10`, or pre-2025 `CONSORT`/`SPIRIT` where `DSM-5-TR`, `ICD-11`, or `CONSORT 2025`/`SPIRIT 2025` apply.
  - Citing repealed statutory clauses or mixing pre-2019 Ukrainian orthography with `orthography 2026` / `DSTU 3966`.
- **AI4Science & Synthesis Hallucination (`SRB-08`):**
  - Accepting unverified LLM citations, hijacked DOIs, or AI-writing-for-AI-reviewing loops without `PRISMA-trAIce` HITL logs.
  - Running `DML` without cross-fitting, `SBI` without SBC checks, or unbounded multiverse p-hacking.
- **Jurisdictional & Temporal Anachronism (`SRB-05`, `SRB-07`):**
  - Retrojecting modern legal categories onto historical prosopography or omitting Julian/Gregorian calendar conversion.
  - Transplanting foreign legal doctrine into Ukrainian or EU law without verifying statutory basis.

| Domain Variance Axis | Required Normalization / Guard |
| :--- | :--- |
| **Diagnostic Edition (`ICD-11` vs. `DSM-5-TR`)** | Tag exact revision; never cite `ICD-10` or `DSM-IV` as active |
| **Jurisdiction (`UA` vs. `EU` vs. `US`)** | Verify official gazette (`zakon.rada.gov.ua`, `EUR-Lex`) & *tempus regit actum* |
| **Calendar System (`Julian` vs. `Gregorian`)** | State calendar style & apply `+12` (19th c.) or `+13` (20th c.) day shift |
| **Ukrainian Orthography & Terminology** | Enforce `DSTU 3966`, `DSTU 8302:2015`, & `orthography 2026` (`0` diagnostics) |

## 8. Canonical Primary Sources & Citations
- [PRISMA 2020 Statement — Updated Guideline for Reporting Systematic Reviews (BMJ)](https://www.bmj.com/content/372/bmj.n71)
- [Cochrane Handbook for Systematic Reviews of Interventions (RoB 2 & GRADE)](https://training.cochrane.org/handbook/current)
- [Pearl, J. — Causal Inference in Statistics: An Overview (Project Euclid)](https://projecteuclid.org/journals/statistics-surveys/volume-3/issue-none/Causal-inference-in-statistics-An-overview/10.1214/09-SS057.full)
- [EQUATOR Network — CONSORT, STROBE, and Reporting Guidelines](https://www.equator-network.org/reporting-guidelines/)
- [COSMIN — Consensus-based Standards for the Selection of Health Measurement Instruments](https://www.cosmin.nl/tools/guideline-conducting-systematic-review-outcome-measures/)
- [WHO — ICD-11 International Classification of Diseases (11th Revision)](https://icd.who.int/en)
- [APA — DSM-5-TR Diagnostic and Statistical Manual of Mental Disorders](https://www.psychiatry.org/psychiatrists/practice/dsm)
- [ISO 24495-1:2023 — Plain Language: Governing Principles and Guidelines](https://www.iso.org/standard/78907.html)
- [Verkhovna Rada of Ukraine — Official Legislation Portal](https://zakon.rada.gov.ua/laws/main/index)
- [EUR-Lex — Access to European Union Law](https://eur-lex.europa.eu/homepage.html)
- [RO-Crate 1.2 Specification — Research Object Packaging](https://www.researchobject.org/ro-crate/specification/1.2/)
- [CONSORT 2025 & SPIRIT 2025 — Harmonized Trial Guidelines](https://www.consort-spirit.org/published-statements)
- [PRISMA-trAIce — Transparent AI in Evidence Synthesis (JMIR AI 2025)](https://ai.jmir.org/2025/1/e80247)
- [GRAC — General Regionally Annotated Corpus of Ukrainian](https://uacorpus.org/en)
