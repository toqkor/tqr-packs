---
type: Skill
name: eloquence-forensic-debate
title: "Eloquence Forensic Debate"
description: "Forensic oratory, cross-examination, classical 5+3 rhetorical canons, and formal-logic debate protocol combining eloquence-architect and evidence-review."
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
    - forensic-oratory
    - debate
    - cross-examination
    - rebuttal
    - formal-logic
    - status-causae
    - legal_forensic_brief
    - defend_rebut
  reads:
    - okf/standards/human-presentation-eloquence.md
    - domains/eloquence/rules/01-classical-canons-and-baroque-rhetoric.md
    - domains/eloquence/rules/02-forensic-oratory-cross-examination-and-speeches.md
    - domains/eloquence/rules/03-formal-logic-proofs-and-debate-protocol.md
    - domains/eloquence/logic/README.md
  tools: [read_file, write_file, edit_file, run_command, tqr_eloquence]
  computations:
    - tqr.eloquence.rules
    - tqr.eloquence.audit
    - tqr.eloquence.preserve
  artifact: optional
```

# Eloquence Sub-Skill: Forensic Debate (`eloquence-forensic-debate`)

Constructs, audits, and hardens forensic briefs, formal debates, cross-examination sequences, and high-stakes rebuttals using classical rhetoric (`RB-01`), forensic advocacy (`RB-02`), and Povarnin/Aristotle formal logic (`RB-03`).

## Hybrid Breeding Lineage

- **Offspring:** `hybrid_eloquence-architect_evidence-review` (`passed_gate: true`)
- **Parents:** `eloquence-architect` x `evidence-review`
- **Heterosis Score:** `2.286`
- **Emergent Capabilities:**
  - `Autonomous feedback loop: eloquence-architect_sensor_readme -> eloquence-architect_actuator_formats`
  - Combines classical *Inventio/Dispositio* structure with strict evidence-risk classification and deterministic boundary guards.

## Workflow (`RB-01`, `RB-02`, `RB-03`)

1. **Genus & Status Causae Lock (`RB-01`: `ELQ-R001`..`ELQ-R005`):**
   - Lock the rhetorical genus (judicial, deliberative, epideictic) before drafting (`ELQ-R001`).
   - Isolate the exact *status causae* (fact, definition, quality, or jurisdiction) (`ELQ-R002`).
   - Mine *Topica* across actor and matter (`ELQ-R003`), prioritizing extrinsic proofs over ornament (`ELQ-R004`) while balancing Ethos, Pathos, and Logos (`ELQ-R005`).
2. **Dispositio & Proof Sequencing (`RB-01`: `ELQ-R006`..`ELQ-R012`):**
   - Choose *Principium* or *Insinuatio* opening (`ELQ-R006`), keep *Narratio* brief and plausible (`ELQ-R007`), and cap *Partitio* to 3–5 pillars (`ELQ-R008`).
   - Order proofs in Nestorian sequence (`ELQ-R009`), steelman counter-arguments before refuting (`ELQ-R010`), place high-value insight in the *Clausula* (`ELQ-R011`), and enforce *Kairos* + *Vir Bonus* integrity (`ELQ-R012`).
3. **Forensic Advocacy & Cross-Examination (`RB-02`: `ELQ-R013`..`ELQ-R024`):**
   - Ask one fact per leading question (`ELQ-R013`), never ask an unanchored cross-exam question (`ELQ-R014`), and stop the inquiry the moment the point is won (`ELQ-R015`).
   - Translate abstract rules into concrete human stakes (`ELQ-R016`), open indictments with restraint (`ELQ-R017`), preempt major objections (`ELQ-R019`), expose principle-vs-reality gaps (`ELQ-R020`), and anchor civic critique in primary citations (`ELQ-R023`).
4. **Formal Logic & Debate Protocol (`RB-03`: `ELQ-R025`..`ELQ-R036`):**
   - Freeze the exact thesis (`ELQ-R025`), eliminate contradictions (`ELQ-R026`), enforce sufficient reason (`ELQ-R027`), define terms via genus and differentia (`ELQ-R028`), and use MECE classification (`ELQ-R029`).
   - Block thesis substitution (`ELQ-R031`), reject circular proofs (`ELQ-R032`), attack premises rather than motives (`ELQ-R033`), test rules via boundary-case *reductio ad absurdum* (`ELQ-R035`), and expose false dilemmas (`ELQ-R036`).

## TQR Execution (CLI, SDK & MCP)

```bash
tqr battery run eloquence-forensic-debate --text "Draft brief..." --json
tqr eloquence rules --rulebook RB-01 --rulebook RB-02 --rulebook RB-03
tqr eloquence audit --target-surface legal_forensic_brief --intent defend_rebut --text "Draft..."
tqr eloquence preserve --before "Draft..." --after "Revised..."
```

```python
from tqr import TQRClient

client = TQRClient()
bp = client.eloquence.plan(
    audience="legal_or_debate_panel",
    intent="defend_rebut",
    usage_domain="forensic_advocacy",
    target_surface="legal_forensic_brief",
)
```

## When NOT to Use

- Do **not** use for collaborative, trust-building negotiations where adversarial cross-examination destroys rapport (`eloquence-negotiation-dialogue`).
- Do **not** use for narrative keynotes (`eloquence-story-keynote`), conversion copy (`eloquence-persuasive-copy`), or machine-wire formats (`ELQ-R144`).
