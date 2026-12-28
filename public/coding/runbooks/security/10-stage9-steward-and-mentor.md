---
type: Runbook
title: "Runbook: Security Stewardship & Incident Drills"
description: "Personal CVE corpus, tabletop drills, security champions, upstream disclosure."
tags: [coding, security, mentorship, tabletop-drills]
status: stable
generated: { by: "process:tqr-import-pipeline", at: "2026-10-20T07:40:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-20T07:40:00Z" }
stale_after: "2027-04-20"
ccm_layer: runbooks
domain: coding
subdomain: security
tqr_version: "2026.10.20"
---

# Stage 9 — Steward & Mentor

> **Time:** ongoing · **Prerequisites:** Stages 0–8 · **Iceberg quadrant:** AI-resistant
> **Learning objective:** Convert Stages 0–8 from material into reflex; convert reflex into reputation; convert reputation into systemic improvement of the ecosystem you ship into. Maintain the disciplines for years, not weeks.
> **Environment:** none — this stage is practice, not tooling.

---

## Why this stage matters

Stages 0–8 are the material. Stage 9 is what you do for the next decade with it.

The curriculum's cumulative value is not in *reading* eight stages. It's in (a) the artifacts in `helpers/security/` getting used across every project you touch, (b) the threat models in `docs/threat-models/` being current and review-driven, (c) the CVE corpus growing one entry at a time, (d) other engineers around you adopting the same disciplines because you taught them, and (e) at least one upstream contribution per quarter back to the ecosystem you depend on.

The Iceberg Index frame, applied to security work specifically: implementation security work (Stage 1 reflexes, Stage 1h analyzers, Stage 6 supply-chain config) increasingly compresses with AI assistance. *Judgment* security work — what to defend, why, when, how to coordinate disclosure, how to mentor others through the same path — *rises in relative value*. Stage 9 is the practice of staying on the rising side.

Three concrete payoffs:

1. **The personal CVE corpus** becomes a leadership-defining artifact. Every CVE you ship is one row; over five years, the corpus tells a story about your judgment that no resume can.
2. **The quarterly tabletop** keeps the runbook honest. The first real CVE costs hours, not days, because rehearsal is muscle memory.
3. **Upstream contribution** compounds. One PEP-740-enablement PR to a dependency makes you and every downstream user safer. Multiplied across a few packages over a few years, the dependency graph you sit in becomes meaningfully more secure because you participated.

This stage is short on technical content and long on practices. It is the stage that decides whether the curriculum was time spent or leadership changed.

---

## Concept 1 — The personal CVE corpus

`docs/security/cve-corpus.md` (in your professional notes, not in any project repo). One entry per security-relevant event you encounter — not just CVEs you ship, but every CVE in projects you depend on, every advisory you triage, every tabletop you run.

### Per-entry template

```markdown
## CVE-2026-XXXXX — <one-line title>
**Date:** 2026-MM-DD · **Source:** <where you learned> · **Project:** <yours / external>
**CWE:** CWE-XXX · **CVSS v4.0:** X.X (Critical/High/Medium/Low) · **EPSS:** 0.XX

**One-paragraph summary.** What was the bug. What does it allow.

**Vulnerable pattern.**
```python
# the bad code
```

**Safe pattern.**
```python
# the good code
```

**Stage anchor.** Which stage / sub-file most directly addresses this? (e.g., 02e injection prevention)

**What I learned.** One paragraph of judgment. Not "the bug was X"; "what surprised me about how this happened, and what discipline change I'm taking forward."

**Action items.** What I changed in my own practice, my projects, or my conda-helpers.

**Tags:** #python #fastapi #jwt
```

### Why this matters

- **Pattern accumulation.** After 30 entries, you see the categories over-represented in your work. Your defenses focus there.
- **Mentoring material.** When you teach this curriculum to someone, the corpus is your worked-example library.
- **Interview / promotion artifact.** "Walk me through how you've grown as an engineer" — the corpus is concrete evidence.
- **Honest self-assessment.** Re-reading old entries shows you what you used to think versus what you now know.

