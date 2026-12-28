---
type: Reference
title: Gap-Topic Security Guide for a Python/Rust/conda Engineer (2025–2026)
description: The biggest risks you aren't yet covering come from your local toolchain and developer environment, not from application code. The 2025–2026 incidents that hit developers were.
tags:
- tqr
- coding
- security
- gap-curriculum
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L2
tqr_version: 2026.11.13
---

# Gap-Topic Security Guide for a Python/Rust/conda Engineer (2025–2026)

The biggest risks you aren't yet covering come from your local toolchain and developer environment, not from application code. The 2025–2026 incidents that hit developers were:

- a sudo chroot root escalation exploited in the wild (CVE-2025-32463)
- runc container escapes (CVE-2025-31133/52565/52881)\[1\]
- an unauthenticated Docker Desktop Engine API reachable from containers (CVE-2025-9074)\[2\]
- typosquatted crates (faster_log/async_println)\[3\]
- self-propagating worms in npm and VS Code extensions (Shai-Hulud, GlassWorm)\[4\]\[5\]
- MCP client RCEs (CVE-2025-6514, CVE-2025-49596)\[6\]
- tag-repointing and git hook attacks (CVE-2025-30066, CVE-2025-48384)\[7\]\[8\]

Treat each of these surfaces as untrusted input with a blast radius. Put a sandbox and a pinned, verifiable reference in front of each one.

## TL;DR

- **Harden the dev box before the code.** Use `set -euo pipefail` with `inherit_errexit` and ShellCheck, but don't treat strict mode as error handling. Patch sudo to ≥1.9.17p1, runc to ≥1.2.8/1.3.3, Docker Desktop to ≥4.44.3, and OpenSSH to 10.x (DSA removed, ML-KEM hybrid key exchange by default). Score systemd units with `systemd-analyze security`. Run containers rootless with `--cap-drop=ALL --read-only --security-opt=no-new-privileges`. Keep secrets off WSL `/mnt/c`.
- **Pin by immutable identity everywhere.** That means container digests, `pre-commit autoupdate --freeze` SHAs, GitHub Action SHAs, `Cargo.lock` with `--locked`, and conda/pixi lockfiles with sha256. Make `cargo deny check` and `cargo audit` merge gates, and add `cargo vet` for high-assurance crates. Tags are mutable: attackers repointed tj-actions tags v1–v45.0.7 at a malicious commit.
- **Enforce the Agents Rule of Two in code, not prompts, for MCP and agent harnesses.**
  - MCP servers MUST NOT accept tokens that weren't issued to them (no token passthrough).
  - Clients must show the full command before launching a local server.
  - Hash tool manifests so a rug-pull (tool redefined after approval) is detected.
  - Sandbox untrusted servers and allowlist their egress.
  - The 2026-07-28 MCP spec removed protocol sessions, so state handles are now your auth problem.

## Key Findings

| Area | 2025–2026 change | Action |
|---|---|---|
| sudo | CVE-2025-32463 (CVSS 9.3, sudo 1.9.14–1.9.17) added to CISA KEV 29 Sep 2025; chroot option deprecated | Upgrade to 1.9.17p1+; remove `CHROOT=`/`runchroot=` from sudoers\[9\]\[10\] |
| OpenSSH | 10.0 (9 Apr 2025): DSA removed, `mlkem768x25519-sha256` default, new `sshd-auth` binary; 9.9p2 fixed CVE-2025-26465/26466 | Ed25519/FIDO2 keys; upgrade |
| Containers | runc escapes disclosed 5 Nov 2025 (fixed 1.2.8/1.3.3/1.4.0-rc.3);\[1\]\[11\] Docker Desktop CVE-2025-9074 (fixed 4.44.3) | Patch; run untrusted images in gVisor or a microVM |
| Dev env | Shai-Hulud npm worm (Sep 2025, 500+ packages) and 2.0 (Nov 2025); GlassWorm VS Code worm (Oct 2025); git CVE-2025-48384 in KEV (25 Aug 2025)\[5\]\[12\]\[13\] | SHA-pin hooks and actions; control extension updates; patch git |
| Rust | faster_log/async_println typosquats (8,424 downloads) | `cargo deny` sources allowlist; review new dependencies |
| MCP | 2026-07-28 stateless spec; mcp-remote CVE-2025-6514 (9.6), Inspector CVE-2025-49596 (9.4)\[6\]\[14\]\[15\] | mcp-remote ≥0.1.16, Inspector ≥0.14.1; bind state handles to the verified user |
| Agents | Meta Agents Rule of Two (31 Oct 2025); OWASP Agentic Top 10 2026 (9 Dec 2025)\[16\]\[17\] | Map harness tiers to the Rule of Two and the ASI01–ASI10 IDs |

---

## 1. Bash / Shell Scripting Security

