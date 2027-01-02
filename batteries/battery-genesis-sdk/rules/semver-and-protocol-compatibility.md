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
5. **Preserve Module-Scoped AST Residency for the Evolution Shock Governor:** When splitting large pack modules, keep existing published `ClassDef` and `FunctionDef` nodes AST-defined in their original `.py` file rather than moving them behind `import` re-exports, and append new dataclass fields or parameters strictly as keyword-optional defaulted tails so `extract_pack_genotype` classifies upgrades as `ADAPTIVE_ADDITIVE` (`breaking = 0`).
6. **Return Literal CLI Lists and Verify Live Flat-XDG Convergence:** Return an explicit literal command list (such as `return ["<cmd>"]`) directly inside `register_cli_commands` in `plugin.py` even when delegating parser setup to a helper module so static AST genotype extraction matches live runtime discovery (`breaking = 0`). Gate non-trivial pack upgrades through `versions check`, `plugin install --link --apply`, `heal --apply`, `adapt --apply-live-hosts`, `ci/run_ci_drift_gate.py`, `ci/run_ecosystem_matrix_gate.py`, and `drift`.
