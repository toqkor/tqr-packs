---
type: Reference
title: POSIX sh vs Bash 5 Idioms
description: Navigating the /bin/sh dash vs Bash 5 boundary, strict-mode pitfalls, quoting, arrays with mapfile, process substitution, heredocs, and parameter expansion.
tags: [tqr, coding, shell, posix, bash5, idioms]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.28"
---

# POSIX `sh` vs Bash 5 Idioms

> **The real friction:** You write `[[ -f "$cfg" ]]` and `declare -A counts` in a container entrypoint with `#!/bin/sh`, and Alpine/Debian `dash` crashes on line 3. Or you use `#!/usr/bin/env bash` with `set -euo pipefail`, and `((retries++))` aborts the script on the very first iteration when `retries` is `0`.

---

## 1. The `/bin/sh` (`dash`) vs Bash 5 Boundary

Never put `#!/bin/sh` on a script that uses Bash extensions. On Debian/Ubuntu and Alpine containers, `/bin/sh` is `dash` or `ash`, which strictly implement POSIX `sh` without arrays, `[[ ... ]]`, or `pipefail`.

| Feature | POSIX `sh` (`dash`) | Bash 5 (`#!/usr/bin/env bash`) |
| :--- | :--- | :--- |
| Conditionals | `[ "$a" = "$b" ]` (single `=`) | `[[ $a == "$b" ]]` (no word splitting) |
| Arrays / Maps | None (only positional `$@`) | Indexed `arr=()` + associative `declare -A map=()` |
| Local variables | `local` is common but non-POSIX | `local -r`, `local -n` (namerefs) |
| Strict mode | `set -eu` (no `pipefail`) | `set -Eeuo pipefail` + `shopt -s inherit_errexit` |
| Process substitution | Unsupported | `<(cmd)` and `>(cmd)` |

**When NOT to use Bash 5:** Minimal initramfs, BusyBox/Alpine container entrypoints where `bash` is not installed, or POSIX `Makefile` recipes. In those environments, target pure POSIX `sh` and validate with `shellcheck -s sh`.

---

## 2. `set -euo pipefail` Pitfalls

Strict mode catches unexpected failures, but several constructs trip `set -e` unexpectedly or silently suppress it (see [01-shell-scripting-security.md](../runbooks/secure-engineering/01-shell-scripting-security.md) for security implications).

```bash
#!/usr/bin/env bash
set -Eeuo pipefail
shopt -s inherit_errexit

retries=0
# PITFALL: `((retries++))` evaluates to 0 (falsy -> exit code 1), killing `set -e`!
# IDIOM: Use pre-increment or `+= 1`, which evaluates to >= 1 (exit code 0).
((retries += 1))

# PITFALL: `grep` returns 1 when 0 lines match, aborting a `pipefail` pipeline.
# IDIOM: Explicitly allow exit code 1 for "no match" while still failing on exit code 2 (error).
match_count=0
{ match_count=$(grep -c '^ERROR' /var/log/app.log) || [[ $? -eq 1 ]]; }
```

---

## 3. Quoting, Arrays, and `mapfile -d ''`

Never store lists of paths or CLI flags in a whitespace-delimited string. Use Bash arrays and null-delimited `mapfile -d ''` (Bash 4.4+) so spaces, tabs, and newlines in filenames never break.

```bash
#!/usr/bin/env bash
set -Eeuo pipefail

declare -a log_files=()
# Read null-delimited paths safely into an array
mapfile -d '' log_files < <(find ./logs -maxdepth 2 -type f -name '*.log' -print0)

declare -a grep_flags=(--line-number --with-filename --color=never)
if ((${#log_files[@]} > 0)); then
    grep "${grep_flags[@]}" -- 'TIMEOUT' "${log_files[@]}" || [[ $? -eq 1 ]]
fi
```

---

## 4. Process Substitution `<(...)` vs Subshell Variable Loss

Every stage of a pipeline (`cmd | while ...`) runs in a **subshell**. Any variable modified inside `while` is discarded when the subshell exits. Use process substitution `< <(cmd)` so `while` runs in the current shell.

```bash
#!/usr/bin/env bash
set -Eeuo pipefail

total_bytes=0
# WRONG: `find ... | while read ...` loses `total_bytes` after the loop.
# RIGHT: `< <(...)` keeps the `while` loop in the parent shell process.
while IFS= read -r -d '' file_size; do
    ((total_bytes += file_size))
done < <(find ./build -type f -printf '%s\0')

printf 'Total bytes: %d\n' "$total_bytes"
```

---

## 5. Quoted Heredocs (`<<'EOF'`)

An unquoted heredoc (`<<EOF`) expands `$variables`, `$(commands)`, and backticks inside the body—which silently corrupts generated config files or remote scripts. Quote the delimiter (`<<'EOF'`) whenever literal text is intended.

```bash
cat <<'EOF' > ./nginx_snippet.conf
# `$uri` is preserved literally; the shell will not expand it.
location /health {
    return 200 "$uri ok\n";
}
EOF
```

---

## 6. Parameter Expansion Cheatsheet

Parameter expansion avoids spawning `sed`/`awk`/`basename` subprocesses for simple string transforms.

| Expression | Behavior | Example Use |
| :--- | :--- | :--- |
| `${var:-default}` | Use `default` if `var` is unset or empty | `port=${APP_PORT:-8080}` |
| `${var:?err msg}` | Abort with `err msg` if `var` is unset or empty | `: "${DEPLOY_ENV:?DEPLOY_ENV required}"` |
| `${var#prefix}` / `${var##*/}` | Strip shortest / longest prefix | `filename=${full_path##*/}` |
| `${var%suffix}` / `${var%%.*}` | Strip shortest / longest suffix | `stem=${filename%.tar.gz}` |
| `${var//old/new}` | Replace all occurrences (Bash) | `slug=${title// /-}` |