### Cadence

- **Per CVE you ship:** mandatory entry; same week.
- **Per CVE in dependencies you use:** within a week of the advisory.
- **Per CVE in adjacent ecosystems** (notable Python / packaging / supply-chain): when it teaches you something new.
- **Quarterly review:** read the last quarter's entries; identify the dominant pattern; pick one discipline to deepen.

### Where it lives

The corpus is *yours*. It does not live in a company repo (so it travels with you across jobs). Suggested locations: a private Git repo, a vault folder, an Obsidian vault. Don't put it in a public place; some entries reveal context about projects you can't disclose.

---

## Concept 2 — The quarterly tabletop, refined

Stage 7 introduced the tabletop format. Stage 9 makes it durable.

### Format

- **90 minutes**, calendar-driven, first Tuesday of every quarter.
- **Rotating facilitator.** Not always you; rotate among engineers on your team. Fresh eyes.
- **Rotating scenario.** Each quarter picks a different real recent CVE in another project; pretend it landed in yours; walk the runbook.
- **Output artifact.** A short Markdown summary in `docs/security/tabletop-log.md`: scenario, where you stalled, what you changed in the runbook.

### Scenario library

Build one. Every quarter, add the scenario you just ran. Over years, the library becomes a reference — `tabletop-log.md` is the *exercises* repository.

Suggested scenario types:

| Type | Example |
|---|---|
| **Dependency CVE** | A CVE in `pydantic` ships; you have to assess your exposure |
| **Direct CVE** | A reporter sends you a credible report at midnight |
| **Active exploitation** | The CVE is in CISA KEV; ship faster |
| **Supply-chain compromise** | Your CI's PyPI publish workflow is suspected; rotate all keys |
| **Embargo break** | Your fix leaks before the embargo; release immediately |
| **Cross-team coordination** | The bug is in shared code with another team; coordinated disclosure |
| **Reporter tension** | The reporter wants disclosure faster than your patch is ready |
| **AI-discovered variant** | Big-Sleep-style: AI found a new variant of an old CVE in your code |

Rotate categories so you exercise the full surface, not just the easy scenarios.

### What to measure

- **Time per step.** Bottlenecks reveal slow processes.
- **Communication failures.** "I didn't know who to tell" → fix the notification list.
- **Tooling failures.** "My signing key expired" → fix expiration alerting.
- **Knowledge gaps.** "I forgot how to assign a CVE" → update the runbook with screenshots.

The tabletop is where the runbook gets *better*. Each quarter, a small improvement compounds.

---

## Concept 3 — Upstream contributions

Stage 6 / 7 / 8 disciplines work because *the ecosystem* implements them. A package without Trusted Publishers is risk you inherit. A package without `SECURITY.md` is risk you inherit. The corrective is not always to switch packages; sometimes it's to send a PR.

### Three contribution types, in order of leverage

1. **Enable Trusted Publishers + PEP 740 attestations** on a package you depend on. ~30-line PR. Pattern: a `release.yml` workflow change. Hugely high-leverage; benefits every downstream user. Check `trailofbits.github.io/are-we-pep740-yet/` for candidates.
2. **Add `SECURITY.md`** to a project that lacks one. Use your Stage 7 template. Equally high-leverage; some maintainers welcome it once they see the template.
3. **Add `pip-audit` + Renovate** to a project's CI. ~50-line PR. Pattern: `.github/workflows/security.yml` + `renovate.json`. Catches future CVEs in the project's dependencies.

These three are the "first contribution" sweet spots — small in code size, large in security value, easy for maintainers to merge. They build standing in the project for larger contributions later.

### Larger contributions

Once you have standing:
- **Triage incoming security reports** as a co-maintainer.
- **Backport security fixes** to old version lines.
- **Improve the threat model** of a critical dependency.
- **Add property tests** to expose latent bugs (Stage 2).
- **Variant-analyze** for known CVEs from adjacent projects.

### Cadence

