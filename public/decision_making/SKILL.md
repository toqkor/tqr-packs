---
type: Skill
title: Decision Making Domain Pack
name: decision_making
description: Run deterministic Dung grounded argumentation, TOPSIS and VIKOR multi-criteria ranking, and ONE_WAY_DOOR vs TWO_WAY_DOOR reversibility classification through the public harness-pack/v1 decision_making pack.
license: MIT
status: draft
generated: { by: "agent:w4-packs-gov", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
tags: [decision-making, dung, topsis, vikor, harness-pack]
---

# `decision_making` Pack Skill (`v2.0.0`)

Use `tqr-domain-decision-making` when engineering teams or autonomous agents evaluate competing proposals, rank architectural options, or classify action reversibility before execution.

Ad-hoc prose debates often conceal conflicting assumptions. Instead, this pack transforms arguments into a directed attack graph and scores candidate options deterministically so reviewers verify every decision with a SHA-256 receipt.

## Prerequisites

Install Python `3.11+` and discover the pack via `PackRegistry.discover()`. Core runtime functions rely solely on the Python standard library; however, HTTP routes require `fastapi`.

```bash
python3 examples/01_quickstart_demo.py
pytest -q tests/test_pack.py
```

## When to Use

* Adjudicating conflicting engineering proposals with explicit attack relationships via `decision_adjudicate`.
* Ranking three or more alternatives across weighted benefit and cost metrics via `decision_mcda_rank`.
* Determining whether a deployment or schema edit qualifies as `ONE_WAY_DOOR` (`requires_human_approval: true`) or `TWO_WAY_DOOR`.

## When Not to Use

* Editing a formatting rule or single typo where reversibility remains trivial.
* Running probabilistic time-series forecasts that require sampling distributions rather than deterministic matrices.

## Ordered Workflow

1. Inspect [docs/SPECIFICATION.md](docs/SPECIFICATION.md) to verify input payload fields.
2. Call `decision_adjudicate` (MCP) or `POST /api/v1/packs/decision-making/adjudicate` with `arguments`, `attacks`, and optional `action` reversibility flags.
3. Call `decision_mcda_rank` (MCP) or `POST /api/v1/packs/decision-making/mcda` with `alternatives`, `criteria`, and `matrix`.
4. Halt execution immediately if `door.door_type == "ONE_WAY_DOOR"`, because irreversible or public-blast actions require explicit human sign-off.

## Operational Rules

1. **Preserve conflict-free semantics:** Confirm `adjudication.conflict_free` equals `true` before acting on any accepted argument set.
2. **Validate weights and directions:** Assign positive finite weights and explicit `"benefit"` or `"cost"` directions to every MCDA criterion.
3. **Respect hook ceilings:** Keep all host skills and governance rules under `8000` characters (`pack.toml`).

See [docs/ONBOARDING_AND_QUICKSTART.md](docs/ONBOARDING_AND_QUICKSTART.md) and [docs/TROUBLESHOOTING_AND_DEBUGGING.md](docs/TROUBLESHOOTING_AND_DEBUGGING.md) for guided walkthroughs and diagnostics.
