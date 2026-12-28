---
type: Playbook
title: "LLM-Assisted Research & Hallucination Firewall Matrix"
description: "Strategic decision matrix for governing LLM use in scientific hypothesis generation, PRISMA-trAIce evidence synthesis, citation verification, and EU AI Act Art. 2(6) compliance."
tags: [science, playbook, llm, prisma-traice, raise, hallucination, citation-firewall, eu-ai-act]
status: draft
generated: { by: "agent:sci-sota-webgap", at: "2026-12-15T16:00:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: playbooks
x-tqr-version: "2027.01.03"
---

# LLM-Assisted Research & Hallucination Firewall Matrix

## 1. Purpose
Prevent *corrosive hallucinations*, *citation laundering*, and *AI-writing-for-AI-reviewing* loops across scientific workflows while preserving legitimate productivity gains under **PRISMA-trAIce** and the **Cochrane-Campbell-JBI-CEE Joint AI Position Statement (RAISE)**.

## 2. Task-Level AI Governance Matrix

| Research Task | Permitted AI Role | Mandatory Guardrail / Firewall | Escalation / Abstention Trigger |
| :--- | :--- | :--- | :--- |
| **Hypothesis Generation** | AI Co-Scientist (`Generation` + `Evolution`) | Separate `Critic/Falsifier` + Elo tournament + FMEA (`SCI-R141..142`) | High semantic entropy or ungrounded physical/chemical mechanism |
| **Literature Screening** | Dual-screener assistant (`PRISMA-trAIce`) | Human-in-the-loop (HITL) adjudication on all exclusions + disagreement log | Unvalidated prompt drift or missing human-AI agreement metrics |
| **Data Extraction & RoB 2** | Structured draft extraction only | 100% human verification of effect sizes, denominators, and `RoB 2` judgments (`SCI-R149`) | Autonomous LLM risk-of-bias scoring without human sign-off |
| **Citation & PID Resolution** | Candidate bibliography drafting | Programmatic Crossref/PubMed/OpenAlex/ROR API check (`verify-citations`) | Any redirect URL, bare domain root, or hijacked DOI (`QUARANTINED`) |
| **Causal / Statistical Code** | Script drafting in `scratch/` | Pinned seeds, `DML` cross-fitting / `SBI` SBC / `Multiverse` (`SCI-R151..153`) | Silent tool failure, missing overlap, or uncalibrated posterior |
| **Legal / Psychometric Scoring** | Research-only prototype (`EU AI Act Art. 2(6)`) | Isolate from real-world deployment; verify `Akoma Ntoso` temporal URI (`SCI-R156..157`) | Deployment crossing into `Annex III` high-risk clinical/legal use (`ONE_WAY_DOOR`) |

## 3. Citation Quarantine Protocol (`SCI-R150`)
1. **Detect:** Flag URLs matching `vertexaisearch.cloud.google.com/grounding-api-redirect/`, bare domain roots without paths, or DOIs whose resolved title/authors mismatch the citing sentence.
2. **Quarantine:** Tag the claim `QUARANTINED` and exclude it from synthesis counts and meta-analytic pools.
3. **Remediate:** Replace with canonical `https://` primary-source URLs or verified DOIs, then re-run `author != verifier`.
