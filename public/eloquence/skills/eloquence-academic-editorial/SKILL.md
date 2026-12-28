---
type: Skill
name: eloquence-academic-editorial
title: "Eloquence Academic Editorial"
description: "Two-track factual rigor, Diataxis isolation, editorial diff matrices, and context-gated ASD-STE100 controlled technical prose combining asd-ste100 and human-prose-craft."
status: draft
tags: [tqr, skill, eloquence]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

## TQR Concept Contract

```yaml
routing:
  when:
    - academic-editorial
    - encyclopedic-article
    -  
    - technical-prose
    - runbook
    - diataxis
    - proofreading
    - editorial-review
    - fact-check
    - asd-ste100
  reads:
    - okf/standards/human-presentation-eloquence.md
    - domains/eloquence/rules/12-academic-editorial-and-controlled-technical-prose.md
    - domains/eloquence/editing/README.md
    - domains/eloquence/worldview/README.md
  tools: [read_file, write_file, edit_file, run_command, tqr_eloquence]
  computations:
    - tqr.eloquence.rules
    - tqr.eloquence.audit
    - tqr.eloquence.preserve
  artifact: optional
```

# Eloquence Sub-Skill: Academic Editorial & Controlled Technical Prose (`eloquence-academic-editorial`)

Enforces two-track factual fidelity, strict mode isolation (`proofread` vs `edit` vs `review`), Diátaxis quadrant hygiene, and context-gated `ASD-STE100` for English technical/operational surfaces (`RB-12`).

## Hybrid Breeding Lineage

- **Offspring:** `hybrid_asd-ste100_human-prose-craft` (`passed_gate: true`)
- **Parents:** `asd-ste100` x `human-prose-craft`
- **Heterosis Score:** `3.042`
- **Emergent Capabilities:**
  - `Autonomous feedback loop: asd-ste100_sensor_readmes -> asd-ste100_actuator_executed`
  - `Cross-domain contract enforcement: communication-standards <-> general-engineering`

## Workflow (`RB-12`: `ELQ-R133`..`ELQ-R144`)

1. **Two-Track Factuality & Provenance (`ELQ-R133`..`ELQ-R135`, `ELQ-R143`):**
   - Separate observed facts from inferred interpretations explicitly (`ELQ-R133`).
   - Verify every citation supports the exact claim attached to it (`ELQ-R134`).
   - Replace evaluative adjectives in encyclopedia/research prose with verified facts (`ELQ-R135`), and ground style exemplars in pre-2022 human sources (`ELQ-R143`).
2. **Context-Gated ASD-STE100 (`ELQ-R136`..`ELQ-R139`):**
   - Activate `ASD-STE100` strictly on English technical/operational surfaces (`ELQ-R136`).
   - Put exactly one actionable instruction per procedural sentence (`<= 20` words, `ELQ-R137`), use approved simple verbs (`Use`, `Start`, `Stop`, `Check`) (`ELQ-R138`), and break noun clusters longer than three consecutive nouns (`ELQ-R139`).
3. **Diátaxis & Editorial Mode Isolation (`ELQ-R140`..`ELQ-R142`, `ELQ-R144`):**
   - Keep each documentation artifact within one Diátaxis quadrant (`ELQ-R140`).
   - Isolate task modes: `proofread` never rewrites voice; `review` never silently edits (`ELQ-R141`).
   - Emit an Audit Diff Matrix (`Original -> Revised -> Reason`) for editorial tasks (`ELQ-R142`), and never apply rhetorical rewriting to machine-to-machine wire formats (`ELQ-R144`).

## TQR Execution (CLI, SDK & MCP)

```bash
tqr battery run eloquence-academic-editorial --text "Draft runbook..." --json
tqr eloquence rules --rulebook RB-12
tqr eloquence audit --target-surface runbook --intent document_spec --text "Draft..."
tqr eloquence preserve --before "Draft..." --after "Revised..."
```

```python
from tqr import TQRClient

client = TQRClient()
bp = client.eloquence.plan(
    audience="engineer_operator",
    intent="document_spec",
    usage_domain="technical_editorial",
    target_surface="runbook",
)
```

## When NOT to Use

- Do **not** apply `ASD-STE100` 20-word procedural caps to creative essays, keynotes (`eloquence-story-keynote`), or narrative/literary prose (`eloquence-voice-ghostwriter`).
- Do **not** apply rhetorical rewriting to JSON, YAML, SQL, or raw CLI wire payloads (`ELQ-R144`).
