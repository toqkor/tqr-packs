---
type: Runbook
title: Stage 1 — Shell Scripting Security
description: Shell is the glue of every build, CI job, container entrypoint, and postinstall hook — and it is the single easiest place to write an injection or a destructive race. The Python cu.
tags:
- tqr
- coding
- security
- secure-engineering
- runbook
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: runbooks
tqr_version: 2026.11.13
---

# Stage 1 — Shell Scripting Security

> **Time:** ~5 hours · **Prerequisites:** none · **Learning objective:** Write Bash/POSIX scripts where the safe pattern is the default — strict mode as a safety net (not error handling), correct quoting, injection-free command construction, race-free temp files, and least privilege.
> **Environment:** bash ≥5 (`brew install bash` on macOS; system bash 3.2 lacks `inherit_errexit`), ShellCheck, shfmt, bats-core.

---

## Why this stage matters

Shell is the glue of every build, CI job, container entrypoint, and `postinstall` hook — and it is the single easiest place to write an injection or a destructive race. The Python curriculum's Stage 1e teaches "the interpreter does what the string says." Shell is the interpreter where that bites hardest: a filename containing `;` or `$(...)` becomes code the moment it reaches an unquoted expansion or `eval`.

Three concrete failure modes this stage eliminates:

1. **Word-splitting + injection.** `rm $file` with `file="a b; rm -rf ~"` deletes your home directory. CWE-78 (OS command injection), CWE-88 (argument injection).
2. **Silent strict-mode failure.** `set -e` is suppressed in dozens of contexts (BashFAQ/105). A script that *looks* fail-fast ships bugs because the guard never fired.
3. **Predictable temp files and TOCTOU.** `/tmp/app.$$` is guessable; check-then-write is a race. CWE-377 (insecure temp file), CWE-367 (TOCTOU).

The maintainer of BashFAQ/105 states plainly: *"My personal recommendation is simple: don't use `set -e`. Add your own error checking instead."* We'll use strict mode **and** explicit checks — belt and suspenders.

---

## Concept 1 — Strict mode is a safety net, not error handling

**Definition.** "Strict mode" is the common `set -euo pipefail` prologue: exit on error (`-e`), error on unset variables (`-u`), and fail a pipeline if any stage fails (`pipefail`).

**Why it matters.** It catches *unanticipated* failures. It does **not** replace handling failures you can anticipate, because `-e` is silently disabled in many syntactic positions.

**Mechanism.** `set -e` does not trigger when a command is: the condition of `if`/`while`/`until`, part of `&&`/`||`, negated with `!`, or inside a function/subshell invoked in those positions. Critically, `local x=$(cmd)` masks `cmd`'s exit status because `local` itself returns 0.

```bash
#!/usr/bin/env bash
set -Eeuo pipefail
shopt -s inherit_errexit          # bash ≥4.4: command substitutions inherit -e
IFS=$'\n\t'                        # safer default field splitting
trap 'echo "ERR line $LINENO: [$BASH_COMMAND] exit $?" >&2' ERR
```

**Anti-pattern ↔ Safe-pattern**

```bash
# ANTI — local masks the failure; errexit never fires
local out=$(risky_cmd)

# SAFE — declare then assign, so $? reflects risky_cmd
local out
out=$(risky_cmd)
```

**Pitfalls.**
- `x=$(cmd)` at top level without `inherit_errexit` still disables `-e` inside `$(...)`.
- `((i++))` returns non-zero when the *result* is 0 (post-increment from 0), killing the script under `-e`. Use `((i+=1))` or `i=$((i+1))`.
- Under `pipefail`, `grep pat f | wc -l` exits non-zero when grep finds nothing (exit 1). Guard it: `{ grep pat f || [[ $? -eq 1 ]]; } | wc -l`.

---

## Concept 2 — Quoting, arrays, and injection

**Definition.** Unquoted expansions undergo word-splitting and glob expansion; attacker-controlled data then becomes multiple arguments or new commands.