One upstream contribution per quarter is the realistic bar. Doesn't have to be your domain (`conda` ecosystem); can be any Python project you depend on. Pace yourself; this is decade-long work.

### Communities to know

- **PyPA** — Python Packaging Authority. Maintains pip, build, twine, sigstore-python. `discuss.python.org` `#packaging`.
- **Sigstore** — model signing, gitsign, cosign, Rekor. `sigstore.dev`.
- **conda-forge** — `gitter.im/conda-forge/conda-forge.github.io` and the conda-forge Slack.
- **OWASP** — chapters local to your area; OWASP Slack.
- **OpenSSF** — Linux Foundation umbrella for open-source security; SBOM, sigstore, security scorecard.
- **PSF Security WG** — `discuss.python.org/c/security/` for Python-language-level discussions.

### What "contribution" means broadly

Contribution doesn't only mean code. Reporting CVEs (with embargo discipline); writing post-mortems and blog posts that the ecosystem learns from; teaching at conferences; reviewing other people's security PRs; mentoring (Concept 4). All count.

---

## Concept 4 — Mentoring framework

Teaching this curriculum to one engineer in your leadership nearly doubles its impact. Teaching to ten compounds further.

### The 1:1 model

Pair with one engineer at your team's level or one level junior. Cadence: weekly 30-minute review for ~12 weeks (one stage per week, with overlaps).

Each session:
- **20 minutes:** they walk you through what they did from the previous stage's reading. *They* drive; you ask questions.
- **5 minutes:** you point out one thing they did well, one thing to deepen.
- **5 minutes:** you point them at the next stage and the next concrete artifact (a `safe_types.py`, a threat model, a `SECURITY.md`).

The pattern is *artifact-driven*: each stage produces a real file in *their* project. By the end, they have their own `conda-helpers/security/` directory.

### Group / async model

For larger groups (5+), the synchronous model doesn't scale. Alternatives:

- **Reading group.** One stage per week; 30-minute group session to discuss. Each member ships at least one artifact from each stage to a shared repository.
- **Posted study log.** Each member maintains a public (within the company) study log; you and others review and comment.
- **Show-and-tell.** Quarterly all-hands where members present what they shipped.

### What you learn from teaching

- **Where the curriculum is unclear.** A learner stumbling reveals a gap or a too-fast jump in the material.
- **Your blind spots.** The questions they ask sometimes have no good answer; that's a deficit in your understanding.
- **Pattern variants.** Their domain (data science, DevOps, frontend) reveals new applications of Stage 1 reflexes you hadn't considered.

Teaching is the highest-bandwidth way to learn the curriculum's depths.

### Mentorship as a leadership artifact

When you mentor, document it. "Mentored 3 engineers through Defense-in-Depth Python; each shipped 11+ security artifacts" is concrete and credible. Add to the corpus, to your professional notes, to your performance review materials.

---

## Concept 5 — Building external visibility

The professional reason: external visibility is how you connect to the broader community of practitioners. Mentors, peers, future collaborators, future employers all find you via what you publish externally.

The systemic reason: published material teaches the *next* engineer; the curriculum compounds into the broader ecosystem.

### Three formats, ranked by leverage

1. **Blog posts on lessons learned.** Every CVE you ship (with employer permission), every tabletop scenario, every upstream contribution can become a 1,000-word post. Cadence: monthly. Platform: a personal blog (preferred over Medium / Substack — your domain, your archive). Cross-post to `dev.to`, Reddit `r/Python`, `lobste.rs` for reach.

2. **Conference talks.** PyCon (US, regional), EuroPython, PyData, conda conferences. Talk-ready material from this curriculum: any one stage is a 30-minute talk. Submission cadence: 1–2 CFPs per year. Lower the friction by reusing material — a blog series of 5 posts becomes a 30-minute talk.

3. **Open-source contributions and a public `conda-helpers/security/`** repository. The artifacts you've built throughout the curriculum, made public (with sensitive bits removed). This is the highest-leverage long-term artifact: a GitHub repo of well-crafted security helpers becomes a credential in itself.

### Build-in-public discipline

