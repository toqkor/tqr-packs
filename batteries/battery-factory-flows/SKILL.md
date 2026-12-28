---
type: Skill
title: battery-factory-flows
description: Validate domain-agnostic Open Factory Spec (ofs/v1) manifests, verify Bernstein worker write-set disjointness, and register the battery_factory_conveyor MEOW/QLOOM workflow.
tags: [tqr, battery, factory, ofs, qloom, conveyor]
status: draft
generated: { by: "agent:harness-builder", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
name: battery-factory-flows
license: MIT
---

# `battery-factory-flows` Operational Skill

Run `battery-factory-flows` to validate `factory.yaml` (`ofs/v1`) manifests, verify worker write-set isolation, and attach the 7-stage `battery_factory_conveyor` workflow dynamically.

## When to Use

* Validating `apiVersion: ofs/v1` and `kind: SoftwareFactory` specifications before running release waves.
* Checking Bernstein write-set disjointness across concurrent `spec-author`, `builder`, and `verifier` workers.
* Confirming deterministic scorers execute strictly before any `llm-judge` scorer.

## When Not to Use

* Embedding private domain repo lists or custom internal secrets inside public factory templates.

## Ordered Procedure

1. Call `battery_factory_ofs_check` with `yaml_text` or a parsed `spec` dictionary.
2. Confirm `valid` returns `true` and `bernstein_conflicts` returns empty.
3. Verify `collect_factory_lines()` registers `harness-pack-conveyor-line` and `collect_workflows()` registers `battery_factory_conveyor`.
4. Confirm `workflows/harness_pack_conveyor.yaml` parses cleanly and all host assets stay at or under `8000` characters.

## Conveyor Stages

| Order | Stage | Write Scope | Isolation |
| :-: | :--- | :--- | :--- |
| `1` | `intake` | `state/intake.json` | Isolated context |
| `2` | `spec` | `specs/plan.md` | Isolated context |
| `3` | `qloom-wave` | `state/qloom_dag.json` | Isolated context |
| `4` | `implement` | `src/`, `examples/` | Isolated context |
| `5` | `holdout-qa` | `tests/`, `state/qa_receipt.json` | Isolated context |
| `6` | `doc-publish` | `docs/`, `README.md`, `SKILL.md` | Isolated context |
| `7` | `release` | `genesis/`, `PUBLISH_ALLOWLIST.toml` | Isolated context |

## Verification Command

```bash
python3 examples/01_minimal_fixture.py
pytest -q tests/test_battery.py
```
