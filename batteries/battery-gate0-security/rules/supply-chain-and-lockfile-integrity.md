---
type: Rule
title: "Supply Chain, Lockfile SHA-256, and Packaging Integrity Rule"
description: "Enforce constant-time SHA-256 verification for packs.lock and skills-lock.json, PEP 561 typing markers, and binary artifact quarantine."
trigger: model_decision
globs: "**/pyproject.toml, **/packs.lock, **/skills-lock.json, **/Cargo.lock"
status: draft
tags: [rule, battery, security, supply-chain, lockfile]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Supply Chain, Lockfile SHA-256, and Packaging Integrity Rule (`battery-gate0-security`)

Enforce constant-time SHA-256 verification for packs.lock and skills-lock.json, PEP 561 typing markers, and binary artifact quarantine.

1. **Verify Lockfile Digests in Constant Time:** Validate `packs.lock` and `skills-lock.json` SHA-256 hashes using `hmac.compare_digest` and fail closed on tamper or missing files.
2. **Quarantine Unallowlisted Binaries and Symlinks:** Reject symlinks, `.db`/`.sqlite`, `.so`/`.dll`, and compiled bytecode artifacts from public source repositories.
3. **Preserve Zero-Pack Clean-Room Dependencies:** Keep core `pyproject.toml` dependencies free of static references to optional or private packs.
4. **Ship PEP 561 Markers:** Include empty `py.typed` markers in every typed Python package so downstream static analyzers verify contracts cleanly.
