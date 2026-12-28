---
type: Rule
title: "Email Eloquence Rules & Pre-AI Craft"
description: "Target-specific rules, BLUF anatomy, quantitative metrics, and pre-AI craft laws for high-signal professional and personal email."
tags: [eloquence, email, rules, bluf, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# Email Eloquence Rules & Pre-AI Craft

## Friction-First Purpose
An email competes with 80+ unread messages in a reader's inbox. Its job is not to narrate how hard you thought about the topic; its job is to earn a three-second scan, state the decision or request in the first two lines, and make the next action effortless. Respecting the recipient's time is the highest form of professional courtesy.

## Diátaxis Quadrant & House Profile
- **Diátaxis Quadrant:** Action-Oriented / Decision Reference (How-to request or operational decision record).
- **House Profile:** `pragprog` (direct, zero-fluff engineering clarity) paired with `oreilly` (scannable hierarchy and explicit context).

## Structural Anatomy
1. **Subject Line (Action + Topic + Constraint):** `[Action/Decision] Topic — Deadline/Scope` (e.g., `Approve Q3 API budget ($12k) by Thu 16:00`).
2. **Salutation (Matched Register):** Brief and proportional (`Hi Olena,` / `Vitayu, Oleno,`). Skip ceremonial preambles.
3. **BLUF Opener (1–2 sentences):** State the ask, decision, or core update immediately—before background.
4. **Context & Options (Scannable Block):** 2–4 short bullets or a compact comparison table; max 3 lines per paragraph.
5. **Explicit Ask & Deadline (Single Owner):** Who does what by when, plus the default path if no reply arrives.
6. **Clean Sign-Off:** Name + role/link only if needed; no multi-paragraph legal disclaimers unless mandated.

## Quantitative Metrics Table

| Metric | Target Range | Hard Ceiling | Notes |
| :--- | :--- | :--- | :--- |
| **Total Word Count** | 60–150 words | 250 words | Longer memos belong in an attached doc or RFC link |
| **Subject Line Length** | 5–8 words | 50–60 chars | Mobile clients truncate after ~45–55 characters |
| **BLUF Position** | Sentence 1–2 | Word 35 | Core ask/point must appear before the first scroll |
| **Paragraph Length** | 1–3 lines | 4 lines | Walls of text trigger instant archive/deferral |
| **Sentence Length `stddev`** | 4.5–8.0 words | >= 3.5 words | Mix crisp 6-word asks with 14–18 word context lines |
| **Open Questions / Asks** | 1–2 numbered | 3 | Numbered questions get answered; buried prose gets skipped |

## Pre-AI Craft Laws (`EN` & `UK`)

1. **BLUF First (Bottom Line Up Front) / Holovne — u pershomu rechenni:** Never force a busy reader to scroll through three paragraphs of backstory to discover why you wrote. Lead with the decision or request, then supply supporting context.
2. **Subject Line as Contract / Tema lysta yak kontrakt:** Treat the subject line as a mini-abstract (`Decision needed: ...`, `Review: ...`, `FYI: ...`). Never send vague subjects like `Quick question`, `Follow-up`, or `Shchodo proyektu`.
3. **One Thread, One Objective / Odyn lyst — odna meta:** Splitting unrelated topics into separate emails lets recipients archive, forward, or resolve each item independently.
4. **Active Verbs & Named Owners / Aktyvni diyeslova i vidpovidalnyy:** Replace passive evasion ("It would be appreciated if the report could be reviewed") with clear agency ("Could you review Section 2 by Thursday?").
5. **Scannable Enumeration / Numerovani zapytannya:** When asking more than one question, use `1.`, `2.` so the recipient can reply inline without hunting through prose.
6. **Proportional Warmth without Hollow Fluff / Lyudyanist bez kantselyarytu:** One genuine human phrase beats three robotic pleasantries. Drop `I hope this email finds you well` and `Napered vdyachnyy za rozuminnya`.
7. **Default-Path Closing / Zakryttya z planom «yakshcho bez vidpovidi»:** Reduce back-and-forth by stating what happens next if you do not hear back (e.g., "If I don't hear objections by Friday 14:00, I'll ship v1.2").

## Anti-Patterns & Banned AI Slop

| Anti-Pattern / Banned Phrase | Why It Fails | Pre-AI Replacement |
| :--- | :--- | :--- |
| `I hope this email finds you well` / `Spodivayusya, tsey lyst zastane vas u dobromu zdorov'yi` | Signals template/LLM boilerplate; wastes the preview pane | Start directly with context: `Following up on Tuesday's API review:` |
| `Please do not hesitate to reach out` / `Ne soromtesya zvertatysya` | Hollow filler that adds zero information | `Reply here or ping me on Slack if anything looks off.` |
| `I am writing to inform you that...` / `Pyshu vam, shchob povidomyty...` | Throat-clearing delay before the actual point | State the news directly: `We moved the release to Nov 30.` |
| `Delve into`, `leverage`, `synergy`, `tapestry`, `robust` | Unnatural corporate/LLM diction | Plain verbs: `check`, `use`, `fit`, `solid` |
| Buried ask inside paragraph 4 | Reader skims paragraph 1, assumes FYI, and moves on | Move the ask to sentence 1; move backstory below |
| `Per my last email` | Passive-aggressive friction | `Re-attaching the Q3 numbers below so they're handy:` |

## When NOT to Use
- **Real-time incident triage or quick 1-line coordination:** Use `slack_messengers` instead of creating email thread lag.
- **Architectural design debates or multi-stakeholder specs (> 300 words):** Write an RFC/ADR (`rfc_adr_memo`) and send a 4-line email linking to it.
- **Public thought-leadership or community announcements:** Use `social_media_post` or `article`.
- **Sensitive interpersonal conflict or performance feedback:** Speak synchronously (call or in-person) before documenting outcomes in writing.

## Pre-Send Quality Checklist
- [ ] Does the subject line state the topic and required action in <= 60 characters?
- [ ] Is the core ask or decision visible in the first 2 sentences?
- [ ] Are paragraphs <= 3 lines and questions numbered?
- [ ] Are all LLM throat-clearing phrases (`I hope this finds you well`, `leverage`, `delve`) removed?
- [ ] Is there a single clear owner and deadline (or default action)?
