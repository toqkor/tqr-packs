---
type: Skill
title: Artifacts Domain Pack Operational Skill
name: artifacts
description: Validate Spec-Driven Development (SDD) epic artifact bundles, enforce author != verifier metadata separation, and compute deterministic SHA-256 Merkle artifact ledgers under harness-pack/v1.
status: draft
license: MIT
tags: [tqr, harness-pack, artifacts, sdd, ledger]
generated: { by: "agent:w4-packs-eng", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# `tqr-domain-artifacts` Operational Skill

Use this pack to validate SDD epic trackers (`spec.md`, `plan.md`, `tasks.md`, `walkthrough.md`, `verification.md`), check YAML metadata provenance, and seal bundles with deterministic SHA-256 Merkle digests.

## When to Use

- Checking whether an epic directory holds every required lifecycle stage before implementation or release.
- Computing or verifying a SHA-256 artifact ledger to catch undocumented edits between review and handoff.
- Enforcing `author != verifier` separation on artifact YAML frontmatter.

## When NOT to Use

- Indexing binary artifacts such as archives, images, or compiled binaries.
- Mutating host configuration files or modifying `tqr-core` internals.

## Ordered Workflow

1. Read [ccm/README.md](ccm/README.md) for fast L1 context routing.
2. Run `validate_artifact_bundle()` or invoke MCP tool `artifacts_inspect` with inline `documents` or `root_dir`.
3. Record the returned `merkle_root` and `entries` ledger before handing the epic to an independent verifier.
4. Re-check integrity with `verify_ledger_integrity()` before release; resolve any reported `missing`, `added`, or `modified` paths.

## Critical Invariants

- Never self-verify an artifact: `generated.by` MUST differ from every `verified[].by` actor.
- Keep host skill and rule payloads at or below `8000` characters (`max_hook_chars = 8000`).
- Read [docs/SPECIFICATION.md](docs/SPECIFICATION.md) for normative contracts and [docs/TROUBLESHOOTING_AND_DEBUGGING.md](docs/TROUBLESHOOTING_AND_DEBUGGING.md) for remediation steps.
