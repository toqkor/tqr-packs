---
type: Rule
title: "Cascade Context Mapping (CCM) and Progressive Disclosure Rule"
description: "Enforce compact L0/L1 routers, zero duplicate knowledge copies, and bounded on-demand loading across pack skills and rules."
trigger: model_decision
globs: "**/ccm/README.md, **/SKILL.md, **/pack.toml"
status: draft
tags: [rule, battery, genesis, ccm, progressive-disclosure]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Cascade Context Mapping (CCM) and Progressive Disclosure Rule (`battery-genesis-sdk`)

Enforce compact L0/L1 routers, zero duplicate knowledge copies, and bounded on-demand loading across pack skills and rules.

1. **Maintain L0 -> L1 -> L2 -> L3 -> L4 Cascade:** Route agents from concise pack indexes (`ccm/README.md`) to targeted skills, rules, and verification scripts.
2. **Prevent Context Bloat:** Keep every `SKILL.md` and `rules/*.md` file focused and strictly at or below `8000` characters.
3. **Link Instead of Duplicating:** Reference canonical schemas and shared helpers in `tqr-core` rather than copy-pasting divergent implementations.
4. **Recompile Pack Genesis After Structural Changes:** Refresh `genesis/pack_genome.json` and `genesis/PACK_RECONSTRUCTION_SPEC.md` whenever modules or assets change.
