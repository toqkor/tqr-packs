---
type: Rule
title: "Social Media Post Eloquence Rules & Pre-AI Craft"
description: "Hook-first rules, story/value anatomy, quantitative metrics, and anti-slop laws for social media posts and threads."
tags: [eloquence, social-media, storytelling, rules, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# Social Media Post Eloquence Rules & Pre-AI Craft

## Friction-First Purpose
A social feed is a zero-obligation environment: readers scroll past in 1.5 seconds unless the opening line creates immediate tension, surprise, or concrete utility. Great social writing is not engagement-baiting hype; it is compressed clarity—one earned insight, told through a specific scene or data point, in a voice unmistakably owned by a human.

## Diátaxis Quadrant & House Profile
- **Diátaxis Quadrant:** Persuasive Narrative / Micro-Essay (Explanation or field lesson compressed for feed scanning).
- **House Profile:** `oreilly` (clear insight + concrete takeaway) blended with `pragprog` (practitioner voice, zero marketing fluff).

## Structural Anatomy
1. **Scroll-Stopping Hook (Line 1, <= 12 words):** A specific tension, counter-intuitive observation, or concrete result—never a generic platitude.
2. **Bridge / Context (1–2 lines):** Why this moment or problem matters to the reader right now.
3. **Core Story or Evidence (3–6 short lines):** One concrete scene, number, or before/after contrast (`show, don't preach`).
4. **Distilled Takeaway (1–2 lines):** The transferable lesson or principle the reader keeps.
5. **Low-Friction Close (Optional, 1 line):** A genuine question or link—no forced `Agree?` / `Thoughts?` engagement farming.

## Quantitative Metrics Table

| Metric | Target Range | Hard Ceiling | Notes |
| :--- | :--- | :--- | :--- |
| **Total Word Count** | 60–180 words | 280 words | Long essays belong in `article` with a 120-word social teaser |
| **Hook (Line 1) Limit** | 6–12 words | 15 words | Must fit cleanly before the mobile `See more` fold (~140 chars) |
| **Paragraph Length** | 1–2 lines | 3 lines | Mobile screens turn 5-line paragraphs into unreadable blocks |
| **Sentence Length `stddev`** | 5.0–9.0 words | >= 4.0 words | Contrast 4-word punches with 16-word narrative lines |
| **Emoji / Hashtag Budget** | 0–2 total | 3 max | Zero inline emoji bullet walls; hashtags only if platform requires |

## Pre-AI Craft Laws (`EN` & `UK`)

1. **Earn the Fold / Zaroby klik «Chytaty dali»:** The first 12 words decide whether anyone reads line 3. Open in the middle of a concrete moment or surprising fact, never with a slow throat-clear.
2. **One Idea Per Post / Odna ideya — odyn post:** Resist cramming three lessons into one post. As Chris Anderson teaches for TED, a single clear throughline travels farther than a laundry list.
3. **Specifics Over Adjectives / Konkretyka zamist prykmetnykiv:** Replace `amazing results` and `incredible team` with `cut build time from 14m to 90s` or `3 lines of Python`.
4. **SUCCESs Filter (Heath & Heath) / Filtr chipkosti:** Make the post Simple, Unexpected, Concrete, Credible, Emotional (human stakes), and Story-driven.
5. **Vary Sentence Rhythm / Kontrast rytmu rechen:** Pair a 18-word setup with a 4-word landing. Monotonous 15-word sentences read like synthetic copy.
6. **Own the Flaw or Doubt / Chesna vrazlyvist:** Pre-AI human posts admit what broke, what surprised the author, or what remains uncertain—synthetic posts sound relentlessly triumphant.
7. **Zero Engagement-Bait Closers / Zhodnoho shtuchnoho «A vy yak hadayete?»:** End on the sharpest line or a genuine, specific question—not a formulaic CTA.

## Anti-Patterns & Banned AI Slop

| Anti-Pattern / Banned Phrase | Why It Fails | Pre-AI Replacement |
| :--- | :--- | :--- |
| `🚀 Thrilled to announce...` / `Radyy podilytysya neymovirnoyu novynoyu!` | Instant LinkedIn/LLM cliché; signals self-congratulation | Lead with what changed for the user: `We just open-sourced...` |
| `Here's what nobody tells you about... 🧵👇` | Manufactured clickbait hype | State the actual observation in plain words |
| `In today's fast-paced digital landscape...` / `U suchasnomu dynamichnomu sviti...` | Empty throat-clearing that burns the fold | Delete completely; start with sentence 2 |
| `Game-changer`, `delve`, `unlock`, `tapestry`, `elevate` | High-frequency LLM markers | Plain verbs and nouns (`cut`, `fix`, `show`, `method`) |
| `1️⃣ ... 2️⃣ ... 3️⃣ ...` emoji-bullet bro-etry | Visual spam associated with automated growth-hackers | Clean prose or standard `-` / `1.` lists without emoji clutter |
| `Agree? Thoughts? 👇` | Hollow engagement farming | End on the insight, or ask one real technical question |

## When NOT to Use
- **Internal operational updates or team blockers:** Use `slack_messengers` or `email`.
- **Deep technical tutorials, benchmarks, or nuanced essays (> 300 words):** Publish in `article` or `github_readme`, then share a concise takeaway post linking to it.
- **Formal policy, legal, or contractual notices:** Use `email` or `rfc_adr_memo`.

## Pre-Send Quality Checklist
- [ ] Does Line 1 (<= 15 words) hook the reader before the `See more` fold without clickbait?
- [ ] Does the post focus on one single idea with at least one concrete detail or number?
- [ ] Is sentence length varied (`stddev >= 4.0`) with paragraphs <= 2–3 lines?
- [ ] Are all LLM clichés (`thrilled to announce`, `game-changer`, `delve`, emoji walls) stripped?
- [ ] Does the ending feel earned rather than engagement-baited?