**Why it matters.** This is the root of the majority of shell CVEs. The fix is mechanical: quote every expansion, use arrays for argument lists, and never build a command string from data.

**Mechanism.** `"$var"` suppresses word-splitting and globbing. `"${arr[@]}"` expands to one shell word per element. `--` terminates option parsing so `-rf` can't be read as a flag.

```bash
# ANTI                              # SAFE
rm $file                            rm -- "$file"
cmd $OPTS                           opts=(--out "$out" --mode "$m"); cmd "${opts[@]}"
eval "grep $pat $f"                 grep -- "$pat" "$f"
bash -c "proc $input"               bash -c 'proc "$1"' _ "$input"
ssh host "rm -rf $dir"              ssh host -- rm -rf -- "$(printf '%q' "$dir")"
for f in $(ls *.log); do ...        for f in ./*.log; do ...

# Iterate filenames safely (handles spaces, newlines, leading dashes):
find "$dir" -type f -print0 | while IFS= read -r -d '' f; do
  gzip -- "$f"
done
```

**Code-execution sinks to treat like `eval`:** `source "$file"`, arithmetic on untrusted strings (`arr[$(cmd)]` evaluates `cmd`), `trap "$str" SIG`, `xargs` without `-0`, and inherited `BASH_ENV`/`ENV`/`PS4`.

**Pitfalls.** Always `read -r` (otherwise backslashes are mangled). Prefer `printf '%s\n' "$x"` over `echo` (echo mangles `-n`, `-e`, backslashes). Never parse `ls` — use globs or `find -print0`.

---

## Concept 3 — Input validation and parameter expansion

**Definition.** Validate every external input against an allowlist before use; use defensive parameter expansion so unset variables can't expand to something dangerous.

```bash
: "${API_URL:?API_URL must be set}"                 # fail fast if unset/empty
case $mode in build|test|lint) ;; *) die "bad mode: $mode" ;; esac
[[ $port =~ ^[0-9]{1,5}$ ]] && ((port>0 && port<65536)) || die "bad port"
real=$(realpath -e -- "$p") && [[ $real == "$base"/* ]] || die "path escapes base"
rm -rf -- "${DIR:?DIR unset}/"*                     # never expands to /* if DIR empty
cd -- "$dir" || exit                                # SC2164: handle cd failure
```

- Parse options with `getopts` (POSIX) rather than hand-rolling `$1` shifting.
- Validate with allowlists (`case`, regex anchored with `^...$`), never blocklists.
- `${var:?msg}` aborts on unset; `${var:-default}` substitutes; `${var:+alt}` guards.

---

## Concept 4 — Temp files, traps, and races

**Definition.** Create temp files atomically with restrictive permissions; clean up via `trap`; avoid check-then-act patterns.

```bash
umask 077
tmpdir=$(mktemp -d "${TMPDIR:-/tmp}/app.XXXXXXXX")   # O_EXCL create, mode 0700
trap 'rm -rf -- "$tmpdir"' EXIT
trap 'exit 130' INT; trap 'exit 143' TERM            # route signals through EXIT cleanup

# Atomic write: write to temp in the SAME dir, then rename (rename is atomic)
tmp=$(mktemp "${target%/*}/.tmp.XXXXXX")
printf '%s\n' "$data" > "$tmp" && mv -f -- "$tmp" "$target"

# Single-instance lock
exec 9>/run/lock/app.lock; flock -n 9 || die "already running"
```

**Anti-pattern ↔ Safe-pattern**

```bash
# ANTI — predictable name (CWE-377) + TOCTOU (CWE-367)
tmp=/tmp/app.$$; [[ -e $tmp ]] || echo data > "$tmp"

# SAFE — mktemp + noclobber
set -o noclobber
tmp=$(mktemp); printf '%s' data > "$tmp"
```

