---
type: Skill
name: eloquence-story-keynote
title: "Eloquence Story Keynote"
description: "Keynote storytelling, Sparkline dramaturgy, living prose cadence, Ars Memoriae loci, and Pronuntiatio delivery combining eloquence-architect and pause-effect."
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
    - storytelling
    - keynote
    - ted-talk
    - speech
    - sparkline
    - prose-cadence
    - memory-palace
    - pronuntiatio
    - inspire_storytell
  reads:
    - okf/standards/human-presentation-eloquence.md
    - domains/eloquence/rules/04-storytelling-dramaturgy-and-keynote-arcs.md
    - domains/eloquence/rules/08-prose-mechanics-cohesion-and-cadence.md
    - domains/eloquence/rules/11-ars-memoriae-pronuntiatio-and-delivery.md
    - domains/eloquence/delivery/README.md
    - domains/eloquence/memory/README.md
  tools: [read_file, write_file, edit_file, run_command, tqr_eloquence]
  computations:
    - tqr.eloquence.rules
    - tqr.eloquence.audit
    - tqr.eloquence.preserve
  artifact: optional
```

# Eloquence Sub-Skill: Story & Keynote (`eloquence-story-keynote`)

Crafts TED-grade keynotes, narrative essays, and spoken talks by uniting dramatic arcs (`RB-04`), high-cadence prose mechanics (`RB-08`), and memory/delivery scoring (`RB-11`).

## Hybrid Breeding Lineage

- **Offspring:** `hybrid_eloquence-architect_pause-effect` (`passed_gate: true`)
- **Parents:** `eloquence-architect` x `pause-effect`
- **Heterosis Score:** `1.998`
- **Emergent Capabilities:**
  - `Autonomous feedback loop: eloquence-architect_sensor_readme -> eloquence-architect_actuator_formats`
  - Integrates rhetorical architecture with boundary-aware pause, rhythm, and compression control.

## Workflow (`RB-04`, `RB-08`, `RB-11`)

1. **Throughline & Dramaturgy (`RB-04`: `ELQ-R037`..`ELQ-R048`):**
   - Lock one throughline under 15 words (`ELQ-R037`) and frame the talk as a gift, never a pitch (`ELQ-R038`).
   - Turn every scene on a value shift (`ELQ-R039`), open the expectation-vs-reality gap (`ELQ-R040`), anchor in a 5-second moment of change (`ELQ-R041`), and start opposite to the ending (`ELQ-R042`).
   - Alternate *"What Is"* friction and *"What Could Be"* relief (`ELQ-R043`), cast the audience as hero (`ELQ-R044`), design one S.T.A.R. moment (`ELQ-R045`), and respect the 18-minute / 2,400-word ceiling (`ELQ-R048`).
2. **Prose Mechanics & Cadence (`RB-08`: `ELQ-R085`..`ELQ-R096`):**
   - Minimize cognitive friction (`ELQ-R085`), omit needless words (`ELQ-R086`), and make real actors subjects with finite verbs (`ELQ-R087`).
   - Open sentences with familiar Old context and end with New stress (`ELQ-R088`), vary sentence length deliberately (`Provost Sigma >= 2.8`, `ELQ-R089`), use concrete transitive verbs (`ELQ-R091`), and cap paragraphs at `<= 95` words (`ELQ-R096`).
3. **Ars Memoriae & Pronuntiatio (`RB-11`: `ELQ-R121`..`ELQ-R132`):**
   - Prioritize *Memoria Rerum* (ordered beats) over rote memorization (`ELQ-R121`), anchor beats to spatial loci marked every 5th station (`ELQ-R122`), and reserve a loci wing for hostile Q&A (`ELQ-R124`).
   - Calibrate delivery to 125–145 WPM (`ELQ-R125`), use four deliberate pause types (`ELQ-R126`), lower volume on pivotal lines (`ELQ-R127`), annotate scripts with delivery score markup (`ELQ-R128`), and align gestures in the open power zone (`ELQ-R129`).

## TQR Execution (CLI, SDK & MCP)

```bash
tqr battery run eloquence-story-keynote --text "Draft keynote..." --json
tqr eloquence rules --rulebook RB-04 --rulebook RB-08 --rulebook RB-11
tqr eloquence audit --target-surface speech --intent inspire_storytell --text "Draft..."
tqr eloquence preserve --before "Draft..." --after "Revised..."
```

```python
from tqr import TQRClient

client = TQRClient()
bp = client.eloquence.plan(
    audience="general_conference",
    intent="inspire_storytell",
    usage_domain="keynote_storytelling",
    target_surface="speech",
)
```

## When NOT to Use

- Do **not** inject spoken theatrics, dramatic pauses, or stage gestures into written specs, runbooks, or READMEs (`ELQ-R132`).
- Do **not** use for peer-reviewed scientific manuscripts (`eloquence-scientific-manuscript`) or formal legal rebuttals (`eloquence-forensic-debate`).
