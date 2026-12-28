---
name: software_factory
type: Skill
title: "tqr-domain-software-factory Agent Skill"
description: "Operate domain-agnostic 7-stage ofs/v1 conveyors, fail-closed 4-surface egress gates, Forge staging checks, Orbit drift scans, Portfolio scoring, Prototype routing, and Elastic Pod DAG scheduling."
tags: [tqr, harness-pack, software-factory, ofs-v1, forge, orbit, egress-gate]
status: draft
generated: { by: "agent:w4-packs-ops", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# `tqr-domain-software-factory` Agent Skill (`v2.0.0`)

Use this skill whenever orchestrating domain-agnostic `ofs/v1` release conveyors, validating local Forge metadata, auditing Orbit drift, scoring repository fleets, or planning Bernstein-disjoint Elastic Pod waves.

## When to Use

- Running 7-stage `ofs/v1` conveyor evaluations (`factory status`) and verifying `AndonQuarantine` plus SHA-256 `EvidenceBundle` receipts.
- Evaluating fail-closed 4-surface egress clearance (`factory check` or MCP `factory_egress_gate`) before releasing public packs.
- Validating Forge org/repo staging records (`forge check` or MCP `forge_stage_check`).
- Checking artifact hashes for zero Orbit drift (`orbit check`), scoring fleet health (`portfolio check`), or querying generic catalogs (`prototypes check`).
- Scheduling concurrent multi-agent waves with `coordinate_elastic_pod()` to guarantee Bernstein write-set disjointness.

## Ordered Workflow

1. Plan concurrent pod work through `coordinate_elastic_pod()` and verify `bernstein_disjoint == true` before launching parallel builders.
2. Validate local Forge metadata with `tqr forge check --org <org> --repo <repo> --json`.
3. Inspect Orbit digest parity with `tqr orbit check --json` so `drift_count == 0`.
4. Run the 4-surface `tqr factory check --json` egress gate and halt immediately if `AndonQuarantine` triggers.
5. Read [docs/SPECIFICATION.md](docs/SPECIFICATION.md) for exact stage contracts and [docs/TROUBLESHOOTING_AND_DEBUGGING.md](docs/TROUBLESHOOTING_AND_DEBUGGING.md) for Andon recovery.

## Agent Rules

- Never hardcode private fleet names or proprietary domain workflows inside this public pack.
- Deny public egress unconditionally whenever `private_quarantined` equals `true` or `allow_public_release` equals `false`.
- Enforce `author != verifier` across OKF files and retain `verified: []` for independent release sign-off.
