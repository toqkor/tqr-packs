---
type: Reference
title: "Runbook — Andon to 8D Incident Response"
description: "Response steps from andon or incident declaration through containment, 8D and closure, for factory and IT operations."
tags: [quality, runbook, andon, 8d, incident]
status: stable
generated: { by: "agent:domain-arch", at: "2026-12-14T08:00:00Z" }
verified: []
stale_after: "2027-06-14"
---

# Andon / Incident → 8D Response

Pipeline: [`../workflows/8d-capa-root-cause-pipeline.md`](../workflows/8d-capa-root-cause-pipeline.md).

1. **Signal (t=0):** pull andon / declare incident. Anyone may. No blame for stopping.
2. **Stabilize (t<5 min):** responder confirms abnormality; stop or isolate; protect customer (hold stock, halt deploy, enable fallback).
3. **Classify:** Sev-1 safety/customer-impacting/outage; Sev-2 degraded; Sev-3 contained. Name incident commander.
4. **Contain (<24h):** sort suspect lots / rollback / feature flag off. Verify containment with data.
5. **Communicate:** status updates at set interval; single source of truth.
6. **Investigate:** gemba or log timeline; IS/IS-NOT; 5 Whys until a systemic cause; identify why detection failed.
7. **Fix:** corrective action, test off/on; remove containment only after validation.
8. **Learn:** blameless review within 5 enterprise days; update FMEA/control plan/runbook/alerts.
9. **Verify:** monitor recurrence for agreed window; independent closure.

**Stop rules:** if root cause unknown after 3 failed hypotheses, widen team and re-run IS/IS-NOT; keep containment on.
