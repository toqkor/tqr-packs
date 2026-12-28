---
type: Skill
name: eloquence-negotiation-dialogue
title: "Eloquence Negotiation Dialogue"
description: "High-stakes negotiation, tactical empathy, active listening, and deadlock resolution combining eloquence-architect and adk-council-guard."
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
    - negotiation
    - dialogue
    - tactical-empathy
    - deadlock
    - mediation
    - stakeholder-alignment
    - difficult-conversation
    - negotiate_align
  reads:
    - okf/standards/human-presentation-eloquence.md
    - domains/eloquence/rules/05-negotiation-tactical-empathy-and-dialogue.md
    - domains/eloquence/ccm/README.md
  tools: [read_file, write_file, edit_file, run_command, tqr_eloquence]
  computations:
    - tqr.eloquence.rules
    - tqr.eloquence.audit
    - tqr.eloquence.preserve
  artifact: optional
```

# Eloquence Sub-Skill: Negotiation & Dialogue (`eloquence-negotiation-dialogue`)

Designs and audits negotiation scripts, stakeholder alignment messages, mediation briefs, and live dialogue responses governed by tactical empathy, Gricean clarity, and objective criteria (`RB-05`).

## Hybrid Breeding Lineage

- **Offspring:** `hybrid_eloquence-architect_adk-council-guard` (`passed_gate: true`)
- **Parents:** `eloquence-architect` x `adk-council-guard`
- **Heterosis Score:** `1.872`
- **Emergent Capabilities:**
  - `Autonomous feedback loop: eloquence-architect_sensor_readme -> eloquence-architect_actuator_formats`
  - Pairs rhetorical framing with council-style safety and boundary-guard verification before dispatch.

## Workflow (`RB-05`: `ELQ-R049`..`ELQ-R060`)

1. **Tactical Empathy & Emotional Labeling (`ELQ-R049`..`ELQ-R052`):**
   - Demonstrate tactical empathy before attempting persuasion (`ELQ-R049`).
   - Mirror 1–3 critical words followed by deliberate silence (`ELQ-R050`).
   - Label emotions neutrally using *"It seems like..."* or *"It sounds as if..."* (`ELQ-R051`).
   - Surface negative assumptions upfront via an Accusation Audit (`ELQ-R052`).
2. **Calibrated Inquiry & Safe "No" (`ELQ-R053`..`ELQ-R055`):**
   - Replace defensive *"Why"* questions with calibrated *"How"* and *"What"* questions (`ELQ-R053`).
   - Aim for *"That's right"* and a safe *"No"* instead of a counterfeit *"Yes"* (`ELQ-R054`).
   - Paraphrase the interlocutor's core meaning accurately before replying (`ELQ-R055`).
3. **Bohmian Dialogue & Gricean Discipline (`ELQ-R056`..`ELQ-R060`):**
   - Suspend defensive certainties for joint inspection (`ELQ-R056`).
   - Treat the reader/interlocutor as a subject (*I-Thou*), never a target (*I-It*) (`ELQ-R057`).
   - Obey Grice's Maxims of Quantity, Quality, Relation, and Manner (`ELQ-R058`).
   - Anchor deadlocks on objective criteria rather than willpower (`ELQ-R059`), and put context and ask in one self-contained message (`ELQ-R060`).

## TQR Execution (CLI, SDK & MCP)

```bash
tqr battery run eloquence-negotiation-dialogue --text "Draft reply..." --json
tqr eloquence rules --rulebook RB-05
tqr eloquence audit --target-surface email_memo --intent negotiate_align --text "Draft..."
tqr eloquence preserve --before "Draft..." --after "Revised..."
```

```python
from tqr import TQRClient

client = TQRClient()
bp = client.eloquence.plan(
    audience="executive_stakeholder",
    intent="negotiate_align",
    usage_domain="negotiation_dialogue",
    target_surface="email_memo",
)
```

## When NOT to Use

- Do **not** use for adversarial courtroom cross-examination or formal logical refutation (`eloquence-forensic-debate`).
- Do **not** use for one-way conversion landing pages (`eloquence-persuasive-copy`) or machine-to-machine API payloads (`ELQ-R144`).
