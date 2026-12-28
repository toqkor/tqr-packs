---
type: Reference
title: "Command Quarantine Screening & Recovery Runbook"
description: "Operational runbook for pre-screening shell snippets against all 17 quarantine rules, verifying prefix-matchability, and querying the commands_fts vault."
tags: [tqr, commands, runbook, quarantine, prefix-matchable]
status: draft
generated: { by: "agent:w11-pub-corpora-a", at: "2026-12-25T12:40:00Z" }
verified: []
stale_after: "2027-06-25"
x-tqr-ccm-layer: runbook
---

# Command Quarantine Screening & Recovery Runbook

## Step 1 — Look Up Safe Curated Recipes

Query `commands_advise` (MCP) or `GET /api/v1/packs/commands/atlas?q=<intent>` before composing ad-hoc shell strings.

## Step 2 — Screen Candidate Commands

Run `commands_quarantine_check` (MCP) or `tqr gate0 --text "<cmd>" --json` to confirm:
- `passed == true` (`0` matches across `CMD_Q01`..`CMD_Q17`), and
- `prefix_check.prefix_matchable == true` (`0` wrapper binaries, shell chains, or command substitutions).

## Step 3 — Query Mounted Read-Only `commands_fts` Vault

Call `search_commands_vault(query, limit=10)` to inspect indexed command history read-only (`mode=ro&immutable=1`). When unmounted, fall back deterministically to the curated in-pack atlas.

## Step 4 — Verify Pack Integrity

```bash
pytest -q -p no:cacheprovider tests
ruff check --no-cache src tests
mypy --strict --warn-unreachable --cache-dir=/dev/null src
tqr publish-audit --strict . --json
```
