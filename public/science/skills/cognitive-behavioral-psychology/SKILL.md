---
type: Skill
name: cognitive-behavioral-psychology
title: "Cognitive Behavioral Psychology"
description: "Evaluate and design cognitive, clinical, and behavioral psychology research using COSMIN psychometrics, McDonald omega, CFA invariance, ICD-11 / DSM-5-TR edition guards, blinding/demand-characteristic audits, and bias mitigation. Do NOT trigger when: the task is general software "
status: draft
tags: [tqr, skill, science]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Cognitive & Behavioral Psychology

Operationalizes `cognitive_and_behavioral_research.md` and `SRB-04` (`SCI-R061..R080`).

## Do NOT trigger when:

- The task is non-scientific narrative writing or marketing copy -> `eloquence-persuasive-copy`.
- The task is legal/archival prosopography without psychometric or behavioral constructs -> `legal-political-historiography`.
- The task is general coding without behavioral study design or psychometric measurement -> `coding`.

## TQR Concept Contract

```yaml
routing:
  when:
    - "Psychometric scale validation, COSMIN audit, McDonald omega, ICC, or CFA invariance"
    - "Clinical or diagnostic classification check (ICD-11, DSM-5-TR vs legacy ICD-10/DSM-IV)"
    - "Cognitive bias, WEIRD sampling, demand characteristics, or blinding audit"
    - "Behavioral intervention RCT design (CONSORT 2025, SPIRIT 2025, attrition, ITT)"
  reads:
    - ../../methodologies/cognitive_and_behavioral_research.md
    - ../../methodologies/agent_instructions_science.md
    - ../../rules/04-cognitive-bias-and-psychometrics.md
  never_load:
    - ../../../domain/
  tools:
    - "tqr enterprise science-library --search <query>"
    - "tqr enterprise science-library --check-edition <classification>"
    - "tqr_science_library_search"
    - "tqr_science_check_edition"
  artifact: "COSMIN/validity audit table + edition check + Verify -> receipt"
  eval_cases: [psych-gp-01, psych-gp-02]
```

## Workflow

1. **Edition Guard (`ICD-11` / `DSM-5-TR`):**
   - Verify diagnostic classifications via `tqr enterprise science-library --check-edition`.
   - Flag `DSM-IV`, `DSM-IV-TR`, or `ICD-10` (when used as active rather than historical mapping) as superseded.
2. **Psychometric & Measurement Gate (`COSMIN`):**
   - Require internal consistency via McDonald's omega (`>= 0.70` exploratory, `>= 0.80` confirmatory) or `ICC` for inter-rater/test-retest reliability; flag Cronbach's alpha alone when tau-equivalence is untested.
   - Check structural validity (`CFA`: `CFI >= 0.95`, `TLI >= 0.95`, `RMSEA <= 0.06`, `SRMR <= 0.08`) on an independent sample from EFA.
   - Verify measurement invariance (configural, metric, scalar) before comparing group means across cultures, languages, or cohorts.
3. **Internal & External Validity Audit:**
   - Check randomization, allocation concealment, blinding of participants/assessors, and active vs waitlist control equivalence.
   - Audit attrition (`ITT` vs per-protocol), WEIRD sampling limits, demand characteristics, and pre-registration (`OSF` / `ClinicalTrials.gov`) against HARKing.
4. **Abstention & Human Boundary:**
   - Never issue clinical diagnoses or treatment prescriptions; mark unvalidated scales `UNVERIFIED` and escalate human clinical/IRB sign-off.

## Output Block

```text
SDD check -> BSSN | 4-Layer SDD
Diagnose -> COSMIN / ICD-11 / DSM-5-TR / validity threat
Why -> measurement, invariance, or blinding gap
Verify -> reliability/CFA thresholds + edition guard output
Lesson -> What & Why / How / stale_after
```
