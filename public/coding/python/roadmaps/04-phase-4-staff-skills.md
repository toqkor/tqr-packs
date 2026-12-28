---
type: Reference
title: 'Phase 4 (Months 10–12): Staff-Level Skills Beyond Code'
description: 'Why → Technical depth few peers match is now baseline. The Staff/Principal jump requires three skills that have nothing to do with writing more Python: architectural decision-makin.'
tags:
- tqr
- coding
- python
- roadmaps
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

# Phase 4 (Months 10–12): Staff-Level Skills Beyond Code

> **Period:** Mar–May 2027 | **Hours/week:** ~6 | **Pet-project phase:** Docs + publication

**Why →** Technical depth few peers match is now baseline. The Staff/Principal jump requires three skills that have nothing to do with writing more Python: architectural decision-making above your codebase, influence without authority, visible expertise.

---

## Tracks

### Track 1: Architectural decision-making (ADRs)

Your existing SDD framework is essentially ADRs already. The lift is small.

1. **Read** *Software Architecture: The Hard Parts* (Ford, Richards, Sadalage, Dehghani). The book that takes you from "I know the patterns" to "I can choose between them under real constraints."
2. **Write one ADR per week**, even retrospectively for decisions already made, until the format is automatic.
3. **Pick MADR** as your default template. See [14-adr-templates.md](../architecture-and-patterns/14-adr-templates.md).

Staff engineers are recognized partly because their decisions have written rationale others can learn from.

**Phase 4 ADR target:** by end of month 12, your `pet-project/docs/adr/` has ≥12 ADRs. Your `~/leadership/docs/adr/` has ≥6 personal-leadership ADRs (model choice, runtime choice, framework adoption, etc.).

---

### Track 2: Influence without authority

Canonical reference: **Will Larson** *Staff Engineer* + `staffeng.com`. Companion: **Tanya Reilly** *The Staff Engineer's Path*. See [15-staff-engineer-resources.md](../staff-and-leadership/15-staff-engineer-resources.md).

Skill built by practice:
1. Identify one technical decision this quarter you have an informed opinion on.
2. Write a short proposal document.
3. Circulate for review.
4. **The proposal does not need to win.** The practice of producing it is the point.

Cadence: every 6–8 weeks. Four proposals across Phase 4.

Larson's four archetypes (don't pick one — fluidly switch):

| Archetype | Mode |
|---|---|
| **Tech Lead** | Guide approach/execution of one team |
| **Architect** | Direction/quality within a critical area |
| **Solver** | Dig into complex problems wherever they appear |
| **Right Hand** | Extend an executive's attention/scope |

Reilly's three pillars:
- **Big Picture** — locator / topographical / treasure maps.
- **Execution** — actually shipping under ambiguity.
- **Leveling Up** — raising the people around you.

Key Reilly practices to adopt now:
- Watch new Slack channels; skim senior calendars; read design docs not addressed to you.
- **Nemawashi** (consensus before vote): "don't call for a vote until you know you have the votes."
- "Radiating intent" — transparent communication replaces permission-seeking.

---

### Track 3: Visible expertise — pick ONE channel

Splitting effort across channels guarantees none reach the visibility threshold. **Pick one and commit.**

Options:

| Channel | Commitment | Why for maintainer |
|---|---|---|
| **Sustained technical blog** | 1 post/month × 12 = 12 posts | Lowest friction; you already have content (safeconf, Pydantic boundary coercion, conda debugging) |
| **Conference talk** | 1 accepted talk + delivery | EuroPython 2026 (late Jun–early Aug); PyCon US 2027 CFP opens autumn 2026 |
| **Meaningful OSS contribution** | Sustained contribution to one project | conda-forge / rattler-build / Pydantic / Powertools |
| **OSS utility of your own** | Library with real users | Extract `conda-helpers/security/` |

**Recommendation for maintainer:** sustained blog. Your existing `safeconf` / boundary-coercion / conda debugging work is already publishable. One well-distributed post beats three months of LinkedIn updates.

