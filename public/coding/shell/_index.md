---
type: Reference
title: POSIX & Bash 5 Engineering — Subtopic Index
description: Quick-lookup index for POSIX vs Bash 5 idioms, Unix stream pipelines, file descriptors, locking, and CLI craft.
tags: [tqr, coding, shell, bash, posix, index]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.29"
---

# POSIX & Bash 5 Engineering — Index

| Guide | Core Topics | Primary Failure Mode Prevented |
| :--- | :--- | :--- |
| [01-posix-vs-bash5-idioms.md](./01-posix-vs-bash5-idioms.md) | `dash` vs Bash 5, `set -euo pipefail` pitfalls (`((x++))`), quoting, `mapfile -d ''`, `<(...)` vs subshell variable loss, `<<'EOF'`, `${var:-default}` | `[[` syntax errors in `/bin/sh`, silent loop-counter exits, lost variables after pipes, broken filenames |
| [02-unix-streams-pipelines-and-cli-craft.md](./02-unix-streams-pipelines-and-cli-craft.md) | `awk` state machines, `sed`, `jq --arg`, `find -print0 \| xargs -0 -P`, `LC_ALL=C sort`, `exec 3>&1`, `mktemp`/`flock`, `--` & `NO_COLOR`, `bats-core`, 100-LOC rule | Locale-slow sorts, JSON injection, concurrent job races, unmaintainable >100-LOC shell monoliths |
| [03-defensive-automation-and-text-processing-recipes.md](./03-defensive-automation-and-text-processing-recipes.md) | Multi-line `awk` state machines, `jq --arg`/`-e`/`--stream`, `flock` cron locking, same-FS `mktemp` + `mv` atomic writes, `bats-core` mocking | Truncated log parses, JSON injection, overlapping cron corruption, partial-write config reads, untested shell scripts |

## Related Corpus Links

- **Shell Security Runbook:** [Stage 1 — Shell Scripting Security](../runbooks/secure-engineering/01-shell-scripting-security.md)
- **Operational Skill:** `posix-bash-craft`