Some practitioners (Simon Willison is the canonical example for prompt-injection thinking) build entirely in public: every observation gets a brief blog note; every tool ships open-source. The compounding is real.

Caveats:
- **Employer agreements.** Get permission for any project-specific content; default to anonymized and abstracted.
- **Embargo discipline.** Stage 7 applies; never publish CVE details before the disclosure date.
- **Quality bar.** A small number of strong posts beats many weak ones; aim for posts that the *next* you would search for and find useful.

### Cadence and platforms

- **Personal blog** (your domain): all original content; the canonical archive.
- **Twitter / Mastodon / Bluesky** : note-taking, link-sharing, joining conversations. Don't make it the primary channel.
- **GitHub:** code lives here; the public `conda-helpers/security/` is the artifact.
- **Talk submissions:** PyCon CFP, EuroPython CFP, regional Python meetups.

The metric isn't follower count; it's *whether the next engineer searching for "Python prompt injection capability narrowing" finds something you wrote*.

---

## Concept 6 — The leadership compounding curve

The work in Stages 0–9 compounds non-linearly. Five-year projection if you maintain the disciplines:

| Year | Visible artifact | Internal change |
|---|---|---|
| **Year 1** | `conda-helpers/security/` (15+ pieces); 4 quarterly tabletops; 4 blog posts; 1 conference talk | Stage 1 reflexes are unconscious; you write parameterized SQL the first time |
| **Year 2** | First upstream PEP 740 enablement PR merged; 30+ CVE corpus entries; mentored 1 engineer | Threat modeling is 30 minutes per component, not 4 hours |
| **Year 3** | Recognized as the security person on your team; 2+ engineers mentored; first conference talk | Architectural decisions automatically include security trade-offs |
| **Year 4** | Standing co-maintainer or trusted reviewer in 1+ Python ecosystem project | You teach this curriculum; your own corpus has 60+ entries |
| **Year 5** | Public reputation in Python security; promotion / role change rooted in security judgment | The judgment work that AI can't do is your daily work |

The frame: each stage's discipline is small; compounded over years, the result is a leadership trajectory.

### Annual self-review

Once a year, on a fixed date (your work anniversary, January 1, your birthday — pick one):

1. **Read the cumulative CVE corpus.** What patterns dominate? Where is your judgment growing?
2. **Audit `conda-helpers/security/`.** Which artifacts were *used* this year (not just written)? Which need refresh?
3. **Audit threat models.** Are they current? Stale ones are tracked as work to schedule.
4. **Read your own blog posts.** What did you believe a year ago that you now disagree with? Write a follow-up post.
5. **Set one focus area for the year.** "I want to deepen agent security." "I want to contribute to sigstore upstream." "I want to mentor 3 engineers." One area; the rest is maintenance.

This is the calendar discipline that turns the curriculum from a one-time read into a leadership.

---

## Concept 7 — Continuous renewal

The curriculum will go stale. Some sections in this material were written in 2026; some will be wrong by 2028. The discipline is renewal.

### What changes faster than you'd expect

- **PEPs and standards.** PEP 740 was finalized 2024; 770 in 2025; new ones land annually. Track `peps.python.org` and Discourse #packaging.
- **Library APIs.** Pydantic v3 will reshape some Stage 1b examples. Keep a "things to update" file.
- **CVE classes.** New classes emerge (prompt injection didn't exist in 2022's Top 10). Stage 8's content will date faster than Stage 1's.
- **Tooling.** Ruff displaced flake8 in ~2 years. The next displacement is already underway somewhere.

### What changes slower than you'd expect

- **Saltzer's principles** (Stage 0). 1975 paper; still the right list in 2026.
- **STRIDE / LINDDUN** (Stage 5). Stable for decades.
- **Boundary parsing discipline** (Stage 1b). The pattern is timeless; the libraries change.
- **Defense in depth, fail safe defaults, complete mediation.** These are how the field thinks; they don't drift.

### A renewal calendar

