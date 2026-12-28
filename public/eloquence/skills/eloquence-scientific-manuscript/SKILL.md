---
type: Skill
name: eloquence-scientific-manuscript
title: "Eloquence Scientific Manuscript"
description: "Scientific and encyclopedic manuscript editor combining Kristin Sainani's 6-pass Writing in the Sciences method, IMRaD claim-to-evidence alignment, and strict epistemic hedge preservation."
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
    - scientific-writing
    - research-paper
    - imrad
    - abstract
    - literature-review
    - grant-proposal
    - scientific_reviewer
    - science_encyclopedia
  reads:
    - okf/standards/human-presentation-eloquence.md
    - domains/eloquence/logic/README.md
    - domains/eloquence/worldview/README.md
  tools: [read_file, write_file, edit_file, run_command, tqr_eloquence]
  artifact: optional
```

# Eloquence Sub-Skill: Scientific Manuscript (`eloquence-scientific-manuscript`)

Edit peer-reviewed papers, abstracts, grant proposals, and encyclopedic syntheses using Kristin Sainani's 6-pass method (*Writing in the Sciences*), `AIScientists-Dev/academic-humanizer`, and `K-Dense-AI` evidence provenance.

## Critical Invariant: Epistemic Hedges Are Content

- **NEVER** delete epistemic probability hedges (`may`, `might`, `suggests`, `is consistent with`, confidence intervals, sample-size caveats) when stripping AI fluff.
- **ALWAYS** strip performative throat-clearing hedges (`"It is important to note that"`, `"Interestingly,"`, `"It is worth mentioning that"`).

## Sainani 6-Pass Manuscript Workflow

1. **Pass 1 — Cut Clutter & Dead Weight:** Delete empty openers (`"In recent years, X has garnered significant attention"`), redundant adverbs, and significance inflation (`pivotal`, `groundbreaking`, `paradigm shift`).
2. **Pass 2 — Revive Smothered Verbs (Nominalizations):** Convert zombie noun stacks back into active verbs (`"performed an assessment of"` -> `"assessed"`, `"showed an inhibition of"` -> `"inhibited"`).
3. **Pass 3 — Active Subject–Verb Proximity:** Keep the grammatical subject and main verb close; prefer active voice when the actor clarifies responsibility, and reserve passive voice only when the object/method is the true focus.
4. **Pass 4 — Terminology & Number Rigor:** Use one consistent term per concept (zero synonym rotation for technical variables). Report exact effect sizes, sample sizes (`n`), and deltas instead of vague quantifiers (`"significantly improved"`).
5. **Pass 5 — IMRaD Claim-to-Evidence Alignment:** Verify every claim in *Results* and *Discussion* maps to an observed metric, figure, or verified citation (`domains/eloquence/logic/` + `worldview/`).
6. **Pass 6 — Paragraph & Abstract Flow:** Lead each paragraph with its topic sentence; frame conclusions as `Evidence -> Mechanism -> Limitation / Implication`.

## TQR Execution (CLI, SDK & MCP)

```bash
tqr battery run eloquence-scientific-manuscript --text "Draft abstract..." --json
tqr eloquence audit --target-surface research --audience scientific_reviewer --text "Draft..."
```

```python
from tqr import TQRClient

client = TQRClient()
bp = client.eloquence.plan(
    audience="scientific_reviewer",
    intent="synthesise_research",
    usage_domain="science_encyclopedia",
    target_surface="research",
)
```

## When NOT to Use

- Do **not** apply `ASD-STE100` 20-word procedural caps or casual-blog fragments (`"Look,"`, `"Wild, right?"`) to scientific manuscripts.
- Do **not** use for operational SRE runbooks (`asd-ste100`) or conversion landing pages (`eloquence-persuasive-copy`).
