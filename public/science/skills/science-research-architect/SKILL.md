---
type: Skill
name: science-research-architect
title: "Science Research Architect"
description: "Orchestrate rigorous scientific research across epistemology, Popperian falsification, Pearlian causal DAGs, PRISMA 2020 systematic reviews, RoB 2 / GRADE certainty, FAIR4RS / RO-Crate 1.2 reproducibility, and ScientificEditionAndFreshnessGuard. Do NOT trigger when: the task is p"
status: draft
tags: [tqr, skill, science]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Science Research Architect

Operationalizes [`agent_instructions_science.md`](../../methodologies/agent_instructions_science.md) and [`ccm/README.md`](../../ccm/README.md).

## Do NOT trigger when:

- The task is narrative/rhetorical polish or storytelling without scientific verification -> `eloquence-architect`.
- The task is domain MediaWiki deployment or SMW template editing -> `domain-publish`.
- The task is pure software refactoring with no empirical, causal, or bibliographic claims -> `software-architecture-craft`.

## TQR Concept Contract

```yaml
routing:
  when:
    - "Popperian falsification, Lakatosian research programme, or hypothesis triage"
    - "Pearlian causal DAG, backdoor/frontdoor, DiD, IV, RDD, or E-value sensitivity"
    - "PRISMA 2020 systematic review, RoB 2 / ROBINS-I, or GRADE certainty rating"
    - "AI4Science reproducibility, RO-Crate 1.2, Croissant 1.0, FAIR4RS, or multiverse analysis"
    - "ScientificEditionAndFreshnessGuard check on standards, classifications, or retractions"
  reads:
    - ../../methodologies/agent_instructions_science.md
    - ../../methodologies/experimental_and_causal_methodology.md
    - ../../methodologies/ai4science_agentic_discovery_and_reproducibility.md
    - ../../standards/overview.md
  never_load:
    - ../../../domain/
  tools:
    - "tqr enterprise science-library --search <query>"
    - "tqr enterprise science-library --check-edition <standard>"
    - "tqr_science_library_search"
    - "tqr_science_check_edition"
  artifact: "SDD/BSSN science verification dossier + causality/PRISMA ledger + Verify -> receipt"
  eval_cases: [science-gp-01, science-gp-02]
```

## Workflow

1. **Triage (BSSN vs 4-Layer SDD):**
   - **Direct BSSN:** Single-study critique, isolated power / `TOST` / `E-value` check, or single edition freshness check.
   - **4-Layer SDD (`Spec -> Plan -> Tasks -> Implementation`):** Multi-study `PRISMA 2020` reviews, causal identification pipelines, or `RO-Crate 1.2` / `FAIR4RS` bundles.
2. **Stage-0 `ScientificEditionAndFreshnessGuard`:**
   - Verify active editions (`ICD-11`, `DSM-5-TR`, `PRISMA 2020`, `CONSORT 2025`, `ISO 24495-1:2023`) via `tqr enterprise science-library --check-edition "<std>"`.
   - Screen DOIs against Crossref / Retraction Watch before admitting empirical evidence.
3. **Causal & Statistical Gate:**
   - Separate associational `P(Y|X)` from interventional `P(Y|do(X))` and counterfactual `P(Y_x|X', Y')`.
   - State identification assumptions (positivity, SUTVA, conditional exchangeability, parallel trends, IV `F > 10`, McCrary continuity) and `E-value` sensitivity.
   - Reject "no effect" interpretations of `p > 0.05` without `TOST` equivalence bounds and `SESOI`.
4. **Competing Hypotheses Adjudication:**
   - When hypotheses conflict, frame explicit attack relations and adjudicate via Dung argumentation (`adjudicate_competing_hypotheses` / `rostra`) rather than vote-counting.
5. **Abstention & `author != verifier`:**
   - Mark missing primary sources `UNVERIFIED`, retracted/repealed norms `QUARANTINED`, and underpowered nulls `INCONCLUSIVE`.
   - Require independent verification before sealing any quantitative synthesis.

## Output Block

```text
SDD check -> BSSN | 4-Layer SDD (reason)
Diagnose -> SCI-Rxxx / causal layer / edition status
Why -> identification, bias, or freshness root cause
Verify -> tool/CLI command + counts + confidence/equivalence bounds
Lesson -> What & Why / How / stale_after
```
