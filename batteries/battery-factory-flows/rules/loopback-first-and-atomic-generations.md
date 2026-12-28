---
type: Rule
title: "Loopback-First Testing and Atomic Generation Promotion Rule"
description: "Mandate isolated loopback verification, atomic POSIX os.replace() generation flips, and strict immutability of preserved legacy directories."
trigger: model_decision
globs: "**/factory.yaml, **/config.toml, **/workflows/*.yaml"
status: draft
tags: [rule, battery, factory, generations, loopback-first]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Loopback-First Testing and Atomic Generation Promotion Rule (`battery-factory-flows`)

Mandate isolated loopback verification, atomic POSIX os.replace() generation flips, and strict immutability of preserved legacy directories.

1. **Verify on Isolated Loopback Before Promotion:** Validate services, hooks, and adapters in temporary directories or loopback ports prior to live activation.
2. **Promote State Atomically:** Commit configuration generations via staging directories and POSIX `os.replace()` symlink swaps paired with WAL entries.
3. **Preserve Legacy Directories Read-Only:** Never mutate or delete preserved legacy workspaces during installs, adaptations, or rollbacks.
4. **Respect Open Factory Spec Quarantine Locks:** Reject any `factory.yaml` combining `private_quarantined: true` with `allow_public_release: true`.