**Phase 4 publication target:** 12 blog posts (1/month). Topics queued:
1. Boundary coercion in strict Pydantic (the `safeconf` story)
2. conda MatchSpec regex gotchas
3. `GITHUB_TOKEN` env-var override of `gh` credential store
4. `pass_filenames: false` pre-commit semantics
5. Anaconda Package Update API 202-false-positive verification stage
6. Free-threaded Python ecosystem readiness (cross-platform builder POV)
7. AWS Lambda Python 3.14 runtime — what changes, what doesn't
8. DDIA vocabulary applied to a conda dependency graph
9. CDK + Lambda Powertools v3.29 idempotency in practice
10. Building an MCP server for conda packaging metadata
11. Eval harness for an LLM-powered build-triage assistant
12. The 12-month plan retrospective

---

## Pet-project deliverables (Phase 4)

1. **Docs site published** (MkDocs or similar) — `pet-project/docs/` rendered, public.
2. **All ADRs filed** — ≥12 in `pet-project/docs/adr/`.
3. **Conference talk submitted or blog series live** — pick one channel, deliver.
4. **One extracted OSS utility** — pull something durable out of the pet project as a standalone PyPI package.
5. **Final retrospective** — 12-month review at `~/leadership/docs/retrospectives/year-1.md`.

---

## Reading list (Phase 4)

| Resource | Why |
|---|---|
| Larson, *Staff Engineer* (full book) | Canonical |
| Larson, *Crafting Engineering Strategy* (2025) | Newer, on writing eng strategy docs |
| Reilly, *The Staff Engineer's Path* (O'Reilly 2022) | Three pillars; canonical |
| Ford et al., *Software Architecture: The Hard Parts* | Trade-offs under constraints |
| **lethain.com** | Larson's weekly posts |
| **noidea.dog** | Reilly's blog |
| **Pragmatic Engineer** (Orosz) | Industry context |
| **LeadDev StaffPlus** talks | https://leaddev.com/staffplus |
| Ewerlöf "Staff archetypes can be anti-patterns" | Counterpoint to avoid self-typecasting |

---

## Conferences to target

| Conference | When | CFP status |
|---|---|---|
| **PyCon US 2026** (Long Beach) | May 13–19, 2026 | **Closed Dec 19, 2025** |
| **EuroPython 2026** | Late Jun–early Aug 2026, Schengen-area | Watch ep2026.europython.eu |
| **PyCon US 2027** (Long Beach) | May 2027 | CFP opens autumn 2026 — Phase 4 deliverable |
| **LeadDev StaffPlus** (NY, London) | 2026/2027 various | IC-leadership focused |
| **PyData regional** | Various | Lower-barrier entry |

---

## Closing sections

**Lesson →** Phase 4 is the gate to Staff/Principal that most engineers refuse to walk through because it feels like "not real engineering." Writing, influence, and visible judgment are the actual job. Treating them as optional is what keeps senior engineers senior for a decade.

**For future →** Year 2 plan: deepen one specialty (most likely AI engineering or supply-chain security, both AI-resistant), keep blogging cadence, target a conference talk. The 12-month plan compounds best when the cadence becomes permanent.

**Automate it →** `conda-helpers/learning/adr_new.py` — `adr-new "title"` scaffolds a MADR template in `docs/adr/NNNN-title.md` with next number auto-assigned. 30-line Typer CLI.

**Watch out for →**
1. Picking three channels and producing nothing on any. **One channel.**
2. Writing 12 ADRs but never circulating them. ADRs are also influence tools.
3. Reading Larson/Reilly and not practicing. The proposal-every-6-weeks habit is the practice.
4. Self-typecasting as "the Architect" or "the Solver." The high-impact Staff IC fluidly switches.

**Post-mortem →** End of Phase 4 (~May 31, 2027): write the **year-1 retrospective** to `~/leadership/docs/retrospectives/year-1.md`. Compare initial spec acceptance criteria vs actual outcomes. The variance is the most valuable artifact from the entire 12 months.

**Utility improvement →** `conda-helpers/learning/adr_new.py` + `conda-helpers/learning/blog_post_skeleton.py` (frontmatter-aware Markdown scaffold for the blog cadence).

**Docs →** This phase plan lives at `~/leadership/docs/plans/phase-4-staff-skills.md`.
