---
type: Reference
title: "Playbook — Industrial-to-Software Quality Mapping"
description: "Translate TPS, GM BIQ, 8D, AIAG Core Tools, Six Sigma and ISO concepts into software engineering and DevOps practices."
tags: [quality, playbook, mapping, tps, devops, lean]
status: stable
generated: { by: "agent:domain-arch", at: "2026-12-14T08:00:00Z" }
verified: []
stale_after: "2027-06-14"
---

# Industrial → Software Mapping

| Industrial concept | Software equivalent | Implementation |
| :--- | :--- | :--- |
| Jidoka | Stop-the-line CI | Red main blocks merges; fix first |
| Andon | Incident declaration, alerting | Paging, status channel, swarm |
| Poka-yoke | Type system, linters, schema validation, pre-commit hooks | Make invalid state unrepresentable |
| Heijunka | Level the sprint/work intake | Limit batch size and release trains |
| JIT / Pull | Kanban pull, just-in-time requirements | WIP limits |
| Muda (waste) | Partially done work, handoffs, delays, defects, extra features, task switching | Value stream map |
| Genchi Genbutsu | Read production logs/traces, shadow users | Observability, user sessions |
| A3 | RFC / design doc / ADR | One-page structured problem solving |
| Kaizen | Retrospective, tech-debt budget | Weekly improvement |
| 5S | Repo hygiene, dead-code removal, naming standards | Cleanup cadence |
| TPM | Platform reliability engineering | Toil budget |
| GM BIQ levels | Test and detection depth | Unit (L1) → integration → staging → canary → customer |
| 8D | Postmortem + corrective actions | Escape-point analysis: why tests missed it |
| FMEA | Threat model, pre-mortem, failure-mode review | Rank by severity first |
| PPAP | Production readiness review | Evidence package before launch |
| MSA | Telemetry validation | Trust metrics before acting |
| SPC | SLO burn charts, anomaly detection | Distinguish noise from signal |
| Cp/Cpk | Predictability of delivery | Cycle-time percentile spread |
| Six Sigma DMAIC | Structured performance improvement | Baseline, analyze, fix, control with alert |
| Cost of Quality | Cost of defects found late | Bug cost grows with distance from source |
| Hoshin Kanri | OKR cascade | Catchball planning |
| ISO 9001 audit | Compliance audit (SOC 2, ISO 27001) | Evidence-as-code |

**Caveat:** software has near-zero replication cost and high variability in design work; apply statistical control to delivery and operations data, not to individual creative output. Beware Goodhart effects (see [`../rules/quality-governance.md`](../rules/quality-governance.md)).
