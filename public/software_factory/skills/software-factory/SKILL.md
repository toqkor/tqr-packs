---
type: Skill
name: software-factory
title: "Software Factory Host Skill"
description: "Compact host IDE skill for factory, forge, orbit, portfolio, and prototypes CLI and MCP operations."
tags: [tqr, software-factory, host-skill]
status: draft
generated: { by: "agent:w4-packs-ops", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# Software Factory Skill (`software_factory`)

Operate domain-agnostic `ofs/v1` release conveyors, Forge staging validation, Orbit drift analysis, Portfolio health scoring, and Prototype routing through five CLI commands or three MCP tools.

## Primary Commands

- `tqr factory status --json` and `tqr factory check --json`
- `tqr forge status --json` and `tqr forge check --org tqr-packs-public --repo software_factory --json`
- `tqr orbit status --json` and `tqr orbit check --json`
- `tqr portfolio status --json` and `tqr portfolio check --docs-score 88 --json`
- `tqr prototypes status --json` and `tqr prototypes check --query egress --json`

## Conveyor Gates

1. Complete all 7 `ofs/v1` stages (`intake` through `release`) sequentially with zero skips.
2. Halt fail-closed via `AndonQuarantine` if any egress surface (`allowlist`, `secrets`, `clean_room`, `docs_receipt`) fails.
3. Require `drift_count == 0` in Orbit and `bernstein_disjoint == true` in Elastic Pod waves before merging.

Read [../../docs/SPECIFICATION.md](../../docs/SPECIFICATION.md) for normative schemas.
