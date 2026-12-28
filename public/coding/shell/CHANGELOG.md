---
type: Reference
title: POSIX & Bash 5 Engineering Track — Changelog
description: Versioned history of guides and recipes in the POSIX and Bash 5 engineering track.
tags: [tqr, coding, shell, bash, posix, changelog]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T23:45:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-28T23:45:00Z" }
stale_after: "2027-05-29"
ccm_layer: L2
tqr_version: "2026.11.29"
---

# POSIX & Bash 5 Engineering Track — Changelog

## `2026.11.29`

- **Added [03-defensive-automation-and-text-processing-recipes.md](./03-defensive-automation-and-text-processing-recipes.md):** Covers production `awk` multi-line state machines, safe `jq --arg`/`--argjson`/`-e` pipelines, `flock` cron-safe locking, same-filesystem atomic writes (`mktemp` + `mv`), `bats-core` isolated testing, and explicit "When NOT to Use" boundaries.
- **Updated [README.md](./README.md) & [_index.md](./_index.md):** Registered guide `03` and bumped `tqr_version` to `2026.11.29`.

## `2026.11.28`

- **Initial Track Release:** Published `01-posix-vs-bash5-idioms.md`, `02-unix-streams-pipelines-and-cli-craft.md`, `README.md`, and `_index.md`.
