---
type: Reference
title: "Human Writing Canon & Open-Source Anti-AI-Slop Skills Guide"
description: "Synthesis of the world pre-AI human prose canon (English, Ukrainian, Russian) with open-source Markdown anti-AI-slop skills and TQR deterministic linters."
tags: [tqr, eloquence, human-prose, canon, anti-ai-slop, skills, kurylo, ponomariv, williams]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T22:43:30Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T22:43:30Z" }
stale_after: "2027-05-29"
ccm_layer: reference
tqr_version: "2026.11.29"
---

# Human Writing Canon & Open-Source Anti-AI-Slop Skills Guide

Great prose is not the absence of grammar errors; it is the presence of a real observer, concrete verbs, and rhythmic variation. This guide synthesizes the classical pre-AI human prose canon with modern open-source Markdown anti-AI-slop skills.

---

## 1. The World Pre-AI Human Prose Canon

### English Editorial & Clarity Tradition
- **George Orwell (*Politics and the English Language*, 1946):** Never use a metaphor you are used to seeing in print; never use a long word where a short one will do; if it is possible to cut a word out, always cut it out; never use the passive where you can use the active.
- **William Strunk Jr. & E. B. White (*The Elements of Style*):** Omit needless words; use definite, specific, concrete language; put statements in positive form.
- **William Zinsser (*On Writing Well*):** Clutter is the disease of American writing. Every word that serves no function must be stripped; humanity comes from warmth and precision, not ornament.
- **Joseph M. Williams (*Style: Lessons in Clarity and Grace*):**
  - *Characters as Subjects, Actions as Verbs:* Avoid zombie nominalizations (`the implementation of X` → `implementing X`).
  - *Old → New Cohesion:* Open each sentence with known context and land the new payload in the stress position at the end.
- **Steven Pinker (*The Sense of Style*):** Use *classic style*—treat the reader as a peer looking out the same window, rather than lecturing with defensive hedging (`it is important to note`, `needless to say`).
- **Gary Provost (*100 Ways to Improve Your Writing*):** Vary sentence length deliberately so the reader's ear hears music rather than a metronome (`sentence_len_sigma >= 2.8`).

### Ukrainian Living Speech & Anti-*Kantselyaryt* Canon
- **Olena Kurylo (*Uvahy do suchasnoyi ukrayinskoyi literaturnoyi movy*, 1920–1925):** Ukrainian syntax favors verbal action over passive noun stacks. Reject unnatural Russian-calque active participles (`diyuchyy`, `isnuyuchyy`, `pratsyuyuchyy`, `zrostayuchyy`) in favor of relative clauses (`shcho diye`, `shcho pratsyuye`) or authentic Ukrainian adjectives (`chynnyy`, `nayavnyy`, `spravnyy`).
- **Borys Antonenko-Davydovych (*Yak my hovorymo*, 1970):** Distinguish living idioms from bureaucratic calques (`braty uchast`, not `pryymaty uchast`; `protyahom`, not `na protyazi`; `ye`, not `yavlyayetsya`; `prynaymni`, not `po krayniy miri`).
- **Oleksandr Ponomariv (*Kultura slova*):** Preserve authentic Ukrainian prepositional government and reject inflated Russianisms (`tsey`, not `danyy`; `dokladnishe`, not `bilsh detalnishe`; `naykrashchyy`, not `samyy krashchyy`).

### Russian Anti-*Kantselyaryt* & Spoken Rhetoric Canon
- **Korney Chukovskyy (*Zhyvoy kak zhyzn*, 1962) & Nora Hal (*Slovo zhyvoe y mertvoe*, 1972):** Coined and popularized the fight against *kantselyaryt*—the deadening replacement of living verbs with bureaucratic nouns (`osushchestvlenye realyzatsyy`, `vystupaet v kachestve`, `bylo prynyato reshenye`).
- **Chris Anderson (*TED Talks*, 2016):** Spoken and written persuasion succeeds through a single *throughline*, *gift over pitch* (teaching rather than selling), and conversational rhythm.

---

## 2. Open-Source Markdown Anti-AI-Slop Skills Synthesis (7 Categories)

Modern agent ecosystems have converged on portable Markdown skills that encode these exact editorial instincts as deterministic checklists and rewrite rules:

