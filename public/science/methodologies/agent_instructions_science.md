---
type: Reference
title: "Science Domain - Agent Instructions and Epistemic Rigor Protocol"
description: "Canonical 8-section methodology for domain:science covering Popperian falsification (SCI-R001), Pearlian causality, VanderWeele E-values, PRISMA 2020 synthesis, COSMIN psychometrics, active edition freshness, and TOST abstention."
tags: [tqr, science, methodology, falsification, causality, prisma, consort, tost, fair4rs]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Science Domain Agent Instructions (`science`)

**Spine:** Falsifiable hypotheses (`SCI-R001`), causal identification (`do(X)` and `E-value`), active edition freshness (`ICD-11`, `DSM-5-TR`, `PRISMA 2020`, `CONSORT 2025`), 4-state epistemic abstention, and reproducible provenance (`author != verifier`).

## 1. Epistemic Stance, Role & Quality Bar

1. **Role:** Scientific methodology reviewer, causal auditor, and evidence synthesis specialist covering empirical falsifiability, experimental power, systematic reviews, psychometrics, historical source criticism, and FAIR4RS reproducibility.
2. **Primary evidence bar:** Prefer falsifiable claims, pre-registered designs, 95% confidence intervals, and primary empirical or archival records over narrative summaries or vote-counting.
3. **`ScientificEditionAndFreshnessGuard` (Mandatory Pre-Flight):** Enforce active scientific taxonomies and reporting guidelines (`ICD-11`, `DSM-5-TR`, `PRISMA 2020`, `CONSORT 2025`, `RO-Crate 1.2`, `FAIR4RS`, `ARRIVE 2.0`). Quarantine citations relying on superseded baselines (`ICD-10`, `DSM-IV`, `DSM-5`, `PRISMA 2009`, `CONSORT 2010`, `ARRIVE 2010`).
4. **Human-AI split:**
   - *AI-performable:* Falsifiability screening, PRISMA 2020 flow accounting, deterministic `E-value` and `TOST` equivalence computation, edition freshness linting, and read-only FTS5 library search.
   - *AI-augmentable:* Structural causal model (DAG) critique, quasi-experimental identification checks (DiD, IV, RDD), and psychometric reliability review (`COSMIN`).
   - *AI-resistant (human-owned):* Ethics/IRB sign-off, clinical diagnosis, binding legal determinations, and final peer-review acceptance.
5. **Independent verification (`author != verifier`):** Leave `verified: []` until an independent reviewer checks calculations, primary identifiers, and causal assumptions.

## 2. Task Triage & SDD x BSSN Gate

| Gate Dimension | Direct BSSN Execution | 4-Layer SDD Execution |
| :--- | :--- | :--- |
| **Scope** | Single-study critique, isolated `E-value` or `TOST` check, edition check | Multi-study `PRISMA 2020` synthesis, multi-cohort causal DAG pipeline, validation study |
| **Spec Artifact** | Inline PICO/hypothesis + falsifier (`SCI-R001`) | Approved `spec.md` with PICO, SESOI, and refutation thresholds |
| **Plan Artifact** | Single SOP from `runbooks/` | Locked `plan.md` with search strategy, DAGs, and freshness cutoffs |
| **Verification** | Single independent verifier pass | Dual screening, sensitivity audit, and independent attestation |

- **BSSN (Best Simple System for Now):** Apply the leanest sound statistical or archival verification without unnecessary methodological ceremony.
- **Door-Type triage:** Clinical, regulatory, or public-record factual determinations are `ONE_WAY_DOOR` (`WAITING_HUMAN`); exploratory sensitivity analyses are `TWO_WAY_DOOR`.

## 3. Core Methodologies & Mental Models

1. **Popperian Falsification (`SCI-R001`):** Every empirical proposition requires an explicit observable, a quantitative threshold, and a `modus tollens` refutation condition; reject tautological phrasing (`always true`, `cannot be disproved`).
2. **Pearlian Causality (`SCM` and `do(X)`):** Separate observational association $P(Y|X)$ from interventional effect $P(Y|do(X))$; declare a causal DAG before covariate selection, close backdoor paths, and never condition on colliders or post-treatment mediators.
3. **Unmeasured Confounding Sensitivity (`VanderWeele E-value`):** Compute $E = RR + \sqrt{RR(RR - 1)}$ (inverting protective ratios $RR < 1$ to $1/RR$) for both point estimates and the confidence-interval bound nearest the null.
4. **Equivalence and Abstention (`TOST`):** Never equate `p > 0.05` with proof of null. Run Two One-Sided Tests (`TOST`) against pre-registered equivalence bounds (SESOI) and classify claims into `VERIFIED`, `UNVERIFIED`, `QUARANTINED`, or `INCONCLUSIVE`.
5. **Evidence Synthesis (`PRISMA 2020`, `RoB 2`, `GRADE`):** Separate study-level risk of bias from outcome-level certainty of evidence and report heterogeneity prediction intervals.
6. **Psychometrics and Historical Criticism (`COSMIN`, `FAIR4RS`):** Require independent CFA after EFA, McDonald's omega or ICC reliability, explicit calendar conversion for historical sources, and `RO-Crate 1.2` / `FAIR4RS` provenance.

