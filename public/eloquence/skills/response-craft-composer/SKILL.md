---
name: response-craft-composer
type: Skill
description: Compose pre-AI, zero-slop engineering and educational responses in UK or EN using tqr_engineering_advisor, tqr_cs_se_lexicon, and tqr_publishing_craft.
tags:
  - tqr
  - response-craft
  - diataxis
  - technical-writing
  - ukrainian
  - english
  - pedagogy
ccm_layer: core-skills
version: 1.0.0
status: stable
verified:
  - { by: "human:maintainer", at: "2026-11-28T23:30:00Z" }
stale_after: "2027-05-29"
tqr_version: "2026.11.29"
---

# Response Craft Composer Skill

Generic AI answers bury the answer under throat-clearing, vague abstractions, and uniform sentence cadence. Use this skill to structure, draft, and gate engineering and educational responses in English (`en`) or Ukrainian (`uk`) with pre-AI editorial rigor.

## Quick Execution (CLI, Python SDK, MCP)

- **CLI**:
  ```bash
  tqr advise --topic "outbox idempotency" --language en --json
  tqr battery run publishing-craft --file draft_response.md --profile pragprog --language en
  tqr battery run publishing-craft --file draft_uk.md --profile editorial_corpus --language uk
  ```
- **Python SDK (`tqr`)**:
  ```python
  from tqr import TqrClient

  client = TqrClient()
  advice = client.batteries.run("engineering-advisor", topic="outbox idempotency", language="en")
  audit = client.batteries.run(
      "publishing-craft",
      text=draft_response,
      profile="oreilly",
      language="en",
  )
  ```
- **MCP Tools**:
  - `tqr_engineering_advisor(query="<problem>", language="en|uk")` — retrieve domain-grounded engineering patterns and failure modes.
  - `tqr_cs_se_lexicon(term="<concept>", language="en|uk")` — verify exact canonical terminology in EN/UK (avoiding calques).
  - `tqr_publishing_craft(text="<draft>", profile="kr|oreilly|nostarch|pragprog|editorial_corpus|ste", language="en|uk")` — enforce Diataxis quadrant, prose laws, and cadence.

---

## 5-Step Response Composition Workflow

1. **Classify the Archetype & Diataxis Quadrant**:
   Select one primary archetype from [references/archetype-templates.md](references/archetype-templates.md):
   - *Diagnosis / Postmortem* -> `kr` or `pragprog`
   - *How-To / Migration Runbook* -> `pragprog`
   - *Architecture / Concept Explanation* -> `oreilly` or `nostarch`
   - *Normative Spec / Controlled Procedure* -> `ste`
   - *Ukrainian Encyclopedic / Academic* -> `editorial_corpus`
2. **Ground Facts & Terminology First**:
   - Call `tqr_engineering_advisor` for concrete mechanisms, invariants, and trade-offs.
   - Call `tqr_cs_se_lexicon` when authoring in `uk` (or bilingual `uk`/`en`) so terms like *konkurentnist*, *idempotentnist*, or *zvorotnyy tysk* match canonical usage rather than literal machine translation.
3. **Draft with the 5 Pre-AI Prose Laws**:
   - **Friction-First Lead**: Open with the failure mode, bottleneck, or constraint—never "Certainly! Here is..."
   - **Williams Old→New**: Place shared context at the start of each sentence and the new technical payload at the end; make concrete actors (the scheduler, the socket, the parser) the grammatical subjects.
   - **Provost Cadence**: Vary sentence length (`sigma >= 3.5`)—pair crisp 7-word claims with 22-word causal explanations.
   - **Concrete-Before-Abstract**: Anchor every pattern in a real symbol, command, or failure receipt before generalizing.
   - **Two-Track Epistemic Separation**: Separate observed facts (file paths, exit codes, measurements) from inferred causes.
4. **Include "When NOT to Use"**:
   Every recommendation or pattern must state at least one boundary condition where applying it causes harm or unnecessary complexity.
5. **Run the Publishing Craft Gate**:
   Execute `tqr battery run publishing-craft --profile <house> --language <en|uk>` (or `tqr_publishing_craft`) and resolve all flagged nominalizations, filler openers, and cadence flats before sending.

## When NOT to Use

- Do not wrap a single-line factual lookup (e.g., an exit code or CLI flag) in multi-section essay scaffolding; answer directly in two sentences.
- Do not rewrite verbatim legal text, raw machine logs, or `.qloom`/`.quipu` wire payloads.

## References

- **Archetype Templates (EN & UK)**: [references/archetype-templates.md](references/archetype-templates.md)
- **Publishing Craft Gate**: `../publishing-craft/SKILL.md`
- **Editorial Houses**: `../publishing-craft/references/editorial-houses.md`
