---
type: Skill
name: eloquence-voice-ghostwriter
title: "Eloquence Voice Ghostwriter"
description: "Voice-DNA preserving ghostwriter and anti-slop editor for essays, books, speeches, and social storytelling, combining protect-lists, Provost burstiness, and Elements of Style plainness."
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
    - ghostwriter
    - voice-dna
    - essay
    - storytelling
    - article
    - book
    - social_media_post
    - inspire_storytell
  reads:
    - okf/standards/human-presentation-eloquence.md
    - domains/eloquence/references/human_writing_and_anti_ai_skills_guide.md
    - domains/eloquence/practices_and_examples/README.md
    - domains/eloquence/personas/maintainer/domain_style_registry.json
  tools: [read_file, write_file, edit_file, run_command, tqr_eloquence]
  artifact: optional
```

# Eloquence Sub-Skill: Voice-DNA Ghostwriter (`eloquence-voice-ghostwriter`)

Transform stiff or synthetic drafts into unmistakable human prose for essays, books, keynotes, and social stories while preserving the author's lexical fingerprint.

## Core Principles (`anti-slop` + `no-ai-slop` + `Elements of Style` + Provost)

1. **Voice-DNA `protect_terms`:** Before editing, extract the author's signature idioms, recurring metaphors, and technical terms, and pass them via `protect_terms` so automated anti-slop passes never flatten authentic voice (for `maintainer`, resolve any of the 6 registers — `blog_social`, `popular`, `pop_science`, `scientific_research`, `scientific_academic`, `encyclopedic_domain` — via `tqr.eloquence.personas`).
2. **Two-Mode Discipline (`detect` vs `edit`):** When auditing a user's draft, quote offending AI tells (`"Here's the thing:"`, `"It's not X. It's Y."`, `"The future isn't coming..."`) before rewriting.
3. **Ban Second-Order "Casual Bro" Slop:** Never replace corporate RLHF filler with synthetic social-media tics (`"Look,"`, `"Wild, right?"`, `"Let that sink in."`, `"Full stop."`).
4. **Provost Cadence & Plainness:** Mix crisp 4–8 word punches with 18–26 word explanatory arcs (`sentence_len_sigma >= 3.2`). Prefer concrete nouns and sensory verbs over abstract ornament (Strunk & White / Paul Graham).
5. **Tension -> Turn -> Throughline:** Open in a specific scene or friction point; lock one core throughline (`<= 15` words).

## TQR Execution (CLI, SDK & MCP)

```bash
PYTHONPATH=~/.config/tqr python3 \
  scripts/human_prose_linter.py \
  --file draft.md --protect-term "quipu" --json
tqr battery run eloquence-voice-ghostwriter --text "Draft essay..."
```

## When NOT to Use

- **NEVER** apply `ASD-STE100` 20-word procedural caps to essays, books, speeches, or narrative prose (`ste100_policy.applicable == False`).
- Do **not** invent anecdotes or quote fabricated people/metrics to simulate "human color."
