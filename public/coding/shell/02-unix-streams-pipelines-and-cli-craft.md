---
type: Reference
title: Unix Streams, Pipelines, and CLI Craft
description: Kernighan & Pike stream composition with awk state machines, sed, jq --arg, find -print0 | xargs -0 -P, LC_ALL=C sort, custom FDs, flock, bats-core, and the 100-LOC escalation rule.
tags: [tqr, coding, shell, unix, awk, jq, cli, bats]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.28"
---

# Unix Streams, Pipelines, and CLI Craft

> **The real friction:** A Bash `while read` loop processes 200,000 log lines in 45 seconds instead of 0.3 seconds in `awk`. Or someone interpolates `"$user_val"` directly into a `jq` filter string, breaking on quotes. Or a 350-line Bash script grows nested JSON parsing and retries—long past the point where it should have been Python or Rust.

---

## 1. `awk` State Machines & `sed` Stream Edits

Use `awk` when you need columnar extraction, aggregation, or multi-line state machines in a single pass—never a Bash `while read` loop calling `cut`/`tr` per line.

```bash
# Aggregate HTTP 5xx counts per upstream service in one pass
awk '
  $9 ~ /^5[0-9][0-9]$/ { errors[$3]++ }
  END {
    for (svc in errors) {
      printf "%s\t%d\n", svc, errors[svc]
    }
  }
' access.log | LC_ALL=C sort -k2,2nr
```

Use `sed` for simple line-oriented substitutions or range extraction (`sed -n '/^BEGIN/,/^END/p'`). When in-place editing is required, remember GNU `sed -i` vs BSD/macOS `sed -i ''` differ; writing to a `mktemp` file and `mv`ing atomically is portable everywhere.

---

## 2. Safe `jq` Argument Passing (`--arg` / `--argjson`)

Never interpolate shell variables into a `jq` filter string (`jq ".id = \"$id\""`). Pass values via `--arg` (string) or `--argjson` (typed JSON) so `jq` handles escaping.

```bash
#!/usr/bin/env bash
set -Eeuo pipefail

service_name="auth-gateway"
max_retries=3

jq -n \
  --arg svc "$service_name" \
  --argjson retries "$max_retries" \
  '{service: $svc, retries: $retries, enabled: true}'
```

---

## 3. Parallel Pipelines (`find -print0 | xargs -0 -P`) & `LC_ALL=C sort`

- **`find ... -print0 | xargs -0 -P4`:** Processes null-delimited paths safely across 4 parallel workers without breaking on spaces or newlines.
- **`LC_ALL=C sort`:** Forces byte-order comparison instead of UTF-8 locale collation, making `sort` and `uniq` **5x–20x faster** and deterministic across machines.

```bash
LC_ALL=C find ./artifacts -type f -name '*.json' -print0 \
  | xargs -0 -P 4 -n 1 jq -e . >/dev/null
```

---

## 4. Custom File Descriptors (`exec 3>&1`), `mktemp`, and `flock`

When a function must return a value on stdout *and* log progress without polluting stdout, duplicate stdout to FD 3 or send logs strictly to stderr (`>&2`). For single-instance cron/CI scripts, use `flock` on a lockfile and `mktemp -d` with a `trap` cleanup handler.

```bash
#!/usr/bin/env bash
set -Eeuo pipefail

tmp_dir=$(mktemp -d)
clean_temp_dir() {
    local dir="$1"
    find "$dir" -mindepth 1 -delete 2>/dev/null || true
    rmdir "$dir" 2>/dev/null || true
}
trap 'clean_temp_dir "$tmp_dir"' EXIT

# Acquire non-blocking exclusive lock on FD 9
exec 9>"${tmp_dir}/sync.lock"
if ! flock -n 9; then
    printf 'Another sync job is running.\n' >&2
    exit 1
fi

# Preserve original stdout on FD 3 while redirecting logs
exec 3>&1
printf 'progress: starting sync\n' >&2
printf 'result=ok\n' >&3
```

---

## 5. CLI Craft: `--` Terminator, `NO_COLOR`, and `bats-core`

- **End-of-options (`--`):** Always pass `--` before user-supplied paths (`grep -- "$pattern" "$file"`) so a filename starting with `-` is never parsed as a flag.
- **`NO_COLOR` standard:** Honor `NO_COLOR` (when non-empty) and non-TTY stdout (`[[ -t 1 ]]`) before emitting ANSI escape codes.
- **Testing with `bats-core`:** Put script logic into functions guarded by `if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then main "$@"; fi` so `bats` tests can `source` the script and test functions in isolation.

```bash
use_color() {
    [[ -z "${NO_COLOR:-}" && -t 1 ]]
}
```

---

## 6. The 100-LOC Escalation Rule

| Signal | Action |
| :--- | :--- |
| Script < 100 LOC, mostly orchestrating Unix tools (`git`, `tar`, `jq`, `awk`) | Keep in POSIX `sh` or Bash 5 with `shellcheck` + `bats-core` |
| Script > 100 LOC, or needs nested data structures, HTTP retries, or complex parsing | **Escalate to Python** (stdlib/`httpx`/`click`) or **Rust** (`clap`/`serde`) |

**When NOT to use shell:** Never write JSON/XML parsers, retry state machines with backoff, or concurrent worker pools in Bash when Python or Rust is available on the host.