| Cadence | Action |
|---|---|
| **Daily** | Read one Stage 7 disclosure (RSS feed of GHSA, OSV.dev). Add to corpus if new pattern. |
| **Weekly** | Read recent posts on `simonwillison.net`, `blog.trailofbits.com`, `securityweekly.com/podcasts`. |
| **Monthly** | Run `pip-audit` on every project. Run `deptry` and `vulture`. |
| **Quarterly** | Tabletop. Threat-model review. CVE corpus review. |
| **Annually** | Curriculum self-review. One focus area for the year. Update or ship one upstream PR. |

The calendar is the discipline. Without it, the corpus stops growing, the tabletops slip, and the threat models go stale.

---

## Concept 8 — Closing the curriculum

You've reached the end of the explicit curriculum. What remains is daily practice.

### What you have at this point

If you've shipped artifacts from each stage:

- **`conda-helpers/security/`** — at least 17 named pieces across Stages 1–8.
- **Threat models** — for at least 2–3 of your projects, in `docs/threat-models/`.
- **CVE regression tests** — for any CVE you've shipped, in `tests/regression/`.
- **`SECURITY.md`** — in every project you maintain.
- **Hardened CI workflows** — Trusted Publishers + signed releases + PEP 740 + `pip-audit` + Renovate, on your projects.
- **CVE corpus** — your private archive, with at least a dozen entries.
- **Tabletop log** — at least 1 quarterly tabletop completed.

That's the floor. The ceiling is a leadership.

### What you should do next

1. **Close the loop on integration.** If `conda-helpers/security/` has fewer than 8 pieces *in active use* across multiple projects, that's the gap. The next month's work is *adoption*, not new material.
2. **Pick a focus area for the year.** One — not three. Common picks: agent security; supply-chain hardening; threat modeling at scale.
3. **Schedule the calendar items.** Quarterly tabletop on the calendar. Annual self-review on the calendar. Monthly `pip-audit` cron.
4. **Find your first mentee.** One engineer; pair-up; walk them through Stage 1 over the next 8 weeks.
5. **Ship one upstream contribution this quarter.** Pick a dependency lacking PEP 740 or `SECURITY.md`; send the PR.

### What this curriculum does not cover

Be aware of the gaps:

- **Cloud security specifics** — IAM hardening, S3 bucket policies, KMS configuration. Use AWS / GCP / Azure security guides.
- **Container security** — image hardening, runtime security (gVisor, Falco), Kubernetes admission controllers. CIS benchmarks are the reference.
- **Network security** — TLS configuration in depth, mTLS, zero-trust networking. Mozilla SSL Configuration Generator is the practical reference.
- **OS hardening** — kernel hardening, AppArmor, SELinux. Distribution-specific guides.
- **Endpoint / phishing / OPSEC** — your laptop, your password manager, your phone. OPSEC for Activists is one popular guide.

Each is a stage-or-more in its own right. The Python curriculum gives you the foundation; the rest is adjacent learning.

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — Curriculum read, never integrated

```
[Read all 10 stages over a weekend] [No artifacts in any project]
```

```
[Read 1 stage] [Ship 1 artifact in 1 project] [Repeat]
```

### Pair 2 — CVE corpus that lives in your head

```
"I remember that thing about JWT a couple years ago"
```

```
docs/security/cve-corpus.md     ← every entry written down
```

### Pair 3 — Tabletop "we're too busy"

```
"We'll run a tabletop next quarter"     [for 8 quarters]
```

```
First Tuesday of every quarter; 90 minutes; rotating facilitator
```

### Pair 4 — Mentorship that's only synchronous

```
[Pair only when you have time] [Coverage: irregular]
```

```
Async log + weekly 30-min sync + artifact-driven progression
```

### Pair 5 — Public material that's private

```
[Write internal-only post-mortems forever]
```

```
Strip names; abstract; publish on personal blog
```

### Pair 6 — Upstream "I'll send PRs when I'm a senior"

```
[Wait for the right moment] [It never comes]
```

```
First contribution: PEP 740 enablement on a small dependency. ~30 lines.
```

### Pair 7 — Annual review skipped