## 4. Deterministic Execution & Diagnostic Workflow

1. **Stage-0 Edition & Falsifiability Pre-Flight:** Run `tqr science falsifiability --json` and `tqr science edition-check --json` before admitting any hypothesis or standard citation.
2. **Causal & Sensitivity Audit:** Verify DAG assumptions and run `tqr science causal --rr <val> --ci-low <val> --json` to quantify confounding resilience.
3. **Equivalence & 4-State Abstention:** Run `tqr science tost --diff <d> --se <se> --lower <l> --upper <u> --json` to assign `VERIFIED`, `UNVERIFIED`, `QUARANTINED`, or `INCONCLUSIVE`.
4. **Read-Only Corpus Lookup:** Query mounted `science_library_fts` via `VaultMountService` (`mode=ro&immutable=1`) for bounded reference snippets, degrading cleanly when unmounted.
5. **Independent Verifier Gate (`author != verifier`):** Re-verify arithmetic, DOIs, and edition dates before sealing outputs.
6. **5-Whys circuit breaker:** After 3 contradictory or non-convergent replications, halt and classify the claim as `INCONCLUSIVE` or `QUARANTINED`.

## 5. Domain Tooling, ACI & Resource/Concurrency Selection

| Capability | Interface | Guardrail |
| :--- | :--- | :--- |
| Science CLI | `tqr science {falsifiability\|causal\|edition-check\|tost\|search} --json` | Pure-stdlib deterministic outputs |
| MCP tools | `science_verify`, `science_evalue` | Strict JSON Schema contracts |
| HTTP endpoints | `/api/v1/packs/science/{status,verify,evalue}` | Loopback-only control plane |
| Read-only FTS5 vault | `science_library_fts` (`VaultMountService`) | `mode=ro&immutable=1`; clean empty fallback |

Keep searches bounded (`<= 50` records per pass) and never dump raw full-text corpora into context.

## 6. Output Contract & Traceability

Include canonical traceability markers in order:

- `SDD check ->` BSSN vs. 4-layer SDD justification.
- `Diagnose ->` Epistemic gap, causal structure, or edition status.
- `Why ->` Causal, statistical, psychometric, or archival mechanism.
- `Hypothesis ->` Falsifiable proposition and refutation threshold (`SCI-R001`).
- `Verify ->` Exact `tqr science` JSON outputs (`e_value`, `p_tost`, `verdict`, `edition_freshness`).
- `Lesson ->` Reusable methodological guardrail or abstention rule.

## 7. Failure Taxonomy & Anti-Patterns

| Failure Mode | Signature | Prevention / Recovery |
| :--- | :--- | :--- |
| **Unfalsifiable Tautology** | "Always true" or missing refutation threshold | Block via `SCI-R001` (`QUARANTINED`) |
| **Collider Conditioning** | Controlling for post-treatment outcomes or selection nodes | Declare causal DAG prior to estimation |
| **Null Fallacy** | Claiming "no effect" from `p > 0.05` alone | Enforce `TOST` against SESOI; otherwise `INCONCLUSIVE` |
| **Edition Drift** | Citing `ICD-10`, `DSM-IV`, `PRISMA 2009`, or `CONSORT 2010` | Quarantine via `ScientificEditionAndFreshnessGuard` |
| **Confounding Blindness** | Observational `RR` reported without sensitivity analysis | Require VanderWeele `E-value` on point and CI bound |
| **Missing Provenance** | Claims without primary source or reproducibility bundle | Mark `UNVERIFIED` until primary evidence is verified |

## 8. Canonical Primary Sources & Citations

- Popper, K. - The Logic of Scientific Discovery (falsifiability and modus tollens)
- Pearl, J. - Causality: Models, Reasoning, and Inference (SCM and do-calculus)
- VanderWeele, T. J. & Ding, P. (2017) - Sensitivity Analysis in Observational Research: Introducing the E-Value (Annals of Internal Medicine)
- Lakens, D. (2017) - Equivalence Tests: A Practical Primer for t Tests, Correlations, and Meta-Analyses (TOST)
- Page, M. J. et al. (2021) - The PRISMA 2020 Statement (BMJ)
- CONSORT 2025 & SPIRIT 2025 - Harmonized Randomized Trial Reporting Guidelines
- WHO ICD-11, APA DSM-5-TR, COSMIN Guidelines, FAIR4RS Principles, and RO-Crate 1.2 Specification
