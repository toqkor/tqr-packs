---
type: Skill
name: eloquence-persuasive-copy
title: "Eloquence Persuasive Copy"
description: "Scientific copywriting, Schwartz awareness stages, visual Assertion-Evidence slides, and Pyramid Principle memos combining eloquence-architect and publishing-craft."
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
    - copywriting
    - persuasive-copy
    - landing-page
    - awareness-stages
    - assertion-evidence
    - pyramid-principle
    - presentation-slides
    - scqa
    - persuade_decide
  reads:
    - okf/standards/human-presentation-eloquence.md
    - domains/eloquence/rules/06-scientific-copywriting-and-awareness-stages.md
    - domains/eloquence/rules/07-visual-rhetoric-assertion-evidence-and-slides.md
    - domains/eloquence/targets/README.md
  tools: [read_file, write_file, edit_file, run_command, tqr_eloquence]
  computations:
    - tqr.eloquence.rules
    - tqr.eloquence.audit
    - tqr.eloquence.preserve
  artifact: optional
```

# Eloquence Sub-Skill: Persuasive Copy & Visual Rhetoric (`eloquence-persuasive-copy`)

Engineers evidence-led landing pages, executive decks, and SCQA proposals by pairing scientific copywriting (`RB-06`) with Assertion-Evidence visual rhetoric and the Pyramid Principle (`RB-07`).

## Hybrid Breeding Lineage

- **Offspring:** `hybrid_eloquence-architect_publishing-craft` (`passed_gate: true`)
- **Parents:** `eloquence-architect` x `publishing-craft`
- **Heterosis Score:** `2.232`
- **Emergent Capabilities:**
  - `Autonomous feedback loop: eloquence-architect_sensor_readme -> eloquence-architect_actuator_formats`
  - Unites rhetorical planning with editorial publishing-craft boundary checks and audit gates.

## Workflow (`RB-06`, `RB-07`)

1. **Scientific Copywriting & Awareness Calibration (`RB-06`: `ELQ-R061`..`ELQ-R072`):**
   - Replace unproven superlatives with specific verified facts (`ELQ-R061`).
   - Match the lead to the reader's exact Awareness Stage (1–5) (`ELQ-R062`) and enter the conversation already happening in the reader's mind (`ELQ-R070`).
   - Back every benefit claim with a concrete *"Reason Why"* (`ELQ-R063`), state one falsifiable differentiator (`ELQ-R064`), and anchor claims in tested Before/After deltas (`ELQ-R069`).
   - Make every headline deliver concrete value (`ELQ-R065`), engineer Sentence 1 to pull into Sentence 2 (`ELQ-R066`), apply SUCCESs (`ELQ-R067`), and state explicit limitations (`ELQ-R072`).
2. **Visual Rhetoric, Slides & Pyramid Principle (`RB-07`: `ELQ-R073`..`ELQ-R084`):**
   - Lead with the governing answer before supporting branches (`ELQ-R076`) and frame complex proposals with SCQA (`ELQ-R077`).
   - Write slide headlines as full-sentence assertions (`<= 12–15` words, `ELQ-R073`), replace bullet walls with visual evidence (`ELQ-R074`), and keep one core claim per slide at `>= 24pt` (`ELQ-R081`).
   - Frame results as `Evidence -> Mechanism -> Human Takeaway` (`ELQ-R078`), use Markdown tables for `>= 3` parallel trade-offs (`ELQ-R079`), use directed diagrams for state flows (`ELQ-R082`), and ban decorative emoji bullets (`ELQ-R084`).
3. **Smartphone-First Social Announcement Posters (4:3 `1200x900` @2x):**
   - Enforce a hard mobile legibility floor: `minComputedFontSize >= 22px` across every visible text node (`0` micro-badges, drafting rulers, side bullet boxes, or fine-print footnotes).
   - Cap visible copy at `<= 38` words across 3 pillars only: idea title, visual Before->After demonstration (avoiding pushy direct ads or cliches such as `"on the fly"`), and author + entry URL.
   - Use crisp non-beige luminous palettes (`>= 4.5:1` WCAG AA contrast), `>= 48px` outer margins, `>= 48px` clearance around any seasonal/symbolic vector accents, and visually inspect a downsampled `375px`-wide smartphone-feed preview before delivery.

## TQR Execution (CLI, SDK & MCP)

```bash
tqr battery run eloquence-persuasive-copy --text "Draft landing..." --json
tqr eloquence rules --rulebook RB-06 --rulebook RB-07
tqr eloquence audit --target-surface presentation --intent persuade_decide --text "Draft..."
tqr eloquence preserve --before "Draft..." --after "Revised..."
```

```python
from tqr import TQRClient

client = TQRClient()
bp = client.eloquence.plan(
    audience="decision_maker",
    intent="persuade_decide",
    usage_domain="product_and_executive",
    target_surface="presentation",
)
```

## When NOT to Use

- Do **not** use for peer-reviewed scientific manuscripts where conversion hooks distort neutral reporting (`eloquence-scientific-manuscript`).
- Do **not** use for courtroom cross-examination (`eloquence-forensic-debate`) or plain-language structural editing (`eloquence-plain-language-ia`).
