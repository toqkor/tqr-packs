---
type: Rule
title: "SemVer Impact Classification and harness-pack/v1.1 Compatibility Rule"
description: "Preserve backward compatibility across harness-pack/v1 and v1.1 hookspecs using optional defaulted parameters and tolerant normalizers."
trigger: model_decision
globs: "**/pack.toml, **/schemas/*.json, **/sdk/**/*.py"
status: draft
tags: [rule, battery, genesis, semver, compatibility]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: SemVer Impact Classification and harness-pack/v1.1 Compatibility Rule (`battery-genesis-sdk`)

Preserve backward compatibility across harness-pack/v1 and v1.1 hookspecs using optional defaulted parameters and tolerant normalizers.

1. **Extend Hookspecs Additively:** Add new optional parameters with safe defaults rather than mutating existing hook signatures.
2. **Accept Both v1 and v1.1 Protocols:** Keep `PackRegistry` and pack manifests compatible across `harness-pack/v1` and `harness-pack/v1.1`.
3. **Normalize Legacy Payloads Tolerantly:** Convert v1 dictionaries smoothly into typed v1.1 frozen dataclasses without breaking existing packs.
4. **Pin `core_api_range` Explicitly:** Declare accurate compatible version bounds in every `pack.toml` manifest.
