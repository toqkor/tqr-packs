---
type: Skill
title: battery-enterprise-hub-host-skill
description: Host skill guiding AI agents to inspect optional enterprise governance boards, councils, inbox routes, and author != verifier sign-offs.
tags: [tqr, battery, enterprise, host-skill]
status: draft
generated: { by: "agent:harness-builder", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
name: battery-enterprise-hub
license: MIT
---

# Host Skill: `battery-enterprise-hub`

Check governance routes and `author != verifier` sign-offs before approving release decisions, because self-approval violates core quality gates.

## Mandatory Steps

1. Query `battery_enterprise_hub_status` to review active boards, councils, job catalog counters, and pending inbox items.
2. Confirm `/api/v1/packs/battery-enterprise-hub/{status,boards,councils,inbox,jobs,playbooks,jobs/audit}` all return HTTP `200` when FastAPI runs.
3. Validate every council review with `validate_council_signoff(author, verifier, decision)` and block matching actors.
4. Run `ent_governance` (`action="audit_job_catalog"`) to verify SIPOC playbooks, acyclic job DAGs, and zero Conway role-silo chains.
5. Keep every host skill and rule file at or below `8000` characters in 7-bit ASCII English.

## Pass Gate

Approve governance updates only when `pytest -q tests/test_battery.py` exits `0` and both `enterprise-hub` and `pack-enterprise-hub-board` views coexist cleanly.
