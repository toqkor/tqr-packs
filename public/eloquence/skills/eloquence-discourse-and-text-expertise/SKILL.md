---
type: Skill
name: eloquence-discourse-and-text-expertise
description: Perform forensic linguistic analysis, semantic-syntactic text expertise, Ukrainian Latinitas and orthography 2026 auditing, and anti-AI-slop verification across Ukrainian and English corpora.
skill_kind: workflow
freedom: medium
version: 1.0.0
status: stable
tags:
  - tqr
  - eloquence
  - discourse-analysis
  - text-expertise
  - linguistics
  - orthography-2026
  - anti-slop
  - stylistics
ccm_layer: eloquence
tqr_version: "2027.01.03"
generated:
  by: agent:elq-sdk-plugin
  at: "2026-12-15T10:35:00Z"
verified: []
stale_after: "2027-06-15"
---

# Skill: Eloquence Discourse & Text Expertise (`v1.0.0`)

## TQR Concept Contract

```yaml
routing:
  when:
    - discourse-analysis
    - text-expertise
    - forensic-linguistics
    - stylistics
    - orthography-2026
    - ukraine-calques
    - anti-slop
    - semantic-preservation
  reads:
    - domains/eloquence/rules/09-ukrainian-latinitas-euphony-and-antikantselearyt.md
    - domains/eloquence/rules/10-anti-ai-slop-and-synthetic-prose-firewall.md
    - domains/eloquence/skills/eloquence-discourse-and-text-expertise/references/forensic-linguistics-checklist.md
  tools: [read_file, write_file, edit_file, tqr_eloquence, tqr_eloquence_library_search, tqr_eloquence_check_freshness]
  artifact: optional
```

## 1. Core Discourse & Linguistic Expertise Invariants (`RB-09`, `RB-10`, `RB-12`)

1. **Edition & Freshness Gate:** Always run `tqr_eloquence_check_freshness` before citing any orthographic or bibliographic manual. Pre-2019 Ukrainian orthographies (`1993`, `2007`, `2012`, `2015`) are `historical_reference` superseded by **Ukrainian orthography 2026 (`§§ 1–168`)**; `HOST 7.1` is superseded by **DSTU 8302:2015**.
2. **Ukrainian *Latinitas* & Euphony (`RB-09`):** Enforce `u/v`, `i/y/ta`, `z/iz/zi` vocalic alternation; prefer verbal syntax over bureaucratic nominalizations (Kurylo, Antonenko-Davydovych, Ponomariv); eliminate Russianisms/calques (`yavlyayetsya`, `pryymaty uchast`, `na danyy moment`, `u yakosti`).
3. **Anti-AI-Slop Firewall (`RB-10`):** Detect and strip RLHF throat-clearing, hollow intensifiers (`delve`, `tapestry`, `game-changer`, `u suchasnomu sviti`), false antitheses (`It's not X, it's Y`), and unrequested filler conclusions.
4. **Discourse Cohesion & Semantic Preservation:** Verify theme-rheme progression (Williams), register consistency, and `verify_semantic_preservation` (zero fact/number/entity drift during rewrites).
5. **Context-Gated `ASD-STE100`:** Disabled for Ukrainian prose and narrative surfaces; active only for English technical procedures/specs (`docs_runbook`, `rfc_adr_memo`).

## 2. Execution Workflow

1. **Freshness & Corpus Grounding:** Query `tqr_eloquence_library_search` (`CAT-09`, `CAT-14`, `CAT-15`, `CAT-16`) with `include_historical=False` by default.
2. **Structural & Stylistic Audit:** Run `TqrClient().eloquence.audit(text, target_surface=..., language=...)` and `orthography` checks for Ukrainian text.
3. **Evidence Matrix:** Report findings with exact span, rule ID (`ELQ-R...` / `§`), severity, and minimal surgical replacement preserving author `Protect-List` terms.
