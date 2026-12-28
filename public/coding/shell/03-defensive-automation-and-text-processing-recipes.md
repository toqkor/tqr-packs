---
type: Reference
title: Defensive Automation and Text-Processing Recipes
description: Production awk state machines, safe jq --arg pipelines, flock cron-safe locking, atomic file writes, bats-core testing, and explicit escalation boundaries.
tags: [tqr, coding, shell, bash, awk, jq, flock, atomic, bats-core]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T23:45:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-28T23:45:00Z" }
stale_after: "2027-05-29"
ccm_layer: L2
tqr_version: "2026.11.29"
---

# Defensive Automation and Text-Processing Recipes

> **The real friction:** A cron job overlaps with yesterday's slow run and corrupts a shared state file mid-write. Elsewhere, an unquoted `jq` filter breaks on an apostrophe in a service description, an `awk` script silently drops multi-line stack traces, and a cleanup script ships without a single `bats-core` test.

---

## 1. Production `awk` State Machines

When records span multiple lines—such as `BEGIN_JOB` / `END_JOB` log blocks or INI sections—model explicit state variables inside `awk` instead of chaining fragile `grep -A` and `sed` pipelines.

```bash
#!/usr/bin/env bash
set -Eeuo pipefail

# Extract failed job summaries from multi-line worker logs in one pass.
awk '
  /^JOB_START / {
    job_id = $2
    in_job = 1
    status = "UNKNOWN"
    err_line = ""
    next
  }
  in_job && /^STATUS / {
    status = $2
    next
  }
  in_job && /^ERROR / && err_line == "" {
    sub(/^ERROR /, "")
    err_line = $0
    next
  }
  in_job && /^JOB_END$/ {
    if (status == "FAILED") {
      printf "%s\t%s\n", job_id, (err_line != "" ? err_line : "unspecified")
    }
    in_job = 0
  }
  END {
    if (in_job) {
      printf "%s\tTRUNCATED_RECORD\n", job_id > "/dev/stderr"
      exit 2
    }
  }
' worker.log
```

Notice the `END` block: if a log ends mid-record (`in_job == 1`), `awk` emits a diagnostic to stderr and exits `2` rather than silently succeeding on a truncated file.

### When NOT to Use `awk`

- **RFC 4180 CSV with quoted commas or embedded newlines:** Naive `awk -F,` splits `"ACME, Corp"` into two columns. Escalate to Python's `csv` module or `miller` (`mlr`).
- **Deeply nested JSON or YAML:** Regex-matching structured trees breaks on key reordering; use `jq` or `yq`.

---

## 2. Safe `jq` `--arg` & Streaming Pipelines

Interpolating shell variables inside single- or double-quoted `jq` filters creates command and query injection bugs whenever an input contains quotes or brackets. Bind external values with `--arg` (string), `--argjson` (parsed JSON), or `--slurpfile` (array from file), and validate schemas with `jq -e`.

```bash
#!/usr/bin/env bash
set -Eeuo pipefail

target_env="staging"
min_latency_ms=250

# Filter NDJSON metrics safely and emit compact JSON lines (-c)
jq -c -e \
  --arg env "$target_env" \
  --argjson threshold "$min_latency_ms" \
  'select(.environment == $env and (.latency_ms | numbers) >= $threshold)
   | {service: .service_name, latency_ms: .latency_ms, region: .region}' \
  metrics.ndjson
```

### Key `jq` Production Flags

- **`-c` (compact output):** Emits one JSON object per line (NDJSON), keeping downstream `xargs` or `while IFS= read -r` loops fast and unambiguous.
- **`-e` (exit status):** Exits non-zero if the last output value is `false` or `null`, turning missing fields into explicit pipeline failures.
- **`--stream`:** Parses multi-hundred-megabyte JSON arrays incrementally without loading the entire DOM into RAM.

### When NOT to Use `jq`

- **High-throughput multi-gigabyte analytics:** `jq` is single-threaded and allocates per-node DOM objects. Use DuckDB, `polars`, or Rust `serde_json` streaming for multi-GB datasets.

