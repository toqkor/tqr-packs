---
type: Rule
title: "Public Skill-Chain Rostra Debate and Eloquence Terminal Gate Rule"
description: "Require public and human-facing skill chains to place rostra-debate followed by an eloquence-* skill in chain[-2:] with eloquence_gate=True."
trigger: model_decision
globs: "**/README.md, **/docs/**/*.md, **/CHANGELOG.md"
status: draft
tags: [rule, battery, publishing, skill-chaining, eloquence]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Public Skill-Chain Rostra Debate and Eloquence Terminal Gate Rule (`battery-doc-publishing`)

Require public and human-facing skill chains to place rostra-debate followed by an eloquence-* skill in chain[-2:] with eloquence_gate=True.

1. **Enforce Terminal Eloquence Gate on Public Chains:** Every human-facing skill chain must end with `rostra-debate` -> `eloquence-*` in `skills[-2:]` and set `eloquence_gate: true`.
2. **Separate Internal Automation Chains Clearly:** Internal diagnostic chains may omit rhetorical stages by setting `eloquence_gate: false`.
3. **Eliminate AI Slop and Bureaucratic Padding:** Use concrete actors, active verbs, measurable claims, and crisp Diataxis structure.
4. **Verify Publication Receipts:** Require `PUBLISH_RECEIPT.json` with `passed: true`, `rostra_verdict: PASS`, and `eloquence_score >= 80.0` on public repos.
