---
type: Rule
title: "Slack & Messengers Eloquence Rules & Pre-AI Craft"
description: "Async-first rules, SBAR/no-hello anatomy, quantitative metrics, and pre-AI craft laws for Slack, Teams, and Telegram."
tags: [eloquence, slack, messengers, async, rules, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# Slack & Messengers Eloquence Rules & Pre-AI Craft

## Friction-First Purpose
Chat platforms reward speed over thought, turning team channels into noisy interrupt streams. A disciplined async message eliminates back-and-forth ping-pong by packing the context, decision, or question into one self-contained, threadable block—so a teammate in another timezone can act without asking three clarifying questions.

## Diátaxis Quadrant & House Profile
- **Diátaxis Quadrant:** Operational Coordination / Async Handoff.
- **House Profile:** `pragprog` (concise, self-contained engineering clarity; zero ceremony).

## Structural Anatomy
1. **Signal Tag + One-Line Summary:** `[Question]`, `[Blocker]`, `[FYI]`, or `[Decision]` + bold 1-line headline so channel scanners know if action is needed.
2. **SBAR Context (2–4 lines):** Situation + what you already checked/tried (prevents duplicate troubleshooting).
3. **Structured Evidence / Options:** Compact bullet list or 1–3 code/error lines (use a thread or snippet for logs > 5 lines).
4. **Explicit Ask & Urgency:** Who is tagged (`@name` only when needed), what decision is requested, and by when.

## Quantitative Metrics Table

| Metric | Target Range | Hard Ceiling | Notes |
| :--- | :--- | :--- | :--- |
| **Total Word Count** | 25–80 words | 140 words | Longer updates belong in a doc/issue with a 3-line summary |
| **Opener / Hook Limit** | 1 line (<= 15 words) | 20 words | Must state topic + ask without `Hi` + wait |
| **Lines per Message** | 2–6 lines | 10 lines | Details go into the thread reply, not the main channel |
| **Sentence Length `stddev`** | 3.5–7.0 words | >= 3.0 words | Mix 5-word asks with 12–16 word context sentences |
| **Message Splits** | 1 single message | 1 message | Never send 6 consecutive 3-word pings (`ping-flooding`) |

## Pre-AI Craft Laws (`EN` & `UK`)

1. **No Bare "Hello" (`nohello`) / Zhodnykh holykh «Pryvit, ty tut?»:** Never send a greeting alone and wait for a reply. Combine greeting + full question in one message so the recipient can answer asynchronously.
2. **One Message, Not Five Pings / Odne povidomlennya zamist p'yaty pinhiv:** Draft the whole thought (Shift+Enter) before hitting Send. Five separate lines trigger five notifications and fragment context.
3. **Thread Discipline / Dystsyplina trediv:** Keep top-level channel messages scannable; put follow-up discussion, stack traces, and side debates inside the thread.
4. **Show Your Homework (MCVE) / Pokazhy, shcho vzhe pereviryv:** Before asking for help, state what you expected, what happened, and what you already tried (`minimal reproducible context`).
5. **Explicit Urgency & Channel Hygiene / Yavna terminovist i vybir kanalu:** Default to public project channels over DMs so knowledge stays searchable; reserve `@channel` / `@here` strictly for production outages or time-critical blockers.
6. **Close the Loop / Zakryvay tsykl:** When a thread resolves a bug or decision, post a 1-line `Resolved:` or link the PR/ticket so future readers do not guess the outcome.
7. **Tone Check Without Nonverbal Cues / Perevirka tonu bez mimiky:** Text strips facial expression. Avoid ALL CAPS, ambiguous sarcasm, or terse one-word rejections without a brief reason.

## Anti-Patterns & Banned AI Slop

| Anti-Pattern / Banned Phrase | Why It Fails | Pre-AI Replacement |
| :--- | :--- | :--- |
| `Hey, quick question` (then waiting) | Forces an unnecessary synchronous round-trip | `Hey! Quick question on auth timeout: should we set 15s or 30s in staging?` |
| `Ping-flooding` (6 rapid-fire messages) | Spams notifications and breaks thread replies | Combine into 1 structured message with Shift+Enter |
| `@channel` for non-urgent updates | Interrupts dozens of people in deep work | Post in channel without `@channel`; tag only the 1–2 owners |
| `Just circling back on this!` / `Pidnimayu tred!` (with zero new info) | Adds noise without helping the recipient act | `Bumping before 16:00 deploy—do we have a go on option B?` |
| LLM-style essay in Slack (`Let's unpack...`, `In summary, we should leverage...`) | Too verbose for chat; nobody reads 300-word Slack walls | 3 bullets + 1-line link to the doc |

## When NOT to Use
- **Formal external commitments, contracts, or vendor approvals:** Use `email` for auditable external records.
- **Architectural specs, postmortems, or policy proposals:** Write in `rfc_adr_memo` or `docs_runbook` and drop a 3-line summary link in Slack.
- **High-emotion conflict or sensitive HR feedback:** Move immediately to a live voice/video call.
- **Public announcements or marketing:** Use `social_media_post` or `article`.

## Pre-Send Quality Checklist
- [ ] Is the entire message self-contained in a single send (no bare `Hi` or ping-flooding)?
- [ ] Does the first line state the topic and whether action/decision is needed?
- [ ] Did I include what I already checked/tried (for help requests)?
- [ ] Are logs or long details moved to a thread or link?
- [ ] Are `@mentions` and `@here`/`@channel` limited to people who must act?