---

## 3. Cron-Safe Locking with `flock`

PID files (`if [ -f /var/run/job.pid ]`) suffer from race conditions between checking and creating the file, plus stale locks after a `SIGKILL`. Kernel-managed `flock` locks close automatically when the process exits or crashes.

```bash
#!/usr/bin/env bash
set -Eeuo pipefail

lock_file="/var/lock/nightly-index-sync.lock"
exec 9>"$lock_file"

# -n: fail immediately if another instance holds the lock
if ! flock -n 9; then
    printf 'skip: nightly-index-sync already active\n' >&2
    exit 0
fi

# Lock stays held on FD 9 until the script exits
printf 'running nightly-index-sync (pid=%d)\n' "$$" >&2
```

Use `flock -w 30 9` instead of `-n` when a short wait is acceptable before aborting. Keep the lock file path outside world-writable `/tmp` (prefer `/run/lock` or a service-owned runtime directory) to prevent symlink or denial-of-service interference.

### When NOT to Use `flock`

- **Network filesystems (NFSv3, SMB):** Local `flock` does not coordinate reliably across hosts on many network mounts. Use a distributed lease (PostgreSQL advisory lock, Etcd, or S3 conditional `If-None-Match: *`) for multi-host mutual exclusion.

---

## 4. Atomic File Writes (`mktemp` + Same-Filesystem `mv`)

Writing directly to a target config or manifest (`> "$target"`) truncates the file before the generator finishes, exposing partial writes to concurrent readers. Create a temporary file in the **same directory** as the target so `mv` executes a single atomic `rename(2)` syscall.

```bash
#!/usr/bin/env bash
set -Eeuo pipefail

write_atomic() {
    local target_path="$1"
    local target_dir
    target_dir=$(dirname -- "$target_path")

    local staging_file
    staging_file=$(mktemp "${target_dir}/.tmp.XXXXXX")
    trap 'rm -f -- "$staging_file"' RETURN

    # Generate payload into staging file
    cat > "$staging_file"

    # Set final permissions before swapping into place
    chmod 0644 -- "$staging_file"
    mv -f -- "$staging_file" "$target_path"
}

printf '{"version": 42, "status": "ready"}\n' | write_atomic "./state/manifest.json"
```

Creating `staging_file` inside `target_dir` instead of `/tmp` guarantees both files reside on the same filesystem mount; cross-filesystem `mv` falls back to copy-and-unlink, which is **not** atomic.

### When NOT to Use `mktemp` + `mv`

- **Append-only telemetry logs:** Atomic replace rewrites the entire file each call. For high-frequency event streams, append with line-buffered writes (`< PIPE_BUF` bytes) or use a proper log daemon.

---

## 5. Testing Shell Tools with `bats-core`

Untested shell scripts rot silently when flags or OS utilities drift. `bats-core` isolates each test case, captures `$status` and `$output`, and lets you stub external binaries via a temporary `PATH` directory without touching system state.

```bash
#!/usr/bin/env bats

setup() {
    TEST_SANDBOX=$(mktemp -d)
    MOCK_BIN="${TEST_SANDBOX}/bin"
    mkdir -p "$MOCK_BIN"
    export PATH="${MOCK_BIN}:${PATH}"
}

teardown() {
    find "$TEST_SANDBOX" -mindepth 1 -delete 2>/dev/null || true
    rmdir "$TEST_SANDBOX" 2>/dev/null || true
}

@test "rejects missing input file with exit code 2" {
    run ./scripts/summarize_jobs.sh "${TEST_SANDBOX}/missing.log"
    [ "$status" -eq 2 ]
    [[ "$output" == *"input file not found"* ]]
}
```

### When NOT to Use `bats-core` Alone

- **Complex enterprise logic (>100 LOC):** If your `bats` suite needs dozens of mock binaries and JSON fixtures to test branching rules, the script has outgrown Bash. Rewrite the logic in Python or Rust with native unit tests.
