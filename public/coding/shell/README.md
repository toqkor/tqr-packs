---
type: Reference
title: POSIX & Bash 5 Systems Engineering Track
description: Practical idioms for POSIX sh vs Bash 5, strict-mode edge cases, Unix text pipelines, file-descriptor discipline, locking, and CLI craft.
tags: [tqr, coding, shell, bash, posix, unix, cli]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.29"
---

# POSIX & Bash 5 Systems Engineering Track

> **Why this track exists:** A shell script works on your laptop, then fails in an Alpine container because `/bin/sh` is `dash`, silently drops an associative array, or hangs in CI because `((count++))` returned exit code 1 under `set -e`. Mastering the boundary between POSIX `sh` and Bash 5—plus classic Unix stream composition—turns brittle glue scripts into reliable tooling.

## Scope & Complements

This track focuses on **language idioms, portability boundaries, Unix stream pipelines, and CLI craft**. It complements—without duplicating—the security runbook:

| Existing Guide | What It Covers | Link |
| :--- | :--- | :--- |
| **Stage 1 — Shell Scripting Security** | Word-splitting CVEs (CWE-78/88), strict mode security, TOCTOU temp files, input allowlisting | [01-shell-scripting-security.md](../runbooks/secure-engineering/01-shell-scripting-security.md) |

## Track Map

1. **[01-posix-vs-bash5-idioms.md](./01-posix-vs-bash5-idioms.md)** — Distilled from *Advanced Bash-Scripting Guide* and *Bash Notes for Professionals*: `/bin/sh` (`dash`) vs Bash 5 boundary, `set -euo pipefail` traps like `((x++))`, quoting, arrays & `mapfile -d ''`, `<(...)` process substitution vs subshell variable loss, quoted `<<'EOF'`, and parameter expansion `${var:-default}`.
2. **[02-unix-streams-pipelines-and-cli-craft.md](./02-unix-streams-pipelines-and-cli-craft.md)** — Kernighan & Pike Unix environment: idiomatic `awk` state machines, `sed`, safe `jq --arg`, `find -print0 | xargs -0 -P`, `LC_ALL=C sort`, custom FDs (`exec 3>&1`), `mktemp`/`flock`, `--` & `NO_COLOR`, `bats-core`, and the 100-LOC escalation rule to Python/Rust.
3. **[03-defensive-automation-and-text-processing-recipes.md](./03-defensive-automation-and-text-processing-recipes.md)** — Production `awk` multi-line state machines with truncation checks, safe `jq --arg`/`-e` streaming pipelines, `flock` cron-safe locking, same-filesystem atomic file writes, `bats-core` isolated testing, and "When NOT to Use" escalation boundaries.

See [_index.md](./_index.md) for the quick-lookup index, [CHANGELOG.md](./CHANGELOG.md) for release history, and `posix-bash-craft` for the operational skill.