| Category | Open-Source Skills / Patterns | Critical Synthesis & What TQR Adopted | Mapped Sub-Skill |
| :--- | :--- | :--- | :--- |
| **1. General Anti-Slop & Rubrics** | `blader/humanizer`, `conorbronsdon/avoid-ai-writing`, `hardikpandya/stop-slop`, `petergyang/no-ai-slop`, `jalaalrd/anti-ai-slop-writing` | 24-class AI-tell catalog, `detect` vs `edit` dual modes, 5D rubric (*Directness, Rhythm, Trust, Authenticity, Density*), and ban on binary contrasts (`It's not X, it's Y`) + faux-insight openers (`Here's the thing:`). | `human-prose-craft` |
| **2. Voice-DNA & Statistical Baseline** | `kjmagnan1s/anti-slop`, `artemnovitckii/content-skills`, `ilien-dev/quiron` | `protect_terms` list to preserve authorial idioms, Provost burstiness (`sigma >= 3.2`), and ban on second-order "casual bro" slop (`Look,`, `Wild, right?`). | [`eloquence-voice-ghostwriter`](../../../skills/eloquence-voice-ghostwriter/SKILL.md) |
| **3. Classical Plain Style & STE-100** | `obra/the-elements-of-style`, `softaworks/agent-toolkit`, `sdi2200262/elements-of-style-for-agents`, `asd-ste100` | Strunk & White plainness paired with **context-gated** ASD-STE100 Issue 9 (`Strict <=20w` for EN `docs_runbook`, `Descriptive <=25w` for EN `rfc_adr_memo`, disabled for narrative/non-EN). | [`asd-ste100`](../../../skills/asd-ste100/SKILL.md) |
| **4. Scientific & Peer-Reviewed** | `labarba/sciwrite`, `dvdsosa/scientific-writing-skills`, `K-Dense-AI/claude-scientific-writer`, `AIScientists-Dev/academic-humanizer` | Kristin Sainani's 6-pass edit (revive nominalizations, active subject-verb proximity, IMRaD alignment) + **Epistemic Hedges Are Content** (`may`/`suggests` preserved). | [`eloquence-scientific-manuscript`](../../../skills/eloquence-scientific-manuscript/SKILL.md) |
| **5. Executive Memos & Persuasive Copy** | `boraoztunc/skills` (`/ogilvy`), `coreyhaines31/marketingskills`, Amazon 6-Pager, Minto SCQA | BLUF decision in top 15%, exact metric deltas over vague quantifiers, Ogilvy specificity, and PAS/JTBD conversion clarity without SaaS buzzwords. | [`eloquence-executive-memo`](../../../skills/eloquence-executive-memo/SKILL.md) · [`eloquence-persuasive-copy`](../../../skills/eloquence-persuasive-copy/SKILL.md) |
| **6. Ukrainian & Slavic Anti-Kantselearyt** | Kurylo, Antonenko-Davydovych, Ponomariv, 47 Izbornyk works, `arhappy777/humanizer-ru-uk`, `snjrusmn/jev-humanizer` | Native `u/v` and `i/y` euphony, rejection of `-uyuchyy/-yuyuchyy` active participles, and eradication of Russian/English LLM calques. | [`eloquence-ukrainian-euphony`](../../../skills/eloquence-ukrainian-euphony/SKILL.md) |
| **7. Global Multilingual Humanizers** | `op7418/Humanizer-zh`, `F-DK/humanizer-de`, `ferr079/humanizer-fr`, `makotofalcon/humanizer-ja` | Native anti-calque and anti-connector rules encoded directly into `eloquence-engine` `LocalePack` (`de`, `fr`, `zh`, `ja`). | `eloquence-engine` (`locales.py`) |

---

## 2.5 Five-Layer Engineering Proposal Rationale

1. **CS / OS / Protocol Fundamentals:** Controlled Technical English (`ASD-STE100`), scientific manuscripts (`IMRaD` + probability hedges), and keynote/narrative prose (`sigma >= 2.8`) occupy disjoint regions of syntactic-entropy space; `O(1)` routing over the 7-axis tuple prevents cross-genre interference.
2. **Threat Model & Failure Modes:** Mitigates context collision (forcing STE-100 onto speeches/Ukrainian prose), epistemic corruption (stripping `may`/`suggests`), second-order "casual bro" slop, and supply-chain prompt injection (`scan_skill_security` on harvested `SKILL.md` files).
3. **Engineering Trade-Off & Design Choice:** Store the 80+ security-audited raw `SKILL.md` corpus in `ai_skills_human_writing/` + EPUB anthology while exposing 5 compact (`< 6 KB`) TQR-native sub-skills plus context-gated `asd-ste100`.
4. **Runtime & Stdlib Implementation:** `importlib.util.spec_from_file_location` for `ste_lint.py` in `tqr.eloquence.engine`, `urllib.request(..., timeout=20)` with browser headers, and `BatteryRegistry` companion mapping.
5. **SDK / Package Edge Cases:** `protect_terms` / `--protect-term` exempts authorial idioms without disabling structural checks; `resolve_ste100_policy()` gates STE-100 cleanly across languages and surfaces.

---

## 3. Deterministic Verification Pipeline

1. **Run the Bilingual Linter:**
   ```bash
   PYTHONPATH=~/.config/tqr python3 \
     ${TQR_PACKS_ROOT}/eloquence/scripts/human_prose_linter.py \
     --file path/to/article.md --lang auto --profile oreilly --json
   ```
2. **Inspect Both Ledgers:**
   - `ai_slop_hits`: LLM statistical tells, RLHF framing, em-dash overuse, monotone cadence (`sigma < 2.8`).
   - `kantselearyt_hits`: Ukrainian/Russian bureaucratic calques, `-uyuchyy/-yuyuchyy` active participles, copula avoidance, zombie nominalizations, passive chains, and preposition stacking.
3. **Verify Battery Gate:** Confirm `publishing_craft_report["passed"]` is `True` and overall `score >= 80.0` before publishing.
