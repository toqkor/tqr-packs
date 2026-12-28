---
type: Rule
title: "Docs & Operational Runbooks — Writing Rules & Pre-AI Craft Canon"
description: "Target-specific rules for production runbooks, incident playbooks, and operational documentation grounded in pre-2022 SRE and NIST standards."
tags: [eloquence, targets, docs_runbook, sre, nist, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# Docs & Operational Runbooks — Writing Rules & Pre-AI Craft Canon

## Friction-First Purpose

An operational runbook exists to let a **sleep-deprived on-call engineer diagnose, mitigate, and verify recovery during an active outage without guessing**. Every ambiguous pronoun, missing flag, or buried rollback step costs mean time to recovery (MTTR).

## Diátaxis Quadrant & House Profile

- **Primary Diátaxis Quadrant:** *How-to* (actionable triage & recovery procedures) + *Reference* (thresholds, escalation contacts, CLI flags).
- **House Profile:** `oreilly` (Google SRE / Limoncelli) + `ste` (ASD-STE100) — deterministic numbered steps, explicit preconditions, verifiable post-checks, and zero narrative essays.

## Structural Anatomy

1. **Alert / Trigger & Impact:** Exact alert name, symptom, and user-facing blast radius.
2. **Preconditions & Access:** Required RBAC role, VPN/bastion, and read-only diagnostic commands.
3. **Triage Decision Tree:** Symptom -> probable cause -> immediate check (table or numbered branches).
4. **Mitigation Procedure (Numbered Steps):** One command per step, with expected output and explicit **STOP / Escalate** condition.
5. **Verification & Rollback:** Exact health check confirming recovery, plus how to undo the mitigation safely.
6. **Escalation & Ownership:** Primary team, secondary channel, and last-verified date.

## Quantitative Metrics Table

| Metric | Target Range | Hard Ceiling | Rationale |
| :--- | :--- | :--- | :--- |
| **Step length** | 1 action / step | 25 words | Prevents skipped actions under incident stress |
| **Time to first diagnostic** | <= 1 command | 2 commands | Operator must verify state before mutating prod |
| **Unparameterized placeholders** | 0 | 0 | Mark `<NAMESPACE>` / `<POD>` explicitly; never hide syntax |
| **Verification step presence** | 100% | 100% | Every mitigation MUST end with a pass/fail check |
| **Narrative background** | <= 3 lines | 5 lines | Move architecture essays to `rfc_adr_memo` |

## Pre-AI Craft Laws (`EN` & `UK`)

1. **EN — Read Before Write:** Always place read-only diagnostic commands before any state-mutating mitigation command (Google SRE, 2016).
   **UK — Spochatku diahnostyka, potim zmina stanu:** Zavzhdy stavte read-only komandy perevirky pered bud-yakymy komandamy, shcho zminyuyut prodakshn.
2. **EN — One Action per Numbered Step:** Never bundle restart, cache flush, and traffic shift into a single paragraph (ASD-STE100 / Limoncelli).
   **UK — Odna diya na numerovanyy krok:** Ne ob'yednuyte perezapusk, ochyshchennya keshu ta peremykannya trafiku v odyn abzats.
3. **EN — State Expected Output & Failure Branch:** Every check must tell the operator what healthy looks like and what to do if it fails.
   **UK — Vkazuyte ochikuvanyy vyvid i hilku vidmovy:** Kozhna perevirka maye opysuvaty oznaku normy ta diyu u razi vidkhylennya.
4. **EN — Include Explicit Rollback & Blast Radius:** Never document a mitigation without its undo command and risk scope (NIST SP 800-34r1).
   **UK — Obov'yazkovyy vidkat i radius urazhennya:** Ne dokumentuyte vtruchannya bez komandy povernennya ta otsinky ryzyku.
5. **EN — Keep Escalation Paths Concrete:** Name the owning team, rotation handle, and escalation threshold (e.g., "Escalate if not mitigated in 15 min") (NIST SP 800-61r2).
   **UK — Konkretna eskalatsiya:** Vkazuyte vidpovidalnu komandu, kanal i chasovyy porih eskalatsiyi (napr. «eskalyuvaty cherez 15 khv»).
6. **EN — Stamp Last-Verified Date:** A runbook without a verification date is a liability; test and date procedures after every incident.
   **UK — Fiksuyte datu ostannoyi perevirky:** Neperevirenyy ranbuk nebezpechnyy; onovlyuyte datu pislya kozhnoho intsydentu abo navchan.

## Anti-Patterns & Banned AI Slop

- **Vague Verbs:** "Check the logs", "Restart the service if needed", "Ensure everything is healthy" without exact commands or thresholds.
- **Burying Rollback at the Bottom of a Narrative:** Hiding recovery steps inside prose paragraphs.
- **Outdated Static IPs or Hardcoded Secrets:** Embedding internal IPs, tokens, or personal handles instead of service DNS/placeholders.
- **Essay Padding:** Explaining what Kubernetes or incident management is at the top of a PagerDuty runbook.

## When NOT to Use

- Do **not** use `docs_runbook` rules for architectural trade-off proposals or design sign-offs (use `rfc_adr_memo`).
- Do **not** use this surface for open-source project landing pages (use `github_readme`).
- Do **not** use this surface for general conversational Q&A (use `ai_chat_response`).

## Pre-Send Quality Checklist

- [ ] Alert/trigger, blast radius, and required access are stated at the top.
- [ ] Read-only diagnostics precede all mutating commands.
- [ ] Every step is a single numbered action with copy-pasteable commands.
- [ ] Verification check, rollback procedure, and escalation threshold are explicit.
- [ ] Zero vague verbs ("check", "ensure") without concrete commands and pass/fail criteria.