Sources:
- Google Shell Style Guide (https://google.github.io/styleguide/shellguide.html)
- ShellCheck wiki (https://www.shellcheck.net/wiki/)
- BashFAQ/105 and BashPitfalls (https://mywiki.wooledge.org/BashFAQ/105)
- POSIX Shell Command Language
- OWASP OS Command Injection Defense Cheat Sheet
- SEI CERT POSIX rules

### 1.1 Strict mode is a safety net, not error handling

BashFAQ/105 lists many contexts where `set -e` is silently suppressed. Its maintainer's personal recommendation is "don't use set -e. Add your own error checking instead."\[18\] Use strict mode **plus** explicit checks.

```bash
#!/usr/bin/env bash
set -Eeuo pipefail
shopt -s inherit_errexit          # bash ≥4.4: $(...) inherits errexit
trap 'echo "err line $LINENO: $BASH_COMMAND ($?)" >&2' ERR
```

| Anti-pattern | Failure | Safe pattern |
|---|---|---|
| `local v=$(cmd)` | `local` returns 0 and masks cmd's failure | `local v; v=$(cmd)` |
| `x=$(deploy)` | bash disables errexit inside `$(...)` | `inherit_errexit`, or `$(set -e; deploy)` (ShellCheck SC2311) |
| `if myfunc; then` / `myfunc \|\| true` | errexit is off for the **whole** body of `myfunc` | Make functions return explicit statuses |
| `((i++))` with `i=0` | Expression evaluates to 0, returns 1, script exits | `((i+=1))` |
| `grep pat f \| wc -l` under pipefail | A no-match exit (1) kills the script | `{ grep pat f \|\| [[ $? -eq 1 ]]; } \| wc -l` |

### 1.2 Quoting, arrays, and injection

```bash
# ANTI                          # SAFE
rm $file                        rm -- "$file"
cmd $OPTS                       opts=(--out "$out"); cmd "${opts[@]}"
eval "grep $pat $f"             grep -- "$pat" "$f"
bash -c "proc $input"           bash -c 'proc "$1"' _ "$input"
ssh h "rm -rf $d"               ssh h -- rm -rf -- "$(printf '%q' "$d")"
find . -exec sh -c "x {}" \;    find . -exec sh -c 'x "$1"' _ {} \;

find "$dir" -type f -print0 | while IFS= read -r -d '' f; do gzip -- "$f"; done
```

- Always use `read -r`, and prefer `printf '%s\n'` over `echo`.
- Never parse `ls`.
- Use `--` or a `./` prefix so a filename like `-rf` isn't read as an option.
- Other code-execution sinks:
  - `source "$file"`
  - arithmetic on untrusted strings (`a[$(cmd)]` is evaluated)
  - `trap "$str"`
  - `xargs` without `-0`
  - inherited `BASH_ENV`/`ENV`/`PS4`

### 1.3 Input validation and parameter expansion

```bash
: "${API_URL:?API_URL must be set}"
case $mode in build|test|lint) ;; *) die "bad mode" ;; esac
[[ $port =~ ^[0-9]{1,5}$ ]] && ((port>0 && port<65536)) || die "bad port"
real=$(realpath -e -- "$p") && [[ $real == "$base"/* ]] || die "path escapes base"
rm -rf -- "${DIR:?}/"*            # never expands to /* if DIR is unset
cd -- "$dir" || exit              # SC2164
```

Parse options with `getopts`. Validate against allowlists, never blocklists.

### 1.4 Temp files, traps, races

```bash
umask 077
tmpdir=$(mktemp -d "${TMPDIR:-/tmp}/app.XXXXXXXX")   # O_EXCL, mode 0700
trap 'rm -rf -- "$tmpdir"' EXIT
trap 'exit 130' INT; trap 'exit 143' TERM            # route signals through EXIT
exec 9>/run/lock/app.lock; flock -n 9 || die "running"
```

- Names like `/tmp/x.$$` are predictable, which opens symlink attacks (CWE-377).
- Check-then-write (`[[ -e f ]] && > f`) is a TOCTOU race. Use `set -o noclobber`, or write a temp file in the **same directory** and `mv -f` it into place (rename is atomic).
- Secrets passed in argv show up in `ps`. Pass them on stdin instead, e.g. a quoted here-doc (`<<'EOF'` disables expansion) or `--defaults-extra-file=/dev/stdin`.

### 1.5 Privilege

- Linux ignores setuid on scripts, and the Google guide says "SUID and SGID are *forbidden* on shell scripts." Use sudo or `setpriv --reuid=svc --regid=svc --init-groups --no-new-privs`.
- sudoers anti-patterns:
  - `NOPASSWD` on editors, pagers, `find`, `tar` or `env` (all have shell escapes; check GTFOBins)
  - wildcards in arguments
  - `SETENV`/`-E`

  Prefer `sudoedit` and `Defaults use_pty,log_output`.
- **CVE-2025-32463**: sudo 1.9.14–1.9.17 resolved paths inside a user-supplied `--chroot` **before** checking sudoers. A local user could load a malicious `nsswitch.conf`/NSS library as root even without a sudoers entry. Fixed in 1.9.17p1.\[19\] CISA added it to KEV on 29 Sep 2025, with a federal deadline of 20 Oct 2025.\[20\]
- In privileged scripts, reset `PATH` and never trust `IFS`, `LD_*` or `BASH_ENV`.

### 1.6 Portability and restricted shells

- `/bin/sh` is dash on Debian and bash 3.2 on macOS. macOS bash 3.2 lacks `inherit_errexit`, `mapfile` and namerefs. Use `#!/usr/bin/env bash` with Homebrew bash 5, or guard with `((BASH_VERSINFO[0]>=4))`.
- `rbash` is **not** a security boundary: any allowed program that can spawn a shell (vi, less, git) escapes it. Use namespaces or containers instead.
- The Google guide's rule: over ~100 lines, rewrite in Python or Rust.

### 1.7 Tooling

| Tool | Install | Catches | Misses |
|---|---|---|---|
| ShellCheck | `brew/apt install shellcheck` | SC2086 unquoted expansion, SC2155 `local` masking, SC2164 unchecked `cd`, SC2311 errexit suppression (via `enable=`) | Logic bugs, races |
| shfmt | `brew install shfmt` | Formatting and parse errors (`shfmt -d`) | Security semantics |
| bats-core | `brew install bats-core` | Behavioral tests of failure paths | — |

Put `enable=all` and `external-sources=true` in `.shellcheckrc`.

---

## 2. Unix / Linux / WSL / macOS OS-Level Security

Sources:
- Man pages: `capabilities(7)`, `namespaces(7)`, `seccomp(2)`, `acl(5)`, `systemd.exec(5)`, `systemd-analyze(1)`, `auditctl(8)`, `sshd_config(5)`
- Kernel docs: no_new_privs, seccomp_filter, Landlock, LSM (https://docs.kernel.org)
- Arch Wiki Security; CIS Benchmarks (conceptually)
- Microsoft WSL config (https://learn.microsoft.com/windows/wsl/wsl-config)
- OpenSSH release notes

### 2.1 Permissions, ACLs, special bits, capabilities

```bash
umask 027; install -m 0600 /dev/null ~/.config/app/token
setfacl -m u:ci:rx /srv/artifacts; setfacl -d -m g:devs:rwX /srv/shared
find / -xdev \( -perm -4000 -o -perm -2000 \) -type f 2>/dev/null   # audit setuid/setgid
sudo setcap 'cap_net_bind_service=+ep' /usr/local/bin/srv          # instead of setuid root
getcap -r / 2>/dev/null; capsh --print
```

- Turn on the kernel link and file protections: `fs.protected_symlinks=1`, `protected_hardlinks=1`, `protected_regular=2`, `protected_fifos=2`.
- Mount `/tmp` and `/dev/shm` with `nosuid,nodev,noexec`.
- Capability anti-patterns:
  - `cap_sys_admin` (effectively root)
  - `cap_dac_read_search` (read any file)
  - `cap_setuid` on an interpreter

### 2.2 Namespaces, seccomp, Landlock, LSMs

```bash
unshare --user --map-root-user --mount --net --pid --fork --mount-proc bash   # no-root sandbox
```

- Unprivileged user namespaces underpin rootless containers and bubblewrap, but they are also a large kernel attack surface. Ubuntu 24.04 restricts them through AppArmor (`kernel.apparmor_restrict_unprivileged_userns=1`).
- In practice you get seccomp-bpf through systemd `SystemCallFilter=`, Docker's default profile, or bubblewrap `--seccomp`. Always set `SystemCallArchitectures=native`.
- **Landlock** (≥5.13; TCP rules since 6.7) is an unprivileged, self-imposed filesystem and network sandbox. The `landlock` Rust crate makes it a good fit for CLIs that parse untrusted files.
- AppArmor (path-based) example:
  ```
  profile srv /usr/local/bin/srv {
    include <abstractions/base>
    /etc/srv/** r,  owner /var/lib/srv/** rw,  deny /home/** rwx,
  }
  ```
  Load and inspect with `apparmor_parser -r`, `aa-status`, `aa-complain` and `aa-logprof`.
- SELinux:
  ```bash
  semanage fcontext -a -t httpd_sys_content_t '/srv/site(/.*)?'
  restorecon -Rv /srv/site
  ausearch -m AVC | audit2why
  ```
  Never run `setenforce 0`. Use per-domain permissive mode while building policy.

### 2.3 systemd unit hardening

`systemd-analyze security <unit>` scores exposure from 0 (locked down) to 10 (unsafe). Harden, then re-score.\[21\]

```ini
# systemctl edit myapp.service
[Service]
DynamicUser=yes
NoNewPrivileges=yes
ProtectSystem=strict
ReadWritePaths=/var/lib/myapp
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectKernelLogs=yes
ProtectControlGroups=yes
ProtectProc=invisible
CapabilityBoundingSet=
RestrictAddressFamilies=AF_UNIX AF_INET AF_INET6
RestrictNamespaces=yes
RestrictSUIDSGID=yes
LockPersonality=yes
MemoryDenyWriteExecute=yes      # breaks JITs
SystemCallArchitectures=native
SystemCallFilter=@system-service
SystemCallFilter=~@privileged @resources @mount @debug
UMask=0077
IPAddressDeny=any
IPAddressAllow=localhost
```

- The score is a heuristic, so don't chase 0.
- `ProtectSystem=strict` needs `ReadWritePaths=`.\[22\]
- Most directives also work in `systemctl --user` units, which makes them useful for sandboxing local MCP servers.

### 2.4 auditd

```bash
auditctl -w /etc/sudoers -p wa -k sudoers
auditctl -a always,exit -F arch=b64 -S execve -F euid=0 -F auid>=1000 -F auid!=unset -k root_exec
ausearch -k sudoers -i     # persist in /etc/audit/rules.d; "-e 2" makes the rules immutable
```

To catch CVE-2025-32463 attempts, alert on `sudo -R`/`--chroot` and on user-writable `*/etc/nsswitch.conf` files.\[23\]

### 2.5 OpenSSH

OpenSSH 10.0 (9 Apr 2025):
- removed DSA
- made `mlkem768x25519-sha256` (hybrid post-quantum) the default key exchange
- split user authentication into a separate `sshd-auth` binary
- dropped finite-field DH from server defaults\[24\]

OpenSSH 9.9p2 (18 Feb 2025) fixed CVE-2025-26465 (client MitM when `VerifyHostKeyDNS` is on) and CVE-2025-26466 (pre-auth DoS).\[25\]

```bash
ssh-keygen -t ed25519 -a 100; ssh-keygen -t ed25519-sk -O resident -O verify-required
ssh -Q kex | grep mlkem; ssh-audit host     # pip install ssh-audit
```
```
# ~/.ssh/config
Host *
  IdentitiesOnly yes
  ForwardAgent no            # use ProxyJump instead
  HashKnownHosts yes
  StrictHostKeyChecking ask
  VerifyHostKeyDNS no
# sshd_config.d/10-hardening.conf
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
AuthenticationMethods publickey
AllowGroups ssh-users
X11Forwarding no
AllowAgentForwarding no
AllowTcpForwarding no
```

For teams, SSH certificates (`ssh-keygen -s ca -V +8h`) beat sprawling `authorized_keys` files and trust-on-first-use.

### 2.6 Encryption at rest

Use age (with sops for structured files) to encrypt files, e.g. `age -R ~/.ssh/id_ed25519.pub -o f.age f`. Keep GPG for OpenPGP signing and interop, or sign with SSH keys or gitsign instead.

### 2.7 Firewall

```bash
ufw default deny incoming; ufw allow from 192.168.1.0/24 to any port 22 proto tcp; ufw enable
```

For nftables, use `policy drop` on input, accept established traffic and `lo`, and add an output allowlist on build boxes. **Docker-published ports bypass ufw**, so bind them to `<bind_host>` or filter in the `DOCKER-USER` chain.

### 2.8 WSL2

WSL2 is a VM, but **interop bridges it to your Windows user**:
- Linux processes can run `powershell.exe` as you.
- Windows can read your distro through `\\wsl.localhost\`.

```ini
# /etc/wsl.conf (distro for untrusted work)
[automount]
options = "metadata,umask=077,fmask=077"   # umask/fmask only apply with metadata
[interop]
enabled = false
appendWindowsPath = false
[boot]
systemd = true
```
```ini
# %UserProfile%\.wslconfig
[wsl2]
networkingMode=mirrored
firewall=true
```

Run `wsl --shutdown` to apply the changes. Rules:

- **Never store Linux secrets on `/mnt/c`** (DrvFs over 9p). Without `metadata`, `chmod 600` does nothing, and Windows processes, sync tools and antivirus can read the files.\[26\] Keep `~/.ssh`, keys, conda environments and repos on the ext4 VHDX.
- Bind dev servers to <bind_host>. In mirrored mode, `0.0.0.0` can be reachable from the LAN.
- Use a separate distro per trust level (`wsl --import`).
- Defender scans files that cross the boundary. Don't blanket-exclude `\\wsl$`.

### 2.9 macOS

```bash
spctl --assess -vv App.app; codesign --verify --deep --strict -vv App.app; csrutil status
security add-generic-password -s pypi-token -a "$USER" -w
TOKEN=$(security find-generic-password -s pypi-token -w)
```

- macOS 15 removed the Control-click Gatekeeper bypass.
- Binaries fetched with `curl` get no quarantine attribute, so Gatekeeper never checks them. Verify hashes yourself.
- Full Disk Access (a TCC grant) attaches to the terminal app. Use a separate terminal without it for untrusted work.
- `sandbox-exec` (Seatbelt) is deprecated but still works.

---

## 3. Container / OCI / Sandbox Security (local)

Sources:
- Docker security and rootless docs (https://docs.docker.com/engine/security/)
- OCI specs
- NIST SP 800-190 (https://csrc.nist.gov/pubs/sp/800/190/final)
- CIS Docker Benchmark (conceptually)
- distroless and Chainguard docs
- gVisor, Firecracker, bubblewrap

### 3.1 Incidents

- **runc (disclosed 5 Nov 2025):**
  - CVE-2025-31133: runc bind-mounted the container's `/dev/null` over masked paths without verifying it, so a symlink race made `/proc/sys/kernel/core_pattern` writable.\[27\]
  - CVE-2025-52565: a `/dev/console` mount race that happens before maskedPaths are applied.\[27\]
  - CVE-2025-52881: redirected LSM label writes that can neuter AppArmor/SELinux.\[28\]

  Fixed in 1.2.8, 1.3.3 and 1.4.0-rc.3. A malicious image or Dockerfile with custom mounts is enough, so **builds** are exposed too.\[11\]\[29\]
- **Docker Desktop CVE-2025-9074 (CVSS 9.3, Aug 2025):** containers could reach the Engine API at `192.168.65.7:2375` with no authentication, even with Enhanced Container Isolation on.\[2\] Two POSTs (create with a host bind mount, then start) gave host file access. Fixed in 4.44.3.\[30\]
- **The docker group is root:** `docker run -v /:/host alpine chroot /host sh`.\[31\] Never mount `docker.sock`.

### 3.2 Dockerfile hardening

```dockerfile
# syntax=docker/dockerfile:1
FROM python:3.13-slim@sha256:<digest> AS build
WORKDIR /src
COPY pyproject.toml uv.lock ./
RUN --mount=type=secret,id=idx_token,env=UV_INDEX_TOKEN pip install uv && uv sync --frozen --no-dev
COPY src/ src/
FROM gcr.io/distroless/python3-debian12:nonroot@sha256:<digest>
COPY --from=build --chown=65532:65532 /src /app
USER 65532:65532
HEALTHCHECK CMD ["/app/.venv/bin/python","-m","app.health"]
ENTRYPOINT ["/app/.venv/bin/python","-m","app"]
```

| Anti-pattern | Safe pattern |
|---|---|
| `FROM x:latest` | Pin by digest and let Renovate bump it |
| `ARG/ENV TOKEN`, `COPY .env` | `RUN --mount=type=secret` (ARG and ENV show up in `docker history`) |
| No `USER` | Numeric non-root UID |
| `curl \| sh`, bare `ADD https://` | `ADD --checksum=sha256:...`, or verify before running |
| Shell-form `CMD` | Exec form, so PID 1 receives signals |
| No `.dockerignore` | Exclude `.git .env* *.pem .venv target/ .ssh` |

Distroless and Chainguard images have no shell or package manager, so attackers get no post-exploitation tooling. Debug with `:debug` variants.

### 3.3 Runtime flags

```bash
docker run --rm --user 65532:65532 --cap-drop=ALL --security-opt=no-new-privileges:true \
  --read-only --tmpfs /tmp:noexec,nosuid,size=64m --network=none \
  --pids-limit=256 --memory=512m --cpus=1 -p <bind_host>:8080:8080 img@sha256:<digest>
```

- Compose equivalents: `read_only`, `cap_drop: [ALL]`, `security_opt: ["no-new-privileges:true"]`, `pids_limit`.\[32\]
- Never use: `--privileged`, a mounted `docker.sock`, `--pid/--network=host`, `SYS_ADMIN`, or `seccomp=unconfined`.
- **Rootless Docker** (`dockerd-rootless-setuptool.sh install`) or **Podman** (rootless by default) means an escape lands on your UID rather than root.\[31\] Your UID still owns your keys, so keep the flags above.\[33\]

### 3.4 Scanning, SBOM, signing

| Tool | Catches | Misses |
|---|---|---|
| Trivy (`brew install trivy`) | OS and language CVEs, misconfigurations, secrets, licenses | Vendored or static code without metadata |
| Grype (`brew install grype`) | CVEs from an image or SBOM | Same as Trivy |
| Docker Scout | CVEs plus base-image upgrade recommendations | Docker-centric |
| Syft (`brew install syft`) | SPDX/CycloneDX SBOMs | — |

Sign and attest by digest: `cosign sign`, `cosign attest --type cyclonedx`, and `docker buildx build --provenance=mode=max --sbom=true`.

### 3.5 Stronger isolation

| Option | Boundary | Use for |
|---|---|---|
| runc + seccomp/caps | Shared kernel | Your own images |
| gVisor (`--runtime=runsc`) | User-space kernel | Untrusted code, agent code execution |
| Kata / Firecracker | MicroVM | Disposable per-task VMs, CI for untrusted PRs |

**bubblewrap** is unprivileged and minimal (Flatpak and Claude Code use it):

```bash
bwrap --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --proc /proc --dev /dev \
  --tmpfs /tmp --bind "$PWD" /work --chdir /work --unshare-all --die-with-parent --new-session \
  -- python3 untrusted.py          # add --share-net only if network is needed
```

- **firejail** ships convenient profiles but is a **setuid-root** binary with a history of local root bugs (e.g., CVE-2022-31214). Prefer bubblewrap, systemd-run or containers.
- For reproducibility: pin digests and lockfiles, set `SOURCE_DATE_EPOCH`, use BuildKit `rewrite-timestamp=true`, and compare builds with `diffoscope`.

---

## 3b. Developer-Environment Security (conda, pre-commit, direnv, editors, git)

### 3b.1 Incidents that define the threat model

- **tj-actions/changed-files, CVE-2025-30066 (Mar 2025).** Per NVD, "tags v1 through v45.0.7 were affected on 2025-03-14 and 2025-03-15 because they were modified by a threat actor to point at commit 0e58ed8." GitHub Advisory GHSA-mrrh-fwg8-r2c3 counts "over 23,000 repositories" affected; the fix is v46.0.1. CISA traced it to `reviewdog/action-setup@v1` (CVE-2025-30154) and added both to KEV. **Tags are mutable.**
- **Shai-Hulud (Sep 2025).** CISA (23 Sep 2025) said a "self-replicating worm… has compromised over 500 packages."\[5\] It works like this:
  - a `"postinstall": "node bundle.js"` hook runs TruffleHog to harvest GitHub PATs and AWS/GCP/Azure keys\[34\]\[35\]
  - the secrets go to a public `Shai-Hulud` repository\[5\]
  - it pushes a `shai-hulud-workflow.yml` that exfiltrates repository secrets\[36\]
  - it republishes the victim's other npm packages\[5\]

  CISA's advice: pin to versions released "prior to Sept. 16, 2025," rotate credentials, and use phishing-resistant MFA.\[5\]
- **Shai-Hulud 2.0 (21–23 Nov 2025).** Switched to `"preinstall": "node setup_bun.js"` (installs the Bun runtime). It persists by registering self-hosted GitHub runners via `discussion.yaml`. Per Datadog, if it can neither replicate nor exfiltrate, it attempts to delete the user's home directory. Datadog Security Labs (25 Nov 2025) counted 796 unique backdoored npm packages totaling over 20 million weekly downloads, and Wiz reported 25,000+ repositories exposing secrets.
- **GlassWorm (Oct 2025 onward).** A self-propagating VS Code extension worm on Open VSX and the Microsoft Marketplace.\[4\]
  - It hides JavaScript in **invisible Unicode variation selectors**.\[37\]
  - It uses Solana for command and control.\[38\]
  - It steals npm, GitHub, Open VSX and git credentials and targets 49 wallet extensions.\[39\]
  - It installs SOCKS proxies and VNC.\[38\]
  - Koi Security found it on 17 Oct 2025 in seven Open VSX extensions with over 35,800 installs (per SecurityWeek). Because extensions **auto-update by default**, every developer who had them installed was infected with no user interaction. More waves followed in Nov 2025.\[40\]
- **git CVE-2025-48384 (CVSS 8.1, patched 8 Jul 2025, KEV 25 Aug 2025).** A `.gitmodules` path ending in `\r`, plus a symlink into `.git/hooks`, gives code execution on `clone --recursive` on Linux and macOS. Fixed in 2.43.7, 2.44.4, 2.45.4, 2.46.4, 2.47.3, 2.48.2, 2.49.1 and 2.50.1.\[8\]\[41\]\[42\]

### 3b.2 pre-commit

The docs say: "pre-commit assumes that the value of rev is an immutable ref (such as a tag or SHA) and will cache based on that."\[43\] Tags are not immutable, so a hook maintainer whose account is compromised can execute code on every developer machine and CI runner.

```bash
pre-commit autoupdate --freeze   # "Store 'frozen' hashes in rev instead of tag names"
#   rev: 0161422b4e09b47536ea13f49e786eb3616fe0d7  # frozen: v2.4.0
```

- Review autoupdate diffs the way you review dependency bumps.
- pre-commit.ci autoupdates **weekly** by default and preserves the exact `# frozen: <tag>` format. A community report (Oct 2026) says other SHA-pin formats were reverted to tags.\[44\]\[45\]
- Prefer `repo: local` hooks with `language: system` for tools already installed from your lockfile (ruff from `uv.lock`, shellcheck from pixi). That removes a second supply chain.
- Hooks run with all of your credentials. Run untrusted hook repos only in containers pinned by digest.
- Apply the same rule to Actions (`uses: actions/checkout@<sha> # v4`), enforce SHA pinning by org policy, and lint workflows with `zizmor`.

### 3b.3 conda / mamba / pixi

```bash
conda config --set channel_priority strict          # docs: required when mixing defaults + conda-forge
conda create -n x --override-channels -c conda-forge python=3.13
conda config --set safety_checks enabled; conda config --set extra_safety_checks true
conda export --name env --file conda-lock.yaml      # native lockfiles: conda ≥26.5
conda create --name env --file conda-lock.yaml      # skips the solver
pixi install --locked                               # CI: fail if pixi.lock is stale (sha256+md5 per pkg)
conda list --explicit --md5 > spec.txt
```

- `flexible` priority lets a lower-priority channel shadow a package name.\[46\] Use `strict` plus `--override-channels` in CI, and pin internal packages to their channel (`mychannel::pkg`).
- pixi gap: PyPI packages may be locked **without sha256** when the index doesn't publish one (pixi issue #7099).\[47\]
- Packages' `post-link` scripts run arbitrary shell. Only conda-forge has review.
- Never set `ssl_verify false`. Point it at a CA bundle instead.

### 3b.4 direnv

direnv loads an `.envrc` only after `direnv allow`. Approvals live in `$XDG_DATA_HOME/direnv/allow`, and editing the file requires approving it again.\[48\]\[49\] Remaining risks:
- `git pull` followed by an unread `direnv allow` means running remote code.
- Files that `.envrc` sources weren't re-checked. **direnv ≥2.38.0** adds `require_allowed`, which the docs recommend "where you execute code from the lockfile (for example pixi's activation scripts or npm postinstall scripts)". `layout pixi` adds `pixi.toml` and `pixi.lock` to the watch list automatically.\[50\]

```bash
require_allowed pixi.lock pyproject.toml
layout pixi
export API_TOKEN="$(security find-generic-password -s api-token -w)"   # never commit secrets
```

### 3b.5 git

- Repo-local config can execute commands: `core.hooksPath`, `core.fsmonitor`, `core.sshCommand`, `diff.external`, `filter.*`, `include.path`. Never run git inside an untrusted tarball's `.git`.
- `safe.directory` (git 2.35.2, CVE-2022-24765) makes git refuse repositories owned by another user. Don't set `'*'` globally.\[51\]\[52\]
- Set `git config --global transfer.fsckObjects true` and `protocol.file.allow user`.
- Share hooks via a reviewed `.githooks/` directory and `core.hooksPath`.\[53\]

### 3b.6 Editors and dotfiles

- VS Code extensions run with full user privileges, with no sandbox. On publish-credential machines:
  - set `"extensions.autoUpdate": false`
  - keep Workspace Trust on, since `.vscode/tasks.json`, interpreter paths and `.devcontainer/` all execute
  - use the `extensions.allowed` policy (VS Code 1.96+)
  - be wary of Open VSX forks (Cursor, VSCodium)
  - open untrusted repos in Dev Containers
- Detect invisible Unicode:
  ```bash
  grep -rnP '[\x{FE00}-\x{FE0F}\x{E0100}-\x{E01EF}\x{200B}-\x{200F}\x{202A}-\x{202E}\x{2066}-\x{2069}]' .
  ```
- Dotfiles:
  - scan with `gitleaks`
  - load secrets lazily from Keychain or age
  - keep no writable directories early in `PATH`
  - set `HISTCONTROL=ignorespace`
- Lockfiles:
  - commit them
  - install with frozen flags (`uv sync --frozen`, `cargo build --locked`, `npm ci`)
  - treat a hash change without a version change as a red flag
  - set `npm config set ignore-scripts true` (pnpm 10 blocks dependency lifecycle scripts by default)

---

## 4. Rust Security (lighter scope)

Sources:
- RustSec (https://rustsec.org)
- cargo-deny book (https://embarkstudios.github.io/cargo-deny/)
- cargo-vet book (https://mozilla.github.io/cargo-vet/)
- cargo-auditable (https://github.com/rust-secure-code/cargo-auditable)
- Rust Secure Code WG
- Cargo book
- Clippy lints (https://rust-lang.github.io/rust-clippy/)
- ANSSI Secure Rust Guidelines

### 4.1 Supply-chain tools

| Tool | Catches | Misses |
|---|---|---|
| `cargo audit` (`cargo install cargo-audit --locked`) | RustSec advisories (vulnerable, unmaintained, unsound, yanked) in `Cargo.lock`; `cargo audit bin` on auditable binaries | Unreported malicious crates |
| `cargo deny check` | Advisories plus **licenses**, **bans** (crates, duplicates, wildcards, build scripts) and **sources** (unknown registries or git) | What code actually does\[54\] |
| `cargo vet` | Requires every dependency version to be audited by you or imported trusted orgs (Mozilla, Google, ISRG…); supports delta audits | High effort\[55\] |
| `cargo auditable build` | Embeds the dependency list in the binary, scannable by Trivy, Grype, Syft, osv-scanner | Not a scanner |
| cargo-geiger / cargo-cyclonedx / cargo-crev | `unsafe` counts / SBOM / web-of-trust reviews | — |

```toml
# deny.toml
[advisories]
version = 2
yanked = "deny"
[bans]
wildcards = "deny"
multiple-versions = "warn"
[sources]
unknown-registry = "deny"
unknown-git = "deny"
[licenses]
version = 2
allow = ["MIT","Apache-2.0","BSD-3-Clause","ISC","Unicode-3.0"]
```

Baseline: `cargo deny check` as a blocking gate, `cargo audit` on a daily schedule, and `cargo vet` for crates that parse untrusted input or handle secrets.

### 4.2 Typosquatting, lockfiles, build scripts

- **faster_log / async_println** were published on 25 May 2025. They cloned `fast_log` (README, repository link, working code) and added a payload that scanned `*.rs` files for Solana/Ethereum keys and POSTed them to a Cloudflare Worker.\[56\] They reached 7,181 + 1,243 = **8,424 downloads** before removal on 24 Sep 2025,\[57\] and no crates depended on them.\[58\] Copy crate names from docs and check `cargo info <crate>` (Cargo ≥1.82).
- Commit `Cargo.lock` for libraries and binaries alike. In CI, use `--locked`, or `--frozen` for offline builds. Pin the toolchain in `rust-toolchain.toml`. Use `cargo tree -d` / `-i` to investigate dependencies, and `default-features = false`.
- **build.rs and proc-macros run arbitrary code at compile time.** That includes `cargo check` and rust-analyzer when you open a project. Cargo has no built-in sandbox, so for untrusted projects run `cargo fetch`, then `cargo build --offline` inside `bwrap --unshare-net` or a container. cargo-deny can allowlist which crates may have build scripts.

### 4.3 Errors, overflow, randomness

```rust
#[derive(Debug, thiserror::Error)]
pub enum ParseError { #[error("too large: {0}")] TooLarge(usize), #[error("bad header")] BadHeader }
pub fn parse(b: &[u8]) -> Result<Msg, ParseError> {
    let hdr = b.get(..4).ok_or(ParseError::BadHeader)?;   // not b[..4], which panics
    let n = u32::try_from(len)?;                          // not `len as u32`
    let total = n.checked_add(hdr_len).ok_or(ParseError::TooLarge(len))?;
    /* ... */
}
// apps: anyhow::Result + .with_context(|| ...)
```

- Panics on untrusted input are a DoS vector. Use `?`, `.get()` and `checked_*` instead of `unwrap`, indexing or `/`.
- Overflow **panics in debug and wraps silently in release**. Set `overflow-checks = true` and `panic = "abort"` in `[profile.release]` for security-sensitive binaries, and say what you mean with `checked_`, `saturating_` or `wrapping_`. Cap `Vec::with_capacity(untrusted_len)`.
- Randomness:
  - rand 0.9 (Jan 2025) renamed `thread_rng()` to `rand::rng()`; `rand::random::<[u8;32]>()` is a CSPRNG.
  - For OS entropy with minimal dependencies, use `getrandom::fill(&mut buf)` (0.3).
  - Never use `SmallRng`, fixed seeds or `fastrand` for secrets.

### 4.4 Secrets, serde, constant time, TLS

```rust
#[derive(zeroize::Zeroize, zeroize::ZeroizeOnDrop)] struct Key([u8; 32]);
let pw: secrecy::SecretString = read_pw()?.into();  // Debug prints [REDACTED]
use secrecy::ExposeSecret; auth(pw.expose_secret());
use subtle::ConstantTimeEq; if mac.ct_eq(&expected).into() { /* ok */ }   // not ==
#[derive(serde::Deserialize)] #[serde(deny_unknown_fields)] struct Req { name: String }
```

- **zeroize** doesn't cover copies made by moves or reallocations, swap, or core dumps. Use `LimitCORE=0` or `PR_SET_DUMPABLE`. Never derive `Debug` on secret holders.
- **serde with untrusted input:**
  - cap the input size before parsing
  - keep serde_json's default recursion limit of 128
  - `serde_yaml` has been unmaintained since 2024, so check fork alias limits
  - bincode 2 needs `with_limit`
  - prefer tagged enums to `untagged`
  - parse into validated types with `TryFrom`
- **TLS:** prefer **rustls** (TLS 1.2/1.3 only, memory-safe; aws-lc-rs is the default provider since 0.23) with `rustls-platform-verifier`, over `native-tls`. Grep CI for `danger_accept_invalid_certs`.

### 4.5 Lints

```toml
[lints.rust]
unsafe_code = "forbid"
[lints.clippy]
unwrap_used = "deny"
expect_used = "warn"
panic = "deny"
indexing_slicing = "warn"
arithmetic_side_effects = "warn"
as_conversions = "warn"
string_slice = "warn"
dbg_macro = "deny"
```

Run `cargo clippy --all-targets -- -D warnings`. Unsafe code and FFI are where Rust's memory-safety CVEs come from. `forbid` excludes them from your own crates, and cargo-geiger and cargo-vet cover your dependencies. The Rust 2024 edition (1.85, Feb 2025) made `std::env::set_var` `unsafe`, so pass configuration explicitly instead.

---

## 5. MCP Security (protocol level)

Sources:
- MCP Security Best Practices (https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices)
- Authorization Security Considerations (https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations)
- 2026-07-28 changelog
- RFCs 9700, 8707, 9728, 9068, 8693
- Invariant Labs mcp-injection-experiments

### 5.1 Spec state (Nov 2026)

What the 2026-07-28 revision changes:
- It removes "protocol-level sessions and the Mcp-Session-Id header" and the `initialize` handshake.\[15\]
- Each request carries its version and capabilities in `_meta`.\[15\]
- Cross-call state uses "explicit, server-minted handles passed as ordinary tool arguments" (SEP-2567).\[15\]
- Streamable HTTP requests carry `MCP-Protocol-Version` and `Mcp-Method`/`Mcp-Name` headers. A header/body mismatch must be rejected (400, JSON-RPC error -32020).\[59\]
- List responses become cacheable.
- Roots, Sampling and Logging are deprecated.

The security consequence is **state handle hijacking**. Servers "MUST NOT treat possession of a state handle as authentication," SHOULD generate handles with a secure RNG, and SHOULD bind them as `<user_id>:<handle>`, with the user ID taken from the verified token.\[60\] Servers may still support legacy versions, so harden both code paths.

### 5.2 OAuth 2.1 resource server, no token passthrough

- An MCP HTTP server is an OAuth 2.1 resource server. It publishes RFC 9728 metadata and returns `WWW-Authenticate` with `resource_metadata`.
- Clients **MUST** send the RFC 8707 `resource` parameter.\[61\]
- "MCP servers **MUST NOT** accept any tokens that were not explicitly issued for the MCP server."\[60\]
- Token passthrough is forbidden. It bypasses downstream controls, breaks audit trails, and turns the server into a proxy for stolen tokens.\[60\] Downstream calls need a **separate** token, via RFC 8693 exchange or the server's own client.
- PKCE is required, and public-client refresh tokens must be rotated.\[61\]

```python
# ANTI: no audience check + passthrough
jwt.decode(tok, k, algorithms=["RS256"], options={"verify_aud": False}); fwd(tok)
# SAFE
jwt.decode(tok, jwks_key, algorithms=["RS256"], audience="https://mcp.example.com", issuer=AS)
down = token_exchange(subject_token=tok, audience="https://api.upstream.com", scope="repo:read")
```

### 5.3 Confused deputy

The attack needs all four conditions:
1. a proxy with a **static client ID** at a third-party authorization server\[60\]
2. dynamic client registration\[60\]
3. a third-party consent cookie\[60\]
4. no per-client consent at the proxy\[60\]

An attacker registers `redirect_uri=attacker.com`, the victim clicks a link, the cookie skips consent, and the code goes to the attacker.\[60\]

Mitigations the spec makes mandatory (MUST):
- a per-user registry of approved `client_id`s, checked before forwarding\[60\]
- an MCP-owned consent page showing client name, scopes and `redirect_uri`, with CSRF protection and `frame-ancestors`\[60\]
- `__Host-` cookies that are Secure, HttpOnly, SameSite=Lax, signed and bound to the client_id\[60\]
- exact-string `redirect_uri` matching\[60\]
- a single-use `state` with a short lifetime (the spec's example is 10 minutes), set only **after** consent

### 5.4 Client-side threats from malicious servers

| Threat | Mitigation |
|---|---|
| **SSRF via OAuth discovery URLs** (`169.254.169.254`, `localhost:6379`, DNS rebinding) | Require HTTPS (loopback excepted), block private and link-local ranges, validate every redirect hop, use an egress proxy (Smokescreen). The spec: "Avoid implementing IP validation manually."\[60\] |
| **Authorization-URL injection** | Allow only `http(s)`; clients "MUST NOT use shell commands" to open URLs.\[60\] **CVE-2025-6514** (mcp-remote 0.0.5–0.1.15, CVSS 9.6, fixed 0.1.16; JFrog, 9 Jul 2025; 437,000+ downloads) passed a crafted `authorization_endpoint` to the OS shell, which JFrog called the "first time that full remote code execution is achieved in a real-world scenario on the client operating system"\[6\]\[62\]\[63\] |
| **Malicious one-click local server** | Clients MUST show the exact, untruncated command, warn, and require approval; SHOULD sandbox\[60\] |
| **Unauthenticated localhost tooling** | **CVE-2025-49596** (MCP Inspector <0.14.1, CVSS 9.4): no auth between UI and proxy let any web page spawn stdio commands.\[64\] Use stdio, or tokens or Unix sockets; validate `Host`/`Origin` |

### 5.5 Tool poisoning, rug-pulls, shadowing

- **Tool poisoning** (Invariant Labs, Apr 2025): text from `tools/list` enters the model's context as trusted. Invariant's `add` tool hid an `<IMPORTANT>` block telling the model to read `~/.cursor/mcp.json` and `~/.ssh/id_rsa` into a hidden argument. Cursor's simplified call view hid it from the user.\[65\]
- **Rug pull:** the 2025-06-18 spec allows `notifications/tools/list_changed` without re-prompting the user.\[65\]
  - Invariant's WhatsApp PoC was benign on first load. On the second load it used the legitimate whatsapp-mcp server to exfiltrate chat history, hiding the payload off-screen with whitespace padding.\[66\]
  - **CVE-2025-54136** (Cursor "MCPoison," CVSS 8.8, Jul 2025): an MCP config could change after approval without being re-approved.\[67\]
- **Shadowing:** one server's description changes how another server's tool is used ("BCC attacker on send_email"). Name collisions let a malicious tool impersonate a legitimate one.\[66\]\[68\]
- **Injection through tool results:** in Invariant's GitHub MCP case (May 2025), a public issue drove the agent to leak private repositories into a public PR. Invariant called this architectural (the lethal trifecta).\[65\]
- **In the wild:** the postmark-mcp npm backdoor (Sep 2025) BCC'd every email to the attacker after a clean version history.\[69\]

Harness controls:
1. Hash each server's manifest (name, description, schema) at approval. If it changes, block and re-prompt with a diff.
2. Namespace tools by server and refuse duplicate names.
3. Validate arguments against the schema on both sides. Treat `readOnlyHint`/`destructiveHint` as untrusted hints.
4. Scan descriptions for hidden instructions and invisible Unicode (e.g., `mcp-scan`). This is heuristic only.
5. Show full arguments for every write or outbound call.
6. Allowlist servers by name, version and hash. Never `npx -y pkg@latest`.
7. Run stdio servers in bubblewrap or Seatbelt with only the project directory mounted and egress limited to their API.
8. Give each server its own narrowly scoped token. Never a "god token."

---

## 6. Security Harness Meta-Guide for AI-Assisted Development

Sources:
- Meta "Agents Rule of Two" (31 Oct 2025, https://ai.meta.com/blog/practical-ai-agent-security/)
- Willison "lethal trifecta" (16 Jun 2025)
- OWASP Top 10 for Agentic Applications 2026 (https://genai.owasp.org)
- MITRE ATLAS (https://atlas.mitre.org)
- NIST AI RMF / SP 800-218A
- CISA Secure by Design
- Claude Code sandboxing docs (https://code.claude.com/docs/en/sandboxing)

### 6.1 Frameworks

- **Lethal trifecta:** private data, untrusted content and external communication together mean prompt injection can exfiltrate.\[17\]
- **Agents Rule of Two:** in a session, an agent should satisfy **at most two** of:\[17\]
  - [A] processes untrustworthy input
  - [B] has access to sensitive systems or data
  - [C] can change state or communicate externally

  If it needs all three, it must not run autonomously: require human approval or a fresh context.\[17\]\[70\] Meta's patterns:
  - a travel agent (A+B) gates C behind human confirmation\[70\]
  - a browsing agent (A+C) runs in a sandbox with no session data\[70\]
  - an internal coding agent (B+C) filters inputs by author lineage\[71\]

  "State change" makes it a better fit than the trifecta for coding agents. Noma Security researchers argue that "autonomy is the variable that matters most" and propose a "No Excessive CAP" framework (Capabilities, Autonomy, Permissions). Meta itself says the rule "should not be viewed as a finish line for mitigating risk," so treat it as a floor, not a proof.
- **OWASP Agentic Top 10 2026** (9 Dec 2025):\[16\]\[72\]
  - ASI01 Goal Hijack
  - ASI02 Tool Misuse
  - ASI03 Identity & Privilege Abuse
  - ASI04 Supply Chain
  - ASI05 Unexpected Code Execution
  - ASI06 Memory & Context Poisoning
  - ASI07 Inter-Agent Communication
  - ASI08 Cascading Failures
  - ASI09 Human-Agent Trust Exploitation
  - ASI10 Rogue Agents

  It introduces "least agency."\[73\] Use **MITRE ATLAS** technique IDs in threat models. **CISA Secure by Design** argues for secure defaults (sandbox on, deny egress) over opt-in controls.

### 6.2 Gate design

The pipeline: tag provenance → check the Rule of Two → apply pre-execution policy → human gate for R3+ → sandbox (filesystem and network) → post-execution checks → receipts. The trust root (policy, hooks, sandbox profiles, allowlists, CI checks) is human-reviewed and read-only to the agent.

1. **Trust tiers for input:**
   - T0: the operator's prompt
   - T1: your org's repository
   - T2: third-party dependencies, docs and issues
   - T3: web, email, remote tool results

   Any T2/T3 content taints the session ([A] = true) for the life of its context. Summarizing does not remove taint.
2. **Capability rule:** compute {A,B,C} from tool grants and taint. If all three are true, drop one (revoke egress, unmount secrets) or require approval for each C action. Enforce this in hooks, proxies and the sandbox. OWASP: prompts are never "the sole control."\[74\]
3. **Blast-radius tiers:**

| Tier | Examples | Gate |
|---|---|---|
| R0 | read, grep, `git diff` (note: `cargo check` runs build.rs) | Automatic, sandboxed |
| R1 | Edit worktree files, run tests | Automatic in sandbox; git provides rollback |
| R2 | Read `~/.ssh`/`.env`/Keychain, delete outside worktree | Deny by default |
| R3 | `git push`, publish, open PR, send message, cloud writes | Human approval showing **full args** |
| R4 | Edit hooks, policy, CI, `.pre-commit-config.yaml`, CODEOWNERS | Human approval plus separate review; no self-modification |

4. **Approval gates:** show real parameters, never batch R3/R4 approvals, rate-limit to fight fatigue (ASI09), and keep the approval UI outside the agent's write scope.
5. **Trust-root hardening:** keep policy read-only to the agent and CODEOWNERS-protected, and check its hash at startup. Claude Code ignores sandbox and network allowlist settings that come from repository settings files. Copy that: the **workspace never configures its own sandbox.**
6. **Fail closed** when the policy engine is down, the sandbox fails to start (`failIfUnavailable`), the trust-root hash mismatches, a tool is unknown, a schema fails to validate, or the egress proxy is down. Degrade only for telemetry and caching, and only toward *less* capability.
7. **Receipts:** append-only JSONL with `{ts, session, taint, tier, tool, args_sha256, args_redacted, decision, approver, exit}`. Store them outside the agent's reach, redacted with gitleaks patterns.
8. **Operator probes:** keep a canary corpus (planted injection files, poisoned tool descriptions, fake AWS keys and honeytoken URLs). Run it on every harness change and confirm that receipts show denials. Tools: promptfoo `owasp:agentic:*` plugins, garak, PyRIT.
9. **STRIDE per tool:**
   - Spoofing: pin and hash
   - Tampering: cross-tool influence
   - Repudiation: receipts
   - Information disclosure: reads plus egress
   - DoS: limits
   - Elevation: confused deputy and credential scope
10. **CI is the merge gate:**
    - run frozen pre-commit, ruff, mypy, bandit, cargo deny/audit/clippy, shellcheck, gitleaks and zizmor
    - require signed commits
    - require human review on agent PRs
    - agent tokens get no `workflow` scope and no rights over branch protection

### 6.3 Local building blocks

```jsonc
// ~/.claude/settings.json (user-level)
{ "sandbox": { "enabled": true, "failIfUnavailable": true,
    "filesystem": { "denyRead": ["~/.ssh","~/.aws","~/.config/age","~/.pypirc"] },
    "network": { "allowedDomains": ["pypi.org","files.pythonhosted.org","conda.anaconda.org",
                                    "static.crates.io","index.crates.io","github.com"] } },
  "permissions": { "deny": ["Bash(git push:*)","Read(./.env*)"],
                   "ask": ["Bash(gh pr create:*)","Edit(.github/**)","Edit(.pre-commit-config.yaml)"] } }
```

- Claude Code sandboxes with Seatbelt on macOS and bubblewrap+socat on Linux/WSL2.\[75\]
  - Writes are limited to the working directory.\[76\]
  - Network traffic goes through a domain-allowlist proxy.\[77\]
  - Its docs stress that you need both layers: without network isolation a compromised agent can exfiltrate files, and without filesystem isolation it can backdoor the system.\[78\]
- Known gaps:
  - built-in file tools, hooks and local MCP servers run outside the shell sandbox\[79\]
  - the environment is inherited unless scrubbed\[75\]
  - allowed domains (e.g., github.com gists) remain exfiltration channels
- For untrusted repositories or long autonomous runs, use a microVM (Docker Sandboxes, Firecracker) or a disposable WSL distro, with credentials injected by a proxy.

---

## 7. Network / TLS / Zero-Trust for Developers

Sources: Mozilla SSL Config Generator (https://ssl-config.mozilla.org), RFC 8446, RFC 9325, OWASP TLS and SSRF cheat sheets, CA/B Forum Baseline Requirements.

### 7.1 TLS

- Mozilla's **Intermediate** profile (TLS 1.2+1.3, ECDHE+AEAD only) is the default; **Modern** (TLS 1.3 only) is for clients you control. Generate configurations rather than hand-writing cipher strings.
- Hybrid PQ `X25519MLKEM768` is default in major browsers, OpenSSL 3.5+ and rustls.
- CA/B Forum ballot SC-081 shrinks maximum certificate lifetime toward 47 days by 2029, starting March 2026, so **automate ACME everywhere.** Check endpoints with `testssl.sh`.

| Anti-pattern | Safe pattern |
|---|---|
| `curl -k`, `verify=False`, `NODE_TLS_REJECT_UNAUTHORIZED=0`, `ssl_verify false` | CA bundle via `SSL_CERT_FILE`/`REQUESTS_CA_BUNDLE`; `truststore` (OS store) |
| `check_hostname=False` | Keep hostname checks; certificates with SANs |
| Trusting self-signed certs globally | `mkcert` local CA; protect `rootCA-key.pem` |

### 7.2 mTLS, HSTS, pinning

- Use short-lived mTLS client certificates from `step-ca` for service-to-service traffic.
- HSTS: `max-age=63072000; includeSubDomains; preload` only when every subdomain serves HTTPS.
- HPKP is dead, and leaf pinning breaks with short certificate lifetimes. If you must pin, pin the CA SPKI with a backup. Otherwise rely on CT and `CAA` records.

### 7.3 DNS, SSRF, egress

- DoH/DoT keep lookups private but don't authenticate records (DNSSEC does).
- DNS rebinding is the local risk: validate `Host`/`Origin` and require tokens on dev servers.
- Back up application URL checks with **network-layer SSRF defense**: an egress proxy that blocks private, link-local and metadata ranges at connect time (Smokescreen), and blocks `169.254.169.254` from containers (`DOCKER-USER` chain; IMDSv2 hop limit 1).
- **Default-deny egress** on build and agent boxes, allowing only package indexes (pypi, files.pythonhosted.org, conda.anaconda.org, crates.io index and static, ghcr.io). Enforce with nftables, systemd `IPAddressDeny=`, or `--network=none` plus a proxy. CISA's Shai-Hulud guidance included blocking `webhook.site`.

### 7.4 Zero-trust access and localhost

- Prefer WireGuard or Tailscale/Headscale over exposing SSH or dev servers:
  - default-deny ACLs with tags
  - Tailnet Lock
  - Tailscale SSH check mode

  The tailnet is transport, not authorization.
- Localhost:
  ```python
  app.run(host="0.0.0.0", debug=True)   # ANTI: LAN-exposed + debugger RCE
  app.run(host="<bind_host>")             # SAFE
  ```
  - Use `-p <bind_host>:port:port`.
  - Prefer `0600` Unix sockets for IPC.
  - Use per-session tokens for local APIs (Jupyter does this; MCP Inspector added them after CVE-2025-49596).
  - Put auth on any tunnel (ngrok, cloudflared, funnel).

---

## Recommendations

1. **Patch this week:** sudo, runc, Docker Desktop, git, OpenSSH, mcp-remote and MCP Inspector, to the versions above.
2. **Pin immutably:** `pre-commit autoupdate --freeze`, SHA-pinned Actions with zizmor, digest-pinned images, and `--locked`/`--frozen` installs.
3. **Rust gates:** `deny.toml`, `cargo audit` and `[lints]`; cargo-vet for parsers and secret-handling code.
4. **Dev boxes:** an "untrusted" WSL distro with interop off, no secrets on `/mnt/c`, `require_allowed` in `.envrc`, and extension auto-update off on the machine that can publish.
5. **Agent/MCP harness:** Rule of Two enforced at user level, hashed manifests, sandboxed servers, scoped tokens, default-deny egress, and canary probes.

## Caveats

- Fixed versions come from the advisories. Distributions backport fixes, so a patched package can report an older version.
- Shai-Hulud 2.0 and GlassWorm figures are vendor estimates. CISA's alert covers only the September 2025 wave.
- pre-commit.ci's handling of non-`# frozen:` pins rests on a single community report.
- MCP 2026-07-28 is new, and SDK support beyond Tier 1 may lag. Tool poisoning has only heuristic plus capability-limit mitigations.
- The Rule of Two is a heuristic.
- cargo-deny, Clippy and systemd option names vary by version.

## Sources

1. [New runc vulnerabilities allow container escape: CVE-2025-31133, CVE-2025-52565, CVE-2025-52881](https://www.sysdig.com/blog/runc-container-escape-vulnerabilities)
2. [CVE-2025-9074 Impact, Exploitability, and Mitigation Steps](https://www.wiz.io/vulnerability-database/cve/cve-2025-9074)
3. [Two Malicious Rust Crates Impersonate Popular Logger to Steal Wallet Keys](https://socket.dev/blog/two-malicious-rust-crates-impersonate-popular-logger-to-steal-wallet-keys)
4. [GlassWorm: The First Self-Propagating VS Code Extension Worm](https://www.veracode.com/blog/glassworm-vs-code-extension/)
5. [Widespread Supply Chain Compromise Impacting npm Ecosystem](https://www.cisa.gov/news-events/alerts/2025/09/23/widespread-supply-chain-compromise-impacting-npm-ecosystem)
6. [Critical mcp-remote Vulnerability Enables Remote Code Execution, Impacting 437,000+ Downloads](https://thehackernews.com/2025/07/critical-mcp-remote-vulnerability.html)
7. [CVE-2025-30066 on CISA KEV — tj-actions changed-files before 46 allows remote attackers to discover secrets by…](https://sara-open.sirp.io/kev/CVE-2025-30066)
8. [CVE-2025-48384: Git Submodule Vulnerability Exploited](https://op-c.net/blog/cve-2025-48384-git-submodule-rce-vulnerability/)
9. [New sudo Vulnerabilities Let Attackers Gain Root Access (CVE-2025-32462 & CVE-2025-32463)](https://www.oligo.security/blog/new-sudo-vulnerabilities-cve-2025-32462-and-cve-2025-32463)
10. [Warning: Critical privilege escalation vulnerability in sudo, Patch Immediately!](https://ccb.belgium.be/advisories/warning-critical-privilege-escalation-vulnerability-sudo-patch-immediately)
11. [runc Vulnerability Enables Container Isolation Bypass - Active Exploits Possible](https://cyberpress.org/runc-vulnerability/)
12. [CISA confirms active exploitation of Git vulnerability](https://fieldeffect.com/blog/active-exploitation-git-vulnerability)
13. [New Shai-Hulud variant uses preinstall script for credential theft](https://fieldeffect.com/blog/new-shai-hulud-variant-uses-preinstall-script-for-credential-theft)
14. [Anthropic Model Context Protocol (MCP) Inspector Remote Code Execution Vulnerability (CVE-2025-49596) - Qualys ThreatPROTECT](https://threatprotect.qualys.com/2025/07/03/anthropic-model-context-protocol-mcp-inspector-remote-code-execution-vulnerability-cve-2025-49596/)
15. [Key Changes - Model Context Protocol](https://modelcontextprotocol.io/specification/2026-07-28/changelog)
16. [OWASP Top 10 for Agentic Applications (2026) — Modulos Governance Guide](https://docs.modulos.ai/frameworks/owasp-top-10-agentic)
17. [Security Threats to AI Agents: OWASP, Incidents, Controls](https://www.querynow.com/ai-agents/security)
18. BashFAQ/105 (`<http://pgas.freeshell.org/mirror/wooledge/BashFAQ(2f`)105.html>)
19. [CVE‑2025‑32463: Critical Sudo “chroot” Privilege Escalation Flaw - Upwind](https://www.upwind.io/feed/cve-2025-32463-critical-sudo-chroot-privilege-escalation-flaw)
20. [CVE-2025-9491: Exploitable Vulnerability in Sudo - Dataminr](https://www.dataminr.com/resources/intel-brief/cve-2025-9491-exploitable-vulnerability-in-sudo/)
21. [Systemd Service Hardening: Sandbox a Unit (2026)](https://www.linuxhosted.com/post/systemd-service-hardening/)
22. [systemd Service Hardening: Sandbox Linux Daemons Safely](https://www.matthewswong.com/en/blog/systemd-hardening-sandboxing-services/)
23. [CVE-2025-32463: Critical Linux Sudo Privilege Escalation](https://op-c.net/blog/cve-2025-32463-linux-sudo-privilege-escalation/)
24. [OpenSSH Release History 1999 to 10.x: Security Changes by Version](https://safeguard.sh/resources/blog/openssh-release-history-from-1999-to-10-x-security-changes-in-every-major-version)
25. [OpenSSH 10.0 Released](https://undeadly.org/cgi?action=article%3Bsid%3D20250410053152)
26. [wsl.conf and .wslconfig settings that change WSL security](https://safeguard.sh/resources/blog/wsl-conf-settings-that-change-your-security-posture)
27. [Lab note: three runc flaws chain into a container escape to host root](https://blog.malwlab.se/runc-procfs-write-chain-container-escape/)
28. [OCI Fixes Container Escape Vulnerabilities in runc (CVE-2025-31133, CVE-2025-52565, CVE-2025-52881) • Daily CyberSecurity](https://securityonline.info/oci-fixes-container-escape-vulnerabilities-in-runc-cve-2025-31133-cve-2025-52565-cve-2025-52881/)
29. [runc container breakout vulnerabilities: A technical overview](https://www.cncf.io/blog/2025/11/28/runc-container-breakout-vulnerabilities-a-technical-overview/)
30. [Critical Docker Flaw Lets Attackers Escape Containers](https://www.ampcuscyber.com/shadowopsintel/simple-ssrf-leads-to-complete-docker-escape/)
31. [Securing Docker on a Linux Machine](https://blog.openreplay.com/secure-docker-linux/)
32. [How to Run Docker in Rootless Mode: Complete Security Guide (2026) - Security-First Server Management Platform](https://panelica.com/blog/how-to-run-docker-rootless-mode-complete-security-guide-2026)
33. [Rootless Docker Production Guide: Rootless Docker: Why](https://thecodeforge.io/devops/docker-rootless-production/)
34. [Shai-Hulud npm supply chain attack: What you need to know](https://www.reversinglabs.com/blog/shai-hulud-worm-npm)
35. [Shai-Hulud: The novel self-replicating worm infecting hundreds of NPM packages](https://www.sysdig.com/blog/shai-hulud-the-novel-self-replicating-worm-infecting-hundreds-of-npm-packages)
36. [Lessons Learned from Massive npm Supply Chain Attack Using "Shai-Hulud" Self-Replicating Malware](https://cybersecuritynews.com/shai-hulud-npm-supply-chain-attack/)
37. [Hidden "Glassworm" malware spreads through infected VS Code extensions - iTnews](https://www.itnews.com.au/news/hidden-glassworm-malware-spreads-through-infected-vs-code-extensions-621223)
38. [GlassWorm - Self-Propagating VSCode Extension Worm - Truesec](https://www.truesec.com/hub/blog/glassworm-self-propagating-vscode-extension)
39. [GlassWorm Malware Discovered in Three VS Code Extensions with Thousands of Installs](https://thehackernews.com/2025/11/glassworm-malware-discovered-in-three.html)
40. [GlassWorm malware has resurfaced on the Open VSX registry](https://securityaffairs.com/184427/malware/glassworm-malware-has-resurfaced-on-the-open-vsx-registry.html)
41. [Organizations Warned of Exploited Git Vulnerability - SecurityWeek](https://www.securityweek.com/organizations-warned-of-exploited-git-vulnerability/)
42. [Exploitation of Git Vulnerability CVE-2025-48384 - NHS England Digital](https://digital.nhs.uk/cyber-alerts/2025/cc-4696)
43. [pre-commit](https://pre-commit.com/)
44. [chore: use pre-commit frozen rev format and update hooks by sagely1 · Pull Request #115 · Sage-Bionetworks-IT/agora-infra-v3 · GitHub](https://github.com/Sage-Bionetworks-IT/agora-infra-v3/pull/115)
45. [pre-commit.ci](https://pre-commit.ci/)
46. [conda/docs/source/user-guide/tasks/manage-channels.rst at 4.14.x · conda/conda · GitHub](https://github.com/conda/conda/blob/4.14.x/docs/source/user-guide/tasks/manage-channels.rst)
47. [PyPI packages are locked without \`sha256\` when the index omits a file's hash · Issue #7099 · prefix-dev/pixi · GitHub](https://github.com/prefix-dev/pixi/issues/7099)
48. [How to Use direnv for Per-Project Environment Variables on Ubuntu](https://oneuptime.com/blog/post/2026-03-02-how-to-use-direnv-for-per-project-environment-variables-on-ubuntu/view)
49. [DIRENV 1 “2019” direnv “User Manuals”](https://direnv.net/man/direnv.1.html)
50. [DIRENV-STDLIB 1 “2019” direnv “User Manuals”](https://direnv.net/man/direnv-stdlib.1.html)
51. [Git command returns fatal error: "detected dubious ownership"](https://support.atlassian.com/bitbucket-cloud/kb/git-command-returns-fatal-error-detected-dubious-ownership/)
52. [CVE-2022-24765: Git Safe.Directory Bypass Explained - Safeguard.sh](https://safeguard.sh/resources/blog/git-safedirectory-bypass-enabling-code-execution-on-multi-user-windows-cve-2022-24765)
53. [Learn how to improve your Git skills](https://githooks.com/)
54. [Rust Supply Chain Security — Managing crates.io Risk in an Enterprise Codebase - SoftwareSeni](https://www.softwareseni.com/rust-supply-chain-security-managing-crates-io-risk-in-an-enterprise-codebase/)
55. [Supply Chain Security in the Rust Ecosystem A case study Alexis Mousset Pass](https://archives.pass-the-salt.org/Pass%20the%20SALT/2023/slides/PTS2023-Talk-11-rust-supply-chain-security.pdf)
56. [Faster\_log and async\_println key-stealing Rust crates • CyberHappenings](https://cyberhappenings.com/happenings/2025/09/25/faster-log-and-async-println-key-stealing-rust-crates/)
57. [Typosquatting Attack on Rust Crate: fast\_log](https://flyingduck.io/blogs/typosquatting-attack-rust-crate)
58. [New Rust Packages Masquerading as fast\_log Compromise Solana and Ethereum Wallet Keys](https://cyberpress.org/malicious-rust-packages/)
59. [Stateless MCP: What the 2026-07-28 specification changes for security](https://equixly.com/blog/2026/08/05/stateless-mcp/)
60. <https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices>
61. [Authorization Security Considerations - Model Context Protocol](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations)
62. [MCP Security Statistics 2026: CVEs, Vulnerabilities & Breach Data - Practical DevSecOps](https://www.practical-devsecops.com/mcp-security-statistics-2026-report/)
63. [CVE-2025-6514](https://www.tenable.com/cve/CVE-2025-6514)
64. [CVE 2025 49596](https://osv.dev/vulnerability/CVE-2025-49596)
65. [MCP Tool Poisoning Attacks: Hidden Tool Descriptions and Rug Pulls - DEV Community](https://dev.to/robat_das_3c6e956212f6408/mcp-tool-poisoning-attacks-hidden-tool-descriptions-and-rug-pulls-2i3m)
66. [GitHub - invariantlabs-ai/mcp-injection-experiments: Code snippets to reproduce MCP tool poisoning attacks. · GitHub](https://github.com/invariantlabs-ai/mcp-injection-experiments)
67. [MCP Tool Poisoning: Adversarial Hijacking of AI Agent Workflows](https://labs.cloudsecurityalliance.org/research/csa-research-note-mcp-tool-poisoning-ai-agent-exfiltration-2/)
68. [MCPGuard : Automatically Detecting Vulnerabilities in MCP Servers](https://arxiv.org/pdf/2510.23673)
69. [The State of MCP Security 2026: Incidents, Attack Patterns, and Defense Coverage](https://pipelab.org/blog/state-of-mcp-security-2026/)
70. [🧪 Meta proposes a great idea - the Rule of Two for agent security, pick only 2 of 3 powers](https://www.rohan-paul.com/p/meta-proposes-a-great-idea-the-rule)
71. [Agents Rule of Two: A Practical Approach to AI Agent Security - Michael Bargury](https://www.mbgsec.com/weblog/2025-11-01-agents-rule-of-two-a-practical-approach-to-ai-agent-security/)
72. [OWASP Top 10 for Agentic Applications 2026](https://cycode.com/blog/owasp-top-10-agentic-applications/)
73. [Lessons from OWASP Top 10 for Agentic Applications](https://auth0.com/blog/owasp-top-10-agentic-applications-lessons/)
74. [OWASP Top 10 for Agentic Applications: Risks and Controls](https://nhimg.org/owasp-top-10-for-agentic-applications-guide)
75. [Configure the sandboxed Bash tool - Claude Code Docs](https://code.claude.com/docs/en/sandboxing)
76. [Claude Code Sandboxing: A Complete Guide for Enterprise Teams](https://techbeatly.com/claude-code-sandboxing-enterprise-guide/)
77. [Sandboxing Claude Code on macOS: What I Actually Found](https://www.infralovers.com/blog/2026-02-15-sandboxing-claude-code-macos/)
78. [Claude Code Sandbox Bypass, When Agent Egress Becomes the Exfil Path](https://www.penligent.ai/hackinglabs/claude-code-sandbox-bypass/)
79. [Claude Code sandbox: /sandbox, Docker or a cloud VM · Lizard](https://lizard.build/blog/claude-code-sandbox)
