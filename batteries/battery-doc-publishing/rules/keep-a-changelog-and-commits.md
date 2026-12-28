---
type: Rule
title: "Keep a Changelog and Conventional Commits 1.0.0 Discipline Rule"
description: "Maintain human-readable Keep a Changelog release notes and Conventional Commits 1.0.0 history without leaking private or machine noise."
trigger: model_decision
globs: "**/CHANGELOG.md, **/RELEASE*.md, **/PUBLISH_RECEIPT.json"
status: draft
tags: [rule, battery, publishing, changelog, commits]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Keep a Changelog and Conventional Commits 1.0.0 Discipline Rule (`battery-doc-publishing`)

Maintain human-readable Keep a Changelog release notes and Conventional Commits 1.0.0 history without leaking private or machine noise.

1. **Group Release Notes by Impact:** Organize `CHANGELOG.md` entries under Added, Changed, Fixed, and Security with concrete user-visible summaries.
2. **Format Commits per Conventional Commits 1.0.0:** Use clear `type(scope): summary` headers (`feat`, `fix`, `docs`, `refactor`, `test`, `chore`).
3. **Avoid Literal Loopback Addresses in Markdown:** Represent local server endpoints as `<loopback>:8010` in documentation rather than raw IPv4 literals.
4. **Keep Public OKF Frontmatter Draft-Honest:** Use `status: draft` and `verified: []` until an independent reviewer explicitly verifies the document.
