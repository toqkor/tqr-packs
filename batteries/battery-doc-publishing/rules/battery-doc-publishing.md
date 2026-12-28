---
type: Rule
title: Documentation Publishing Editorial and ADR Rule
description: Enforce Diataxis register isolation, active-voice ASD-STE100 prose clarity, and complete 6-section dialectical ADR rubrics.
trigger: model_decision
globs: "README.md, CHANGELOG.md, docs/**/*.md, **/SKILL.md, **/ADR*.md"
status: draft
tags: [rule, battery, documentation, diataxis, adr, ste100]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: `battery-doc-publishing` Editorial and ADR Invariants

Apply these rules across every public technical document and Architecture Decision Record.

1. **Isolate Diataxis Registers:** Assign one primary register (`tutorial`, `howto`, `reference`, or `explanation`) per document so procedures never tangle with architecture essays.
2. **Write Active Voice Prose:** Replace passive verb constructions with concrete actors and direct active verbs.
3. **Eliminate Em-Dashes and Filler:** Replace em-dashes with colons or separate sentences, and strip vague cliché filler phrases.
4. **Complete Dialectical ADR Rubrics:** Include Status, Context, Alternatives, Trade-offs, Decision, and Consequences in every ADR.
5. **Forbid Raw Script HTML Tags:** Never place raw script HTML tags inside Markdown documentation, and keep host assets at or below `8000` characters.
