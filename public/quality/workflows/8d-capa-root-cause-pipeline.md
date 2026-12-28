---
type: Reference
title: "Pipeline — 8D / CAPA Root Cause"
description: "Eight-discipline problem solving pipeline with CAPA closure gates for nonconformities, complaints and escapes."
tags: [quality, workflow, 8d, capa, root-cause]
status: stable
generated: { by: "agent:domain-arch", at: "2026-12-14T08:00:00Z" }
verified: []
stale_after: "2027-06-14"
---

# 8D / CAPA Root Cause Pipeline

Standards: [`../standards/industrial-tps-gm-six-sigma.md`](../standards/industrial-tps-gm-six-sigma.md), manual [`../methodologies/toyota-gm-industrial-excellence.md`](../methodologies/toyota-gm-industrial-excellence.md).

| Step | Action | Gate |
| :--- | :--- | :--- |
| D0 | Triage severity; emergency response; decide whether 8D is needed | Severity assigned; customer protected |
| D1 | Cross-functional team, champion, leader | Roster recorded |
| D2 | IS/IS-NOT problem statement with quantities and evidence | Measurable statement |
| D3 | Interim containment; verify effectiveness; mark suspect stock | Containment verified within 24h |
| D4 | Root cause (occurrence) and escape point (detection); 5 Whys, Ishikawa, comparative analysis | Cause reproduced on/off |
| D5 | Choose permanent corrective action; risk-assess | Action picked with evidence |
| D6 | Implement; remove containment; validate with data | Validation data over window |
| D7 | Prevent recurrence: update FMEA, control plan, SOP, training; horizontal deployment | Documents revised |
| D8 | Recognize team; capture lessons; close | Independent reviewer signs closure |

**Timing guides:** D3 24h, D4 within 10 working days, closure within 30-90 days depending on severity.
**Rejection rules:** "operator error" or "retrain" as sole root cause fails D4/D7; no effectiveness data fails D6.
**Escalation:** repeat occurrence → Andon/runbook [`../runbooks/andon-8d-incident-response.md`](../runbooks/andon-8d-incident-response.md) and management review.