**Pitfalls.** Secrets in argv are world-visible via `ps`. Pass them on stdin or via a quoted here-doc (`<<'EOF'` disables expansion), or `--password-file=/dev/stdin`. Never `curl ... -H "Authorization: Bearer $TOKEN"` where the whole command is logged.

---

## Concept 5 — Least privilege and sudo

**Definition.** Scripts run with the invoker's privileges; escalation must be narrow and auditable.

**Why it matters.** Linux ignores the setuid bit on scripts entirely. The Google Shell Style Guide: *"SUID and SGID are forbidden on shell scripts."* And sudo itself had a wormable-class bug in 2025.

```bash
# Drop privileges to run a service as an unprivileged user:
setpriv --reuid=svc --regid=svc --init-groups --no-new-privs -- /usr/local/bin/srv
# In a privileged script, reset the environment:
export PATH=/usr/bin:/bin; unset IFS LD_PRELOAD LD_LIBRARY_PATH BASH_ENV ENV
```

**sudoers anti-patterns (all enable shell escape — see GTFOBins):**
- `NOPASSWD` on `vi`/`less`/`find`/`tar`/`env`/`awk` (each can spawn a shell)
- wildcards in command arguments (`cmd *` lets an attacker inject extra flags)
- `SETENV` / `env_keep` of `LD_*`, `BASH_ENV`, `PYTHONPATH`
- Prefer `sudoedit`, `Defaults use_pty, log_output`, and exact command paths.

**CVE-2025-32463 (CVSS 9.3, CISA KEV 2025-09-29).** sudo 1.9.14–1.9.17 resolved paths inside a user-supplied `--chroot`/`-R` **before** the sudoers check, letting any local user load a malicious `nsswitch.conf`/NSS library as root with no sudoers entry. Fixed in **1.9.17p1**. The `chroot` feature is now deprecated. Audit: `sudo --version`; remove `CHROOT=`/`runchroot=` from sudoers; alert on `sudo -R`/`--chroot` in logs.

---

## Concept 6 — Portability and restricted shells

- `/bin/sh` is **dash** on Debian/Ubuntu and **bash 3.2** on macOS. Neither has `inherit_errexit`, `mapfile`, namerefs, or `${var^^}`. For security-relevant scripts, require bash ≥4: `#!/usr/bin/env bash` plus `((BASH_VERSINFO[0]>=4)) || die "need bash 4+"`.
- `rbash` (restricted bash) is **not a security boundary**: any permitted program that can spawn a shell (vi, less, git, python) escapes it. Use namespaces/containers (Stage 3) instead.
- The Google guide's threshold: if a script exceeds ~100 lines or needs non-trivial data structures, rewrite it in Python or Rust.

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — Unquoted expansion (CWE-78)
```bash
cp $src $dst                        # ANTI
cp -- "$src" "$dst"                 # SAFE
```
### Pair 2 — `eval` on data (CWE-95)
```bash
eval "$user_cmd"                    # ANTI
case $user_cmd in start) start ;; stop) stop ;; esac   # SAFE: dispatch table
```
### Pair 3 — `local x=$(...)` masking (logic → security)
```bash
local v=$(auth_check)               # ANTI: errexit suppressed
local v; v=$(auth_check)            # SAFE
```
### Pair 4 — Predictable temp (CWE-377)
```bash
out=/tmp/out.$$                     # ANTI
out=$(mktemp)                       # SAFE
```
### Pair 5 — Secret in argv (CWE-214)
```bash
mysql -u u -p"$PASS"               # ANTI: visible in ps
mysql --defaults-extra-file=<(printf '[client]\npassword=%s\n' "$PASS")  # SAFE
```
### Pair 6 — Pipe to shell (CWE-494)
```bash
curl https://x/install.sh | sh      # ANTI: no verification
curl -fsSLo i.sh https://x/install.sh; sha256sum -c i.sh.sha256 && bash i.sh  # SAFE
```
### Pair 7 — Unchecked `cd` (CWE-252)
```bash
cd "$dir"; rm -rf ./*               # ANTI: if cd fails, deletes cwd
cd -- "$dir" || exit; rm -rf ./*    # SAFE
```
### Pair 8 — Word-split loop over `ls`
```bash
for f in $(ls); do rm "$f"; done    # ANTI
for f in ./*; do [[ -e $f ]] && rm -- "$f"; done   # SAFE
```

