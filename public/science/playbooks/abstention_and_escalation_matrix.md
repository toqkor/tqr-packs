---
type: Reference
title: "Playbook: Abstention & Escalation Matrix"
description: "Decision matrix defining when an agent must abstain (UNVERIFIED/ABSTAINED) vs. escalate to human/IRB/legal authority."
tags: [science, playbook, abstention, escalation, freshness, verification]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:25:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: playbooks
x-tqr-version: "2027.01.03"
---

# Abstention & Escalation Matrix

| Trigger Condition | Required Action | Disposition Tag |
| :--- | :--- | :--- |
| **Unresolved DOI / missing archival fond** | Halt synthesis of that claim; never interpolate | `UNVERIFIED` |
| **Retracted paper or repealed statute** | Quarantine from active evidence base | `QUARANTINED` |
| **Null `p > 0.05` without `TOST` / power** | Reject "no effect" claim; report inconclusive | `INCONCLUSIVE` |
| **Unmeasured confounding / collider bias** | Downgrade to associational only or abstain | `ABSTAINED_CAUSAL` |
| **Clinical diagnosis / binding legal advice** | Present evidence/norms only; escalate to human | `WAITING_HUMAN` |
