---
type: Skill
name: posix-bash-craft
title: "Posix Bash Craft"
description: "POSIX sh vs Bash 5 engineering craft covering dash portability, strict-mode pitfalls, mapfile/arrays, process substitution, awk/sed/jq pipelines, flock, bats-core, and the 100-LOC escalation rule."
status: draft
tags: [tqr, skill, battery-coding-tdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

## 📐 TQR Concept Contract

```yaml
routing:
  when:
    [
      bash,
      shell,
      posix,
      dash,
      awk,
      sed,
      jq,
      xargs,
      bats,
      cli,
    ]
  reads:
    - domains/coding/shell/README.md
    - domains/coding/shell/01-posix-vs-bash5-idioms.md
    - domains/coding/shell/02-unix-streams-pipelines-and-cli-craft.md
  complements:
    - domains/coding/runbooks/secure-engineering/01-shell-scripting-security.md
  tools: [read_file, write_file, edit_file, run_command, call_mcp_tool]
  artifact: optional
```

# Skill: POSIX & Bash 5 Systems Craft

Enforces portable, deterministic shell engineering: strict separation between POSIX `sh` (`dash`) and Bash 5, strict-mode pitfall avoidance, null-delimited stream processing, safe `jq --arg`, `mktemp`/`flock` concurrency guards, `bats-core` testing, and the 100-LOC escalation rule to Python or Rust.

## ⚡ Core Checklist & `tqr` Integration

1. **Shebang & Boundary:** Use `#!/bin/sh` + `set -eu` only for strict POSIX (`dash`/`ash`) without arrays or `[[`. Use `#!/usr/bin/env bash` + `set -Eeuo pipefail` + `shopt -s inherit_errexit` for Bash 5.
2. **Strict-Mode Traps:** Replace `((x++))` with `((x += 1))`, guard expected zero-match `grep` calls (`{ grep ... || [[ $? -eq 1 ]]; }`), and quote heredocs (`<<'EOF'`) when literal text is required.
3. **Arrays & Process Substitution:** Populate file lists with `mapfile -d '' arr < <(find ... -print0)` and iterate via `< <(...)` so loop variables stay in the parent shell.
4. **Streams & CLI Craft:** Use `awk` for columnar aggregation, `jq --arg`/`--argjson` instead of variable interpolation, `LC_ALL=C sort` for speed, `exec 3>&1` to isolate stdout from logs, `flock` for single-instance locks, `--` before paths, and `NO_COLOR`.
5. **100-LOC Escalation:** When a script exceeds ~100 LOC or requires nested JSON/HTTP retries, rewrite it in Python or Rust.

```python
from tqr import TQRClient

client = TQRClient()
lexicon = client.batteries.run("cs-se-lexicon", text="POSIX dash Bash 5 pipefail mapfile awk jq flock bats-core")
```

```bash
# Lint, format-check, test, and audit shell engineering terminology
tqr battery run cs-se-lexicon --text domains/coding/shell/02-unix-streams-pipelines-and-cli-craft.md --json
shellcheck -x script.sh
bats tests/
```

## Decision Matrix: Shell vs Python/Rust

| Task | Use | Why |
| :--- | :--- | :--- |
| Container entrypoint (no `bash`) | POSIX `sh` (`dash`) + `shellcheck -s sh` | Guaranteed in Alpine/Debian base images |
| <100 LOC Unix tool orchestration | Bash 5 + `set -Eeuo pipefail` + `bats-core` | Arrays, `mapfile -d ''`, `<(...)` |
| Log aggregation / columnar filter | `awk` + `LC_ALL=C sort` | Single-pass C speed vs slow Bash loops |
| >100 LOC, retries, nested JSON | Python or Rust | Proper types, error handling, unit tests |
