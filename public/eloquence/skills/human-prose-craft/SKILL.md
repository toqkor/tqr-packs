---
name: human-prose-craft
type: Skill
description: Audit and rewrite English, Ukrainian, and Russian prose to strip 22 AI-writing patterns and bureaucratic kantselearyt using Kurylo/Ponomariv/Williams/Orwell laws and human_prose_linter.py.
tags:
  - tqr
  - eloquence
  - human-prose
  - anti-ai-slop
  - kantselearyt
  - editing
  - bilingual
ccm_layer: core-skills
version: 1.2.0
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T22:42:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T22:42:00Z" }
stale_after: "2027-05-29"
tqr_version: "2026.11.29"
---

# Human Prose Craft & Anti-AI-Slop Skill (`human-prose-craft`)

Transform synthetic LLM prose and bureaucratic jargon (*kantselyaryt*) into living, concrete, human-authored text in English (`en`), Ukrainian (`uk`), and Russian (`ru`).

---

## Quick Execution (CLI, Python SDK, MCP)

- **Linter CLI (`human_prose_linter.py`)**:
  ```bash
  PYTHONPATH=~/.config/tqr python3 \
    ${TQR_PACKS_ROOT}/eloquence/scripts/human_prose_linter.py \
    --file path/to/draft.md --lang auto --profile oreilly --json
  ```
- **Python SDK (`audit_human_prose` + `TqrClient`)**:
  ```python
  from domains.eloquence.scripts.human_prose_linter import audit_human_prose

  report = audit_human_prose(draft_text, language="auto", profile="editorial_corpus")
  # Returns: passed, score, language, sentence_len_sigma,
  #          ai_slop_hits, kantselearyt_hits, publishing_craft_report
  ```
- **MCP Battery Gate (`tqr_publishing_craft`)**:
  - `tqr_publishing_craft(text="<markdown>", profile="oreilly|editorial_corpus|kr|pragprog|nostarch|ste", language="en|uk")`

---

## Five-Step Humanization Workflow

1. **Diagnose Before Rewriting**: Run `human_prose_linter.py` on the draft to capture all triggered classes from the 22-pattern taxonomy (`ai_slop_hits`, `kantselearyt_hits`, and `sentence_len_sigma`).
2. **Strip RLHF & Significance Inflation**: Delete chatbot openers (`Certainly!`, `Let's dive in`, `U suchasnomu shvydkoplynnomu sviti`), sycophantic closers, and grandiose claims (`testament to`, `pivotal`, `vidihraye klyuchovu rol`).
3. **Break Formulaic Cadence & Pivots**:
   - Replace contrastive reversal pivots (`It's not X, it's Y` / `Tse ne prosto X, tse Y`) with direct assertions.
   - Cap em-dashes at `<= 2` per `150` words.
   - Vary sentence length so `sentence_len_sigma >= 2.8` (Provost rhythm law: short punch, medium explanation, occasional long cadence).
4. **Eradicate Ukrainian/Russian *Kantselyaryt* & Zombie Nominalizations**:
   - Follow Olena Kurylo, Borys Antonenko-Davydovych, and Oleksandr Ponomariv: replace Russian-calque *kantselyaryt* (`pryymaty uchast` → `braty uchast`, `na protyazi` → `protyahom`, `yavlyayetsya` → `ye`, `danyy pidkhid` → `tsey pidkhid`) and `-uyuchyy/-yuyuchyy` active participles (`isnuyuchyy` → `nayavnyy`, `diyuchyy` → `chynnyy`).
   - Convert passive chains and noun-stacks (`zdiysnyuvaty vykonannya` → `vykonuvaty`, `the implementation of` → `implementing`).
5. **Verify Grounding & Re-Lint**: Ensure every claim has a concrete actor, sensory detail, or verifiable receipt, then re-run `human_prose_linter.py` until `passed == True` and `score >= 80.0`.

---

## When NOT to Use

- Do **not** rewrite verbatim legal statutes, signed contracts, court quotes, raw machine logs, `.qloom`/`.quipu` packets, or historical primary-source quotations where exact wording is evidentiary.
- Do **not** force conversational cadence onto ASD-STE100 (`ste`) safety specifications or terse API reference tables (`kr`), where controlled vocabulary intentionally restricts variation.

---

## Canonical References

- **Bilingual Replacement Matrix (60+ entries, 22 classes)**: [references/bilingual_anti_ai_slop_matrix.md](references/bilingual_anti_ai_slop_matrix.md)
- **Anti-AI-Slop Rulebook (`RB-10`, `ELQ-R109..R120`, `protect_terms` & `verify_semantic_preservation`)**: [../../domains/eloquence/rules/10-anti-ai-slop-and-synthetic-prose-firewall.md](../../rules/10-anti-ai-slop-and-synthetic-prose-firewall.md)
- **World Canon & AI Skills Synthesis**: [../../domains/eloquence/references/human_writing_and_anti_ai_skills_guide.md](../../references/human_writing_and_anti_ai_skills_guide.md)
- **Linter Script**: [../../domains/eloquence/scripts/human_prose_linter.py](../../scripts/human_prose_linter.py)
- **Pre-AI Publishing Craft Skill**: `../publishing-craft/SKILL.md`
- **Specialized Sub-Skills**: [`eloquence-scientific-manuscript`](../eloquence-scientific-manuscript/SKILL.md) · [`eloquence-executive-memo`](../eloquence-executive-memo/SKILL.md) · [`eloquence-voice-ghostwriter`](../eloquence-voice-ghostwriter/SKILL.md) · [`eloquence-persuasive-copy`](../eloquence-persuasive-copy/SKILL.md) · [`eloquence-ukrainian-euphony`](../eloquence-ukrainian-euphony/SKILL.md) · [`asd-ste100`](../asd-ste100/SKILL.md) (context-gated)
