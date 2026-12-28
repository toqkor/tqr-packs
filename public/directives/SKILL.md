---
type: Skill
title: Directives Domain Pack Operational Skill
name: directives
description: Query the 240-entry typed uppercase control directive lexicon, compress verbose script-AI exchanges via the 80-entry phrasebook, and validate @@TOKEN wire streams under harness-pack/v1.1.
status: draft
license: MIT
tags: [tqr, harness-pack, directives, opcodes, phrasebook, wire-codec]
generated: { by: "agent:directives-builder", at: "2026-12-28T12:55:00Z" }
verified: []
stale_after: "2027-06-28"
---

# `tqr-domain-directives` Operational Skill

Use this pack to replace verbose script-to-AI and AI-to-script prose with single-word uppercase typed directives (`@@TOKEN key=val`), saving context tokens while keeping streams human-readable and machine-validated.

## When to Use

- Designing low-token `stdin`/`stdout`/`stderr` control protocols between Python or Rust scripts, hooks, and AI agents.
- Compressing verbose tool outputs into 1-line typed verdicts with content-addressed `@@SPILL` and `@@SLICE` pointers.
- Generating compact `## Control Directives Reference` blocks (`<= 3600` chars) for agent system prompts.

## When NOT to Use

- Writing human-facing prose articles, release announcements, or tutorials.
- Replacing OS POSIX signal handlers (`SIGINT`, `SIGTERM`) in process supervisors.

## Ordered Workflow

1. Read [ccm/README.md](ccm/README.md) for fast L1 routing.
2. Query `directives_lookup` to select canonical uppercase tokens and inspect allowed typed slots and replies.
3. Query `directives_phrasebook` to pick proven bidirectional idioms across the 10 operational scenarios.
4. Encode and verify message flows via `directives_transduce` (`encode`, `decode`, `extract_stream`, `verify`, `normalize`).

## Critical Invariants

- Prefix every in-band wire frame at line start with `@@` so ordinary log lines never trigger false positives.
- Keep `normalize_directive_text` strictly idempotent (`P(P(x)) == P(x)`).
- Keep every host skill, rule, and prompt block within `8000` characters (`max_hook_chars = 8000`).
