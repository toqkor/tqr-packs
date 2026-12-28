---
type: Rule
title: "Declarative Subagent Permissions and File Scoping Rule"
description: "Require every custom subagent persona to declare explicit read_only posture, tool allowlists, skill scopes, and disjoint path ownership."
trigger: model_decision
globs: "**/agents/*.md, **/swarm*.py, **/roster*.py"
status: draft
tags: [rule, battery, multi-agent, permissions, scoping]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Declarative Subagent Permissions and File Scoping Rule (`battery-multi-agent`)

Require every custom subagent persona to declare explicit read_only posture, tool allowlists, skill scopes, and disjoint path ownership.

1. **Declare Persona Frontmatter Explicitly:** Every `agents/*.md` file must include `name`, `role`, `pack`, `model_tier`, `read_only`, `tools`, and `skills`.
2. **Apply Least-Privilege Tool Lists:** Restrict `read_only: true` reviewers and auditors strictly to inspection tools without file-editing capabilities.
3. **Enforce Disjoint Path Ownership:** Never assign overlapping file globs to two concurrent writers in the same wave.
4. **Validate OKF Hygiene on Personas:** Keep all public agent personas 100% English with `status: draft`, `verified: []`, and length <= 8000 chars.
