---
type: Reference
title: Staff Engineer Resources (2026)
description: 'Why → The Senior → Staff/Principal transition is gated on three things engineers find uncomfortable: writing, influence, and visibility. This doc is the canon and the operational r.'
tags:
- tqr
- coding
- python
- staff-and-leadership
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L3
tqr_version: 2026.11.13
---

# Staff Engineer Resources (2026)

> **Scope:** Influence without authority, archetypes, the IC leadership canon. Reference for Phase 4 and beyond.

**Why →** The Senior → Staff/Principal transition is gated on three things engineers find uncomfortable: writing, influence, and visibility. This doc is the canon and the operational rules to develop them.

---

## The canonical two

### Will Larson — *Staff Engineer* (2021)

Free guides: https://staffeng.com | Personal blog: https://lethain.com

**Four archetypes** (still authoritative, but **do not self-typecast** — high-impact ICs fluidly switch):

| Archetype | Mode | When |
|---|---|---|
| **Tech Lead** | Guides approach/execution of a team | Most accessible archetype |
| **Architect** | Direction/quality within a critical area | Emerges at ~100-engineer scale |
| **Solver** | Digs into complex problems wherever they appear | Moves between hotspots |
| **Right Hand** | Extends an executive's attention/scope | Emerges at ~1,000-engineer scale |

