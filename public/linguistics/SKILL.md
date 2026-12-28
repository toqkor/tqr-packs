---
type: Skill
title: Linguistics Domain Pack
name: linguistics
description: Enforce English CNL/ASD-STE100 sentence limits, deterministic orthography and ASCII typography rules, and Markov bigram terminology-drift checks through the public linguistics pack.
license: MIT
status: draft
generated: { by: "agent:w4-packs-gov", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
tags: [linguistics, orthography, cnl, ste100, markov-drift, harness-pack]
---

# `linguistics` Pack Skill (`v2.0.0`)

Use `tqr-domain-linguistics` to keep English technical documentation free of spelling errors, typographic drift, passive phrasing, and unannounced vocabulary shifts.

Unchecked edits introduce duplicate words, non-ASCII punctuation, and inconsistent domain terms across guides. Instead, run deterministic CLI, MCP, and HTTP linguistic checks before committing updates.

## Prerequisites

Confirm Python `3.11+` and mount the pack via `PackRegistry.discover()`. Core linguistic engines depend solely on Python stdlib; however, live HTTP routes require `fastapi`.

```bash
python3 examples/01_quickstart_demo.py
pytest -q tests/test_pack.py
```

## When to Use

* Auditing English technical specifications via `tqr orthography check --file README.md --json` or `linguistics_check`.
* Enforcing Controlled Natural Language sentence ceilings via `tqr orthography cnl --max-words 20 --json`.
* Comparing new drafts against baseline terminology via `tqr orthography drift --json` or `linguistics_drift`.

## When Not to Use

* Processing non-English language corpora or binary assets.

## Ordered Workflow

1. Review [docs/SPECIFICATION.md](docs/SPECIFICATION.md) to verify `ORTHO-001` through `ORTHO-006` and Markov divergence thresholds.
2. Run `tqr orthography check --file <path> --json` or invoke MCP tool `linguistics_check`.
3. Run `tqr orthography drift --baseline <old> --target <new> --json` or call `linguistics_drift` when revising shared glossaries.
4. Resolve all reported rules and passive findings until `passed` equals `true`.

## Operational Rules

1. **100% English ASCII surface:** Keep public prose free of curly quotes, em-dashes, and non-English scripts.
2. **Short active sentences:** Keep CNL procedural lines within `20` words and zero passive voice.
3. **Hook budget cap:** Keep all skills and governance rules at or below `8000` characters.

Read [docs/USAGE_AND_EXAMPLES.md](docs/USAGE_AND_EXAMPLES.md) and [docs/TROUBLESHOOTING_AND_DEBUGGING.md](docs/TROUBLESHOOTING_AND_DEBUGGING.md) for concrete workflows.
