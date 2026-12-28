---
type: Reference
title: "Personal Note — Target Surface Contract (`personal_note`)"
description: "Extended canonical target specification for 1:1 personal notes, mentorship guidance, close-trust letters, and peer coaching grounded in pre-AI human voice and Buber/Rogers dialogue principles."
tags: [eloquence, targets, personal_note, mentorship, dialogue, pre-ai, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: L2
x-tqr-version: "2027.01.03"
---

# Personal Note (`targets/personal_note/`)

**Spine:** High-trust human specificity over corporate ceremony. A personal note earns connection through one concrete shared detail, honest stance, and zero artificial politeness theater.

---

## Purpose & Audience Calibration

- **Primary Audiences:** `close_friend`, `peer_colleague`, mentee, or long-term collaborator (`personal_mentorship`).
- **Primary Intents:** `inspire_storytell`, `inform_explain`, `review_critique` (1:1 coaching), gratitude, or candid check-in.
- **Diátaxis / House Profile:** `explanation` / `oreilly` (conversational living register, zero bureaucratic distance).
- **Canonical Pairing:** Pairs with [`../../delivery/README.md`](../../delivery/README.md) (conversational cadence) and [`../../rules/05-negotiation-tactical-empathy-and-dialogue.md`](../../rules/05-negotiation-tactical-empathy-and-dialogue.md) (Buber *I-Thou*, Rogers active listening).

---

## Structural Anatomy

1. **Direct Human Opening (1 sentence):** Name the person (in Ukrainian, mandatory vocative case — *klychnyy vidminok*: *«Oleno»*, *«Tarase»*) and anchor immediately on a concrete shared observation, moment, or event.
2. **Core Thought or Observation (1–3 short paragraphs):** One main idea, reflection, or candid piece of feedback. Separate observed behavior from interpretation; never hide critique inside a fake compliment sandwich.
3. **Specific Appreciation or Forward Path (1–2 sentences):** Name exact impact or offer one concrete, low-pressure next step.
4. **Natural Sign-Off:** Simple human closing without corporate boilerplate (*no* «Z povahoyu ta spodivannyam na plidnu spivpratsyu» to a close peer).

---

## Quantitative Metrics Contract (`target_linter.py`)

| Metric | Target Range | Hard Bound | Rationale |
| :--- | :---: | :---: | :--- |
| **Word count** | `40–350` words | `25–600` words | Long enough for specificity; short enough to read in one sitting |
| **Sentence rhythm (`stddev`)** | `>= 2.2` | `>= 2.0` | Conversational burstiness prevents stiff robotic cadence |
| **Corporate / AI clichés** | `0` | `0` | Phrases like *"I hope this finds you well"* destroy personal authenticity |
| **Vocative case (UK)** | `100%` | `100%` | *«Pryvit, Oleksiyu»*, never nominative *«Pryvit, Oleksiy»* |

---

## Pre-AI Craft Laws (`EN` & `UK`)

1. **Name One Concrete Detail:** Replace *"Thanks for your great help"* with *"Your catch on the race condition at line 142 saved us a Friday rollback."*
2. **Drop Throat-Clearing Openers:** Start with the actual human reason you are writing; cut *"Just reaching out to..."* and *"I wanted to take a moment to..."*.
3. **Preserve Psychological Safety in Mentorship:** State what you observed, why it matters, and one actionable option—never label the person's character (Carl Rogers).
4. **Ukrainian Living Intonation:** Prefer natural verbs (*dyakuyu, shcho pidkhopyv*; *radzhu hlyanuty*) over bureaucratic nominalizations (*vyslovlyuyu vdyachnist za nadane spryyannya*).

---

## Anti-Patterns & Banned AI Slop

- **Greeting Theater:** *"I hope this note finds you well in these busy times."*
- **Hollow Superlatives:** *"You are truly an inspiring game-changer and rockstar!"*
- **Passive-Aggressive Cushioning:** Burying critical feedback under four lines of vague flattery.
- **Template Leakage:** Generic phrases that could be pasted verbatim to any stranger without changing a single word.

---

## When NOT to Use

Do **not** use `personal_note` for formal executive approvals (use [`../executive_brief/README.md`](../executive_brief/README.md)), legal/HR records (use [`../legal_forensic_brief/README.md`](../legal_forensic_brief/README.md)), public articles (use [`../article/rules.md`](../article/rules.md)), or binding technical RFCs (use [`../rfc_adr_memo/rules.md`](../rfc_adr_memo/rules.md)).

## References

- [`../README.md`](../README.md) — Target Routing Matrix (17 surfaces).
- [`../../rules/05-negotiation-tactical-empathy-and-dialogue.md`](../../rules/05-negotiation-tactical-empathy-and-dialogue.md) — Dialogue, empathy, and *I-Thou* rules (`ELQ-R049..R060`).
- [`../../rules/09-ukrainian-latinitas-euphony-and-antikantselearyt.md`](../../rules/09-ukrainian-latinitas-euphony-and-antikantselearyt.md) — Ukrainian vocative case, euphony, and living syntax.