Counterpoint to read alongside: **Alex Ewerlöf — "Staff archetypes can be anti-patterns"** (https://blog.alexewerlof.com/p/staff-archetypes-are-anti-patterns). High-impact staff engineers don't pick one and stick; they fluidly switch.

**Larson's books:**
- *An Elegant Puzzle* (2019) — engineering management foundations
- *Staff Engineer* (2021) — IC leadership track
- *The Engineering Executive's Primer* (2024)
- ***Crafting Engineering Strategy*** (2025) — newest; on writing eng strategy docs

### Tanya Reilly — *The Staff Engineer's Path* (O'Reilly 2022, still canonical 2026)

Personal site: https://noidea.dog | Current role: Principal Engineer at Datadog (prev Squarespace Senior Principal, Staff at Google).

**Three pillars:**
1. **Big Picture** — locator / topographical / treasure maps
2. **Execution** — actually shipping under ambiguity
3. **Leveling Up** — raising the people around you

**Three maps to draw for yourself:**
- **Locator map** — where you sit in the org structure
- **Topographical map** — political/cultural terrain
- **Treasure map** — long-term direction and where the value is

**Key practices to adopt now:**
- Watch new Slack channels; skim senior calendars; read design docs not addressed to you.
- **Nemawashi** (Toyota Production System): consensus before vote. *"Don't call for a vote until you know you have the votes."*
- "Radiating intent" — transparent communication replaces permission-seeking.
- *"Staff engineers take on ambiguous, messy, difficult problems and do just enough work to make them manageable by someone else."*

Recent review (Jan 2026): https://tonyandrewmeyer.com/2026/01/10/review-the-staff-engineers-path-by-tanya-reilly/

---

## Operational rules (Phase 4 deliverables)

### 1. The proposal cadence
Every 6–8 weeks: identify one technical decision happening this quarter, write a short proposal document, circulate. **The proposal does not need to win.** Four proposals across Phase 4.

### 2. The ADR cadence
One ADR per non-trivial decision. See [14-adr-templates.md](../architecture-and-patterns/14-adr-templates.md).

### 3. The publication cadence
One channel; sustained. For maintainer: blog (1 post/month) + EuroPython 2026 talk submission.

### 4. The reading cadence
Weekly: one Larson post (lethain.com), one Pragmatic Engineer essay (Orosz).

---

## The 2026 IC-leadership canon

| Source | What it gives you |
|---|---|
| **lethain.com** (Larson) | Weekly tactical posts; current themes: agents-as-scaffolding, eng org seniority mix, build-vs-buy |
| **noidea.dog** (Reilly) | Less frequent but high signal |
| **Pragmatic Engineer** (Gergely Orosz) | Industry context; salary, leveling, org dynamics |
| **Better Than Random** | Various staff IC voices |
| **Alex Ewerlöf Notes** | Sharp, contrarian; archetype critique |
| **Stay SaaSy** | Engineering management with IC overlap |
| **LeadDev** | StaffPlus conference talks (free on YouTube): https://leaddev.com/staffplus |

---

## The proposal template (for Phase 4)

```markdown
# Proposal: <one-line problem>

**Author:** maintainer | **Date:** YYYY-MM-DD | **Audience:** <team / lead>

## Context
One paragraph. What's the problem? Why now? Who cares?

## Proposal
One paragraph. The thing you're proposing.

## Alternatives considered
Bullet list. Each with one-sentence rationale for rejection.

## Risks
Bullet list. Three max.

## Ask
One sentence. What do you need from the reader?
```

Keep it under one page. If it doesn't fit, you haven't decided yet.

---

## Communication patterns

**"Radiating intent"** (Reilly): instead of asking permission, announce direction:
> "I'm going to spend Tuesday afternoon prototyping a single-table DDB schema for the graph service. Will share findings by EOD Wednesday. Flag if you see a reason not to."

**vs permission-seeking:**
> "Can I spend Tuesday on a DDB prototype? Is that OK?"

**Nemawashi pre-vote check:**
- Before any proposal vote: 1:1 with each stakeholder.
- Adjust the proposal based on their input.
- Only call the meeting/vote when you have rough consensus.

**The "no surprises" rule:**
- Never let your manager learn something important about your work from someone else.
- Slack channel watching + design doc reading gives you the inputs.

---

## Visibility channels (pick ONE)

| Channel | Effort | Reach | Why for maintainer |
|---|---|---|---|
| **Sustained blog** | 1 post/mo | Compounds | You already have content; safeconf, conda debugging |
| **Conference talk** | 1 accepted + delivery | Spike then fade | EuroPython 2026 timing fits |
| **Sustained OSS contribution** | Ongoing | Specialist | conda-forge / Powertools / Pydantic / uv |
| **OSS library of your own** | High | Compounds if it lands | Extract `conda-helpers/security/` |

Splitting effort across channels guarantees none reach visibility threshold. **Pick one.**

---

## Conferences (Python ecosystem, 2026–2027)

| Conference | Where | Status |
|---|---|---|
| **PyCon US 2026** | Long Beach, May 13–19 | CFP closed Dec 2025 |
| **EuroPython 2026** | Schengen TBD, late Jun–early Aug | Watch ep2026.europython.eu |
| **PyCon US 2027** | Long Beach, May 2027 | CFP opens autumn 2026 |
| **LeadDev StaffPlus** | NY, London | Year-round; IC-leadership |
| **PyData regional** | Various | Lower-barrier |

---

## What to read first (priority order)

1. **lethain.com** — subscribe today; skim weekly.
2. **Reilly *The Staff Engineer's Path*** — buy the book; read Ch. 1, 2, 4 first.
3. **Larson *Staff Engineer*** — staffeng.com guides are excerpts; book has more.
4. **Larson *Crafting Engineering Strategy* (2025)** — once you start writing strategy docs.
5. **Ewerlöf's archetype critique** — to immunize against self-typecasting.
6. **LeadDev StaffPlus** talks on YouTube — free.

---

## Closing sections

**Lesson →** Staff IC is not a skill you read into; it's a practice you build through proposals, ADRs, and one publication channel sustained over a year. The canon (Larson + Reilly) is the framing; the practice is yours.

**For future →** Year 2: pitch one talk per quarter; advance from blog to talks; consider organizing a meetup or internal lunch-and-learn series at Anaconda. Visibility compounds.

**Automate it →** `conda-helpers/learning/proposal_new.py` (Typer CLI; scaffolds proposal template with date + filename in `~/leadership/docs/proposals/`).

**Watch out for →**
1. Reading the canon and not practicing. Proposal-every-6-weeks is the practice.
2. Self-typecasting ("I'm the Solver"). Switch fluidly.
3. Two channels = zero channels. Pick one.
4. Treating influence as manipulation. It's transparent intent + listening.

**Post-mortem →** At year end: which proposals landed? Which channel produced compound returns? Was the canon useful or just comforting?

**Utility improvement →** `conda-helpers/learning/{proposal_new.py, blog_post_skeleton.py}`.

**Docs →** This doc lives at `~/leadership/docs/reference/15-staff-engineer-resources.md`.