```
[Curriculum read year 1] [Forgotten by year 3] [leadership flat]
```

```
Annual review on a fixed date; one focus area per year; calendar-driven
```

### Pair 8 — "Security expertise" as identity, not practice

```
[Senior security engineer, conference speaker, certified...]
[Hasn't shipped a regression test in 18 months]
```

```
[Title irrelevant]
[Last regression test: this week. Last tabletop: last month. Last upstream PR: last quarter.]
```

---

## Tools used in this stage

| Tool | Purpose |
|---|---|
| Calendar (Google Calendar, etc.) | Recurring tabletop, annual review, monthly hygiene |
| Personal blog / domain | External writing |
| GitHub | Public `conda-helpers/security/` |
| Obsidian / private repo | CVE corpus |
| `discuss.python.org` | PEP and packaging discussions |
| OSV.dev RSS / GHSA RSS | Daily CVE feed |

This stage's tools are mostly *practices*, not software.

---

## References

- MIT Project Iceberg / Iceberg Index: `iceberg-index.csail.mit.edu`
- Anil Kulkarni, *Spec-Driven Development* (your internal Confluence article); the SDD pattern referenced throughout this curriculum
- PSF Security Working Group: `python.org/psf/sponsorship` and `discuss.python.org/c/security/`
- PyPA: `pypa.io`
- conda-forge: `conda-forge.org`
- OpenSSF: `openssf.org`
- Sigstore: `sigstore.dev`
- OWASP: `owasp.org` (find your local chapter)
- Cal Newport, *Deep Work* and *So Good They Can't Ignore You* — leadership compounding
- Andrew Hunt and David Thomas, *The Pragmatic Programmer* (20th anniversary edition)
- Camille Fournier, *The Manager's Path* — when the next step in your leadership is leading
- Will Larson, *Staff Engineer* — the IC track; security work fits naturally here
- Hillel Wayne, *Crafting Software*: `hillelwayne.com` — the "what to study" question
- Simon Willison, `simonwillison.net` — build-in-public exemplar
- *Tidy First?* by Kent Beck — the discipline of small, frequent improvements
- Real Python — entire site; daily reading: `realpython.com`

---

## Connections

- **Back to Stage 0** — the principles in Saltzer 1975 are still the right list; this stage is about keeping faith with them for years.
- **Back to Stage 5** — capability-based design and threat modeling are the AI-resistant judgment work; Stage 9 is the practice that keeps that judgment growing.
- **Back to Stage 7** — the tabletop discipline starts there; here it gets routinized.
- **Back to Stage 8** — the AI-Era distinguishes implementation (compresses) from judgment (rises); Stage 9 is the practice of staying on the rising side.
- **Forward** — there is no Stage 10. The curriculum is a starting point. Years of practice continue from here.

---

## Self-check

1. Why does the CVE corpus live in your private notes, not in a company repo?
2. What's the structural reason quarterly tabletops are calendar-driven?
3. Name the three "first contribution" sweet spots for upstream Python projects.
4. What does mentoring teach the mentor?
5. Why is "follower count" the wrong metric for external visibility?
6. What changes faster than you'd expect; what slower?
7. What's the realistic cadence for upstream contribution?
8. After Stage 9, what's the single highest-leverage next action?

<details>
<summary>Answers</summary>

