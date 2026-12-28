---
type: Skill
title: Eloquence Domain Pack
name: eloquence
description: Audit English documentation for Diataxis register isolation, Williams cohesion, zero passive voice, 21-category anti-AI-slop rules, ASD-STE100 clarity, and SHA-256 QUIPU receipts via the public eloquence pack.
license: MIT
status: draft
generated: { by: "agent:w4-packs-gov", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
tags: [eloquence, diataxis, ste100, anti-slop, harness-pack]
---

# `eloquence` Pack Skill (`v2.0.0`)

Use `tqr-domain-eloquence` as the final human-presentation gate for technical prose, specifications, release notes, and public guides.

Unchecked drafts accumulate passive verbs, vague buzzwords, and overly long sentences. Instead, run deterministic scoring through the CLI, MCP server, or FastAPI routes before publishing any document.

## Prerequisites

Confirm Python `3.11+` and mount the pack through `PackRegistry.discover()`. All prose analyzers depend solely on Python stdlib; however, live HTTP routes require `fastapi`.

```bash
python3 examples/01_quickstart_demo.py
pytest -q tests/test_pack.py
```

## When to Use

* Auditing public Markdown documentation via `tqr eloquence audit --file README.md --json` or `eloquence_audit`.
* Checking procedural runbooks against ASD-STE100 20-word limits via `tqr eloquence ste100 --json` or `eloquence_ste100`.
* Generating deterministic SHA-256 QUIPU receipts inside `pack_doc_publication_flow`.

## When Not to Use

* Auditing binary files, raw source code without prose, or creative fiction outside technical standards.

## Ordered Workflow

1. Review [docs/SPECIFICATION.md](docs/SPECIFICATION.md) to verify scoring ceilings and thresholds.
2. Run `tqr eloquence audit --file <path> --json` or call MCP tool `eloquence_audit`.
3. Run `tqr eloquence ste100 --file <path> --mode procedural --json` for step-by-step runbooks.
4. Rewrite any flagged passive constructions, slop hits, or long sentences until `passed` equals `true` and `score >= 80.0`.

## Operational Rules

1. **Zero passive voice:** Convert passive phrases into concrete active actors before sealing receipts.
2. **Zero em-dashes and zero slop:** Replace em-dashes with commas or parentheses and strip all 21 slop categories.
3. **Preserve hook budget:** Keep every skill and governance rule file at or below `8000` characters.

Read [docs/USAGE_AND_EXAMPLES.md](docs/USAGE_AND_EXAMPLES.md) and [docs/TROUBLESHOOTING_AND_DEBUGGING.md](docs/TROUBLESHOOTING_AND_DEBUGGING.md) for remediation workflows.