---

## Try-it-yourself prompts

```bash
# 1. Predict: does the script exit? i starts at 0.
set -e; i=0; ((i++)); echo reached

# 2. Predict the output for file='a b'
file='a b'; printf '%s\n' $file   # vs  printf '%s\n' "$file"

# 3. Predict what pipefail does here when pattern is absent
set -o pipefail; grep zzz /etc/hostname | wc -l; echo "exit=$?"

# 4. Predict: is the temp file name guessable?
echo "/tmp/build.$$"; mktemp /tmp/build.XXXXXX
```
(Answers: 1 → exits before `echo` because `((i++))` returns 1 when result is 0 under `-e`; use `((i+=1))`. 2 → two lines vs one line. 3 → non-zero exit from grep propagates; `echo` still runs but `$?` of the pipeline is 1. 4 → `$$` is the PID, predictable; mktemp is not.)

---

## Hands-on lab — `safe_run.sh` library + bats tests

**Goal.** A small sourced library providing `require_cmd`, `with_tmpdir`, `safe_rm`, and `confirm_dangerous`, all ShellCheck-clean and bats-tested.

```bash
# safe_run.sh
# shellcheck shell=bash
set -Eeuo pipefail; shopt -s inherit_errexit 2>/dev/null || true

die() { printf 'error: %s\n' "$*" >&2; exit 1; }
require_cmd() { command -v "$1" >/dev/null 2>&1 || die "missing: $1"; }

with_tmpdir() {            # with_tmpdir cmd args... ; $TMPD is set for the callee
  local TMPD; TMPD=$(mktemp -d "${TMPDIR:-/tmp}/sr.XXXXXXXX")
  trap 'rm -rf -- "$TMPD"' RETURN
  TMPD="$TMPD" "$@"
}

safe_rm() {               # refuse to delete outside an explicit base
  local base=$1 target; shift
  for target in "$@"; do
    target=$(realpath -m -- "$target")
    [[ $target == "$(realpath -- "$base")"/* ]] || die "refuse: $target escapes $base"
    rm -rf -- "$target"
  done
}
```

```bash
# test_safe_run.bats  (bats-core)
setup() { load safe_run.sh; }
@test "safe_rm refuses escape" { run safe_rm /tmp/base /etc/passwd; [ "$status" -ne 0 ]; }
@test "require_cmd fails on missing" { run require_cmd definitely_not_a_cmd; [ "$status" -ne 0 ]; }
```

**Verify.**
```bash
shellcheck -x safe_run.sh        # expect: no findings
shfmt -d safe_run.sh             # expect: no diff
bats test_safe_run.bats          # expect: all pass
```

Add `.shellcheckrc` to the repo:
```
enable=all
external-sources=true
```

---

## Tools used in this stage

| Tool | Install | Catches | Misses |
|---|---|---|---|
| ShellCheck | `brew/apt install shellcheck` | SC2086 unquoted, SC2155 `local` masking, SC2164 unchecked `cd`, SC2115 `${var:?}`, SC2048 `$@` quoting | logic bugs, races |
| shfmt | `brew install shfmt` | formatting, parse errors (`shfmt -d`) | security semantics |
| bats-core | `brew install bats-core` | behavioral tests of failure paths | static issues |
| GTFOBins (ref) | web | which binaries enable shell escape | — |

Put `enable=all` and `external-sources=true` in `.shellcheckrc`; run `shellcheck -x` in pre-commit and CI.

---

## References