1. The corpus is a personal artifact that travels with you across jobs. Some entries reveal context about projects you can't disclose; storage in a company repo conflates personal learning with corporate IP and risks loss when you change roles. Private notes (your own repo, vault folder, Obsidian) keep ownership and confidentiality clear.
2. Without a calendar entry, "we'll do it next quarter" repeats indefinitely. The first real CVE then costs days because the runbook is unrehearsed. Calendar-driven turns the rehearsal into a habit.
3. (a) Trusted Publishers + PEP 740 attestations enablement (~30-line workflow PR). (b) `SECURITY.md` add (~50-line content PR). (c) `pip-audit` + Renovate in CI (~50-line PR). All small in code; large in security value; easy for maintainers to merge.
4. Where the curriculum is unclear; the mentor's blind spots; pattern variants in domains the mentor doesn't work in. Teaching is the highest-bandwidth way to learn the curriculum's depths.
5. Follower count rewards engagement, which rewards spectacle. The right metric is "did the next engineer searching for X find something you wrote that helped them?" — discoverable, durable, useful. SEO + topical depth beats engagement metrics for long-term reputation.
6. Faster: PEPs and standards, library APIs (Pydantic v2 → v3), CVE classes (prompt injection didn't exist in 2022's Top 10), tooling (Ruff replaced flake8). Slower: Saltzer's principles, STRIDE/LINDDUN, boundary-parsing discipline, defense in depth.
7. One per quarter is realistic and sustainable. Doesn't have to be your domain; can be any Python project you depend on. Pace yourself; this is decade-long work.
8. *Adoption*. If `conda-helpers/security/` has fewer than 8 pieces in *active use* across multiple projects, the bottleneck is integration, not new material. The next month's work is using what you've already built.

</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** the curriculum's value lives in years of small, calendar-driven practice — not in reading. Stage 9 is the discipline that keeps Stages 0–8 alive.
- **For future →** annual self-review on a fixed date; quarterly tabletop on the calendar; monthly dependency hygiene cron; daily CVE feed via RSS. Practice over heroics.
- **Automate it →** RSS feed of GHSA + OSV.dev for daily CVE awareness; Renovate for daily dependency PRs; Cron for `pip-audit` weekly; calendar for tabletop/annual review. Most of Stage 9's discipline can be automated as scheduling; the judgment work (corpus entry, focus-area choice, mentee pairing) is yours.
- **Utility improvement →** the *meta-artifact* — a public `conda-helpers/security/` repository on GitHub, polished from the per-stage labs, becomes a credential. Add a README that maps each module to its curriculum stage and CWE coverage. Cross-platform pure Python; usable by any Python developer.
- **Watch out for →** "I'll start contributing upstream when I'm a senior." That moment never comes. First PR this quarter; pick a small dependency; ship a Trusted Publishers PR. Standing accumulates.
- **Post-mortem →** the curriculum itself deserves a post-mortem. Six months from now, audit: which stages did you internalize? which sit unread? which artifacts from labs are deployed? which gather dust? The audit guides the next year of focused practice.

---

## Closing — the curriculum is yours now

Ten files. Roughly 65,000 words. Eight engineering stages plus a foundation and a stewardship arc. Twenty named `conda-helpers/security/` artifacts. Two threat-model templates. One emergency-release runbook. A `SECURITY.md` template. A CVE corpus structure. A calendar. A way of working.

The material is finite. The practice is not. Stages 1–8 give you the reflexes; Stage 9 is what you do with them for the next decade.

Three things to take into the rest of the year:

1. **Adoption beats accumulation.** If even half the artifacts named in this curriculum land in your `conda-helpers/security/` and get used across multiple projects, the curriculum has paid for itself many times over. Don't let it sit as material; convert it to muscle.
2. **The judgment work is yours.** AI will write the boundary parser, the test, the audit hook, the GitHub Actions YAML. AI will not decide what to defend, why, when to disclose, how to coordinate, how to mentor someone through the same path. That work — what this curriculum trains — *rises* in relative value as the rest compresses.
3. **Compounding is the real return.** One CVE corpus entry doesn't change a leadership; 200 of them do. One tabletop doesn't make a runbook reliable; 20 of them do. One mentee doesn't change a team; 10 of them do. Stage 9 is the practice of letting the small things compound.

Good luck. Ship the next artifact. Run the next tabletop. Write the next corpus entry. Ship the next upstream PR.

---

**Docs →** Store this stage at `docs/learning/security/10-stage9-steward-and-mentor.md`. Cross-link from `00-master-index.md`. The CVE corpus template, calendar templates, and tabletop scenario library belong in your private notes, not a public repository.

---

**Curriculum complete.** Return to [`00-master-index.md`](./00-master-index.md) for navigation, glossary, and the full source list.
