---
type: Reference
title: CCM Router for Battery Doc Publishing
description: L1 progressive-disclosure router for Diataxis register classification, ADR rubrics, ASD-STE100 linting, and battery_doc_publication_flow.
status: draft
tags: [ccm, battery, documentation, diataxis, adr, ste100, harness-pack]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
ccm_layer: domain
---

# Battery Doc Publishing Router (`battery-doc-publishing`)

Use this L1 router to locate Diataxis classifiers, ADR rubric criteria, ASD-STE100 lint rules, and workflow specs without loading excess prose.

## Task Routing Matrix

| Task | Target File | Scope |
| :--- | :--- | :--- |
| **Overview & Onboarding** | [../README.md](../README.md) | 30-second quickstart, hooks, and examples |
| **Agent Operations** | [../SKILL.md](../SKILL.md) | Publication audit procedure and thresholds |
| **Normative Reference** | [../docs/REFERENCE_AND_TROUBLESHOOTING.md](../docs/REFERENCE_AND_TROUBLESHOOTING.md) | Quadrant rules, ADR rubric, and remediation |
| **Workflow Formula** | [../workflows/pack_doc_publication_flow.yaml](../workflows/pack_doc_publication_flow.yaml) | 4-wave `battery_doc_publication_flow` DAG |
| **Pack Manifest** | [../pack.toml](../pack.toml) | `harness-pack/v1.1` declaration and entry module |
| **Factory Line Spec** | [../factory.yaml](../factory.yaml) | `ofs/v1` workers, stages, and deterministic scorers |
| **Host Skill & Rule** | [../skills/battery-doc-publishing/SKILL.md](../skills/battery-doc-publishing/SKILL.md) | Bounded `<= 8000`-char skill and [conditional rule](../rules/battery-doc-publishing.md) |
| **Fixture & Tests** | [../examples/01_minimal_fixture.py](../examples/01_minimal_fixture.py) | Zero-mutation demo and [pytest suite](../tests/test_battery.py) |

## Contract Surface

- **Protocol:** `harness-pack/v1.1` (`tier = "battery"`, `max_hook_chars = 8000`)
- **MCP Tool:** `battery_doc_publish_check`
- **Workflow ID:** `battery_doc_publication_flow`
- **Factory Line:** `battery-doc-publishing-line` (`factory.yaml`)
