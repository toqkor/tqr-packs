---
type: Skill
name: eloquence-storytelling-dramaturgy
title: "Eloquence Storytelling Dramaturgy"
description: "Design compelling narrative arcs, value-charge scene turns, 5-Second Moments, and Resonate Sparklines grounded in Aristotle Poetics, McKee, Snyder, Chubbuck, Dicks, and Duarte."
status: draft
tags: [tqr, skill, eloquence]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Skill: Eloquence Storytelling & Dramaturgy (`v1.0.0`)

## TQR Concept Contract

```yaml
routing:
  when:
    - storytelling
    - dramaturgy
    - narrative-conflict
    - scene-turn
    - five-second-moment
    - sparkline
    - keynote-arc
    - mcKee
    - snyder
  reads:
    - domains/eloquence/rules/04-storytelling-dramaturgy-and-keynote-arcs.md
    - domains/eloquence/rules/13-storytelling-dramaturgy-and-narrative-conflict.md
    - domains/eloquence/skills/eloquence-storytelling-dramaturgy/references/dramaturgy-frameworks.md
  tools: [read_file, write_file, edit_file, tqr_eloquence, tqr_eloquence_library_search]
  artifact: optional
```

## 1. Core Dramaturgical Invariants (`RB-04`, `RB-13`, `ELQ-R145..R156`)

1. **Value-Charge Scene Polarity (McKee):** Every scene MUST turn the protagonist's value charge (`+ -> -` or `- -> +`). A scene with no polarity flip is exposition, not drama; cut or merge it.
2. **Inciting Incident & Save the Cat Beats (Snyder):** Anchor the opening image, theme stated, catalyst, debate, midpoint reversal, "All Is Lost" dark night, and finale synthesis.
3. **Active Scene Objective & Obstacle (Chubbuck):** Replace passive mood verbs with concrete playable objectives, obstacles, and tactics (Substitution, Inner Objects, Beats).
4. **The 5-Second Moment (Dicks *Storyworthy*):** Every personal or keynote story converges on one singular, irreversible 5-second realization where belief or identity shifts; start as close to the opposite state as possible.
5. **Resonate Sparkline (Duarte):** Alternate "What Is" (status quo) with "What Could Be" (desired future) across rising stakes, ending on a concrete New Bliss call to action.
6. **Three-Act Causality (Aristotle *Poetics*):** Connect beats with *"therefore / but"* rather than *"and then"*; enforce *Peripeteia* (reversal) + *Anagnorisis* (recognition).

## 2. Execution Workflow

1. **Query Corpus:** Call `tqr_eloquence_library_search(query="storytelling conflict", category="CAT-04")` or `CAT-03` for primary dramaturgy passages.
2. **Lock Throughline & 5-Second Moment:** State the single-sentence transformation (`Before -> Turning Point -> After`).
3. **Map Scene Turns:** Verify every section/scene has an explicit `Objective`, `Obstacle`, `Conflict Turn`, and `Value Charge` delta.
4. **Audit Cadence & Conflict:** Run `TQRClient().eloquence.audit(draft, target_surface="speech" | "article" | "book")` and verify narrative-conflict hints pass.
