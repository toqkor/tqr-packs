---
type: Skill
name: publishing-craft
title: "Publishing Craft"
description: "Structure, edit, and audit technical prose, specs, runbooks, and agent responses using 4-quadrant Diataxis routing, 5 pre-AI prose laws, and 6 editorial house profiles via tqr_publishing_craft."
status: draft
tags: [tqr, skill, battery-doc-publishing]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Pre-AI Technical Publishing Craft & Pedagogy Skill

Apply classical pre-AI editorial standards to eliminate AI prose slop, enforce Diataxis register boundaries, and verify readability deterministically in English (`en`) and domain (`uk`).

## Quick Execution (CLI, Python SDK, MCP)

- **CLI (Battery Audit)**:
  ```bash
  tqr battery run publishing-craft --file path/to/doc.md --profile oreilly --language en
  tqr battery run publishing-craft --file path/to/doc_uk.md --profile domain --language uk
  tqr battery run publishing-craft --text "Draft markdown..." --json
  ```
- **Python SDK (`tqr`)**:
  ```python
  from tqr import TQRClient

  client = TQRClient()
  audit = client.batteries.run(
      "publishing-craft",
      text=draft_markdown,
      profile="pragprog",
      language="en",
  )
  ```
- **MCP Tool (`tqr_publishing_craft`)**:
  - `tqr_publishing_craft(text="<markdown>", profile="kr|oreilly|nostarch|pragprog|domain|ste", language="en|uk")`

---

## Workflow: From Draft to Publication-Grade Prose

1. **Route the Diataxis Quadrant**:
   - `spec-ste` -> `ste` (ASD-STE100 controlled English)
   - `reference` -> `kr` (K&R austerity)
   - `how-to` -> `pragprog` (step-receipts & rollback)
   - `explanation` -> `oreilly` / `nostarch` (mental models & worked labs)
   - Encyclopedic domain -> `domain`
   See [references/editorial-houses.md](references/editorial-houses.md) for house-by-house constraints.
2. **Enforce the 5 Prose Laws**:
   - **Friction-First Lead**: Open with the failure mode or constraint.
   - **Williams Old→New & Concrete Actors**: Put known context first, new payload at sentence end, real actors as subjects.
   - **Provost Rhythm**: Target sentence-length `sigma >= 3.5–5.5`.
   - **Concrete-Before-Abstract**: Zero `foo`/`bar`/`baz`; include **"When NOT to Use"**.
   - **Two-Track Epistemic Fidelity**: Separate verified facts from inferences; keep precise hedges.
3. **Run the Battery Gate**: Execute `tqr battery run publishing-craft` and fix all flagged nominalizations, banned placeholders, or cadence flats before delivery.

## When NOT to Use

- Do not run editorial prose rewrites on raw machine logs, `.qloom`/`.quipu` wire packets, or verbatim legal quotations.

## Canonical References

- **Standard**: `okf/standards/technical-publishing-and-pedagogy.md`
- **Rule**: `rules/technical-publishing-craft.md`
- **Runbook**: `RB-COG-12`
- **House Profiles**: [references/editorial-houses.md](references/editorial-houses.md)