- Google Shell Style Guide — `https://google.github.io/styleguide/shellguide.html`
- ShellCheck wiki (per-code) — `https://www.shellcheck.net/wiki/`
- BashFAQ/105 "Why doesn't set -e do what I expected?" — `https://mywiki.wooledge.org/BashFAQ/105`
- BashPitfalls — `https://mywiki.wooledge.org/BashPitfalls`
- OWASP OS Command Injection Defense Cheat Sheet — `https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html`
- SEI CERT POSIX coding rules — `https://wiki.sei.cmu.edu/confluence/display/c`
- CVE-2025-32463 (sudo chroot) — `https://www.sudo.ws/security/advisories/` and CISA KEV
- GTFOBins — `https://gtfobins.github.io`
- `man` pages: `bash(1)`, `mktemp(1)`, `flock(1)`, `setpriv(1)`, `getopts`

---

## Connections

- **Python curriculum Stage 1e** — injection prevention; the argv-list / parameterized-API discipline is identical, one interpreter down.
- **Stage 2 (this collection)** — privilege, `setpriv`, capabilities, and the sudo CVE are detailed there.
- **Stage 3** — container entrypoints are shell; apply every rule here to `ENTRYPOINT` scripts.
- **Stage 4** — `postinstall`/activation hooks are shell; the Shai-Hulud worm rode `preinstall`/`postinstall`.

---

## Self-check

1. Name three contexts where `set -e` is silently disabled.
2. Why is `local v=$(cmd)` a security-relevant bug, not just a style issue?
3. What does `--` do, and why does it matter for `rm`?
4. Why is `/tmp/f.$$` unsafe and `mktemp` safe?
5. How do you iterate filenames that may contain spaces or newlines?
6. Why is `rbash` not a security boundary?
7. What did CVE-2025-32463 exploit, and what's the fix?
8. Why pass secrets on stdin rather than argv?

<details><summary>Answers</summary>

1. Condition of `if`/`while`/`until`; left of `&&`/`||`; negated with `!` (also inside functions/subshells called from those positions). 2. `local` returns 0, so `$?` reflects `local`, not `cmd`; under `-e` the failure is masked — an auth/validation check can "succeed" when it failed. 3. Terminates option parsing; a file named `-rf` is then treated as an operand, not flags. 4. `$$` (PID) is predictable, enabling symlink/TOCTOU attacks; `mktemp` uses `O_EXCL` and an unguessable suffix with mode 0600/0700. 5. `find ... -print0 | while IFS= read -r -d '' f`. 6. Any permitted program that can exec a shell (vi, less, git) escapes it. 7. sudo resolved `--chroot` paths before the sudoers check, allowing root via a malicious NSS config; fixed in 1.9.17p1 (chroot deprecated). 8. argv is visible to any user via `ps`/`/proc/<pid>/cmdline`.
</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** strict mode catches the unexpected; *you* must handle the expected. Quote everything, pass arguments as arrays, and never build a command string from data.
- **For future →** every new script starts from the `safe_run.sh` prologue (`set -Eeuo pipefail`, `inherit_errexit`, ERR trap, `umask 077`) and a `.shellcheckrc` with `enable=all`.
- **Automate it →** `shellcheck -x` and `shfmt -d` in pre-commit (`repo: local`, `language: system`); bats in CI; grep for `eval`, `curl .* | sh`, and unquoted `$` in review.
- **Watch out for →** macOS's bash 3.2 silently ignoring `inherit_errexit` — install bash 5 and assert the version.
- **Post-mortem →** for every shell incident, ask: which expansion was unquoted? which strict-mode guard was suppressed? which temp file was predictable? File the answer and add a ShellCheck rule or a bats test.

---

**Docs →** Store at `GENERIC_GUIDES/secure-engineering/01-shell-scripting-security.md`.
**Next:** `02-unix-linux-wsl-macos-hardening.md` — OS-Level Security.
