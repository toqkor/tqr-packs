---
type: Reference
title: "Pipeline — QMS Certification (Gap to Surveillance)"
description: "Staged pipeline with entry/exit gates for achieving and maintaining ISO 9001-family certification."
tags: [quality, workflow, iso, certification, audit]
status: stable
generated: { by: "agent:domain-arch", at: "2026-12-14T08:00:00Z" }
verified: []
stale_after: "2027-06-14"
---

# QMS Certification Pipeline

Standard: [`../standards/iso-standardization-certification.md`](../standards/iso-standardization-certification.md). Door type: certificate scope and CB selection are `ONE_WAY_DOOR` → human approval.

| Stage | Activities | Exit gate |
| :--- | :--- | :--- |
| 0. Charter | Scope, standard edition, sponsor, budget, CB shortlist (accredited by NAAU/EA/IAF member) | Signed charter |
| 1. Gap analysis | Clause-by-clause matrix (4-10); process map; risk register | Gap list with owners and dates |
| 2. Design | Policy, objectives, process owners, documented information (minimal) | Approved QMS set |
| 3. Implement | Train, run processes, collect records for >= 3 months | Records exist for each process |
| 4. Internal audit | ISO 19011 program; independent auditors; all clauses | NCs raised and closed or planned |
| 5. Management review | Inputs per cl. 9.3.2 (audit, KPIs, risks, CAPA) | Minutes with decisions |
| 6. Stage 1 | CB readiness review | Concerns resolved |
| 7. Stage 2 | Effectiveness audit | No open Major NC; Minor plans accepted |
| 8. Certificate | Decision by CB | Certificate issued |
| 9. Surveillance | Annual audits; keep internal audit and review cycle | Findings closed on time |
| 10. Recertification | Full audit by month 36 | Renewed certificate |

**Verification:** each stage produces a dated record; reviewer differs from author. Use [`../runbooks/iso-9001-audit-preparation.md`](../runbooks/iso-9001-audit-preparation.md) before stages 4, 6, 7, 9.
