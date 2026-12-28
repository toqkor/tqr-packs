---
type: Runbook
title: Stage 2 — Unix / Linux / WSL / macOS Hardening
description: Your Python curriculum's Stage 3 touches setrlimit, seccomp, and "the interpreter is not a sandbox — use the OS." This stage is the OS half of that sentence. The 2025 incidents tha.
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

# Stage 2 — Unix / Linux / WSL / macOS Hardening

> **Time:** ~8 hours · **Prerequisites:** Stage 1 · **Learning objective:** Reduce the blast radius of any single process on your dev box and servers: least-privilege file permissions and capabilities, kernel sandboxing (namespaces, seccomp, Landlock, LSMs), systemd unit hardening, auditing, SSH hardening, and the platform-specific traps of WSL2 and macOS.
> **Environment:** Linux (systemd), WSL2, macOS. Commands assume root where shown with `sudo`.

---

## Why this stage matters

Your Python curriculum's Stage 3 touches `setrlimit`, seccomp, and "the interpreter is not a sandbox — use the OS." This stage is the OS half of that sentence. The 2025 incidents that mattered here:

- **sudo CVE-2025-32463** (CVSS 9.3): local root via `--chroot` before the sudoers check (CISA KEV, fixed 1.9.17p1). Also CVE-2025-32462 (long-dormant `-h`/`--host` bug).
- **OpenSSH 10.0** (Apr 2025) removed DSA, made post-quantum hybrid key exchange the default, and split authentication into a separate `sshd-auth` binary; **9.9p2** fixed client MitM CVE-2025-26465 and pre-auth DoS CVE-2025-26466.
- WSL2 interop continued to be the quiet bridge from a "VM" straight to the Windows user's token and filesystem.

The through-line: a compromised process should be able to touch as little as possible. Every control below removes one thing it can reach.

---

## Concept 1 — Permissions, ACLs, special bits, capabilities

**Definition.** Classic Unix mode bits plus POSIX ACLs control access; setuid/setgid/sticky are special bits; Linux capabilities split root into ~40 granular privileges.

```bash
umask 027                                          # new files 640, dirs 750
install -m 0600 /dev/null ~/.config/app/token      # create with perms atomically
setfacl -m u:ci:rx /srv/artifacts                  # grant one user read+exec
setfacl -d -m g:devs:rwX /srv/shared               # default ACL for new children
getfacl /srv/shared

# Audit every setuid/setgid binary on the system:
find / -xdev \( -perm -4000 -o -perm -2000 \) -type f 2>/dev/null

# Replace setuid-root with a single capability:
sudo setcap 'cap_net_bind_service=+ep' /usr/local/bin/srv   # bind <1024 without root
getcap -r / 2>/dev/null; capsh --print
```

**Harden the kernel's link/file protections** (`/etc/sysctl.d/99-hardening.conf`):
```
fs.protected_symlinks=1
fs.protected_hardlinks=1
fs.protected_regular=2
fs.protected_fifos=2
kernel.dmesg_restrict=1
kernel.kptr_restrict=2
```
Mount scratch filesystems with `nosuid,nodev,noexec` (`/tmp`, `/dev/shm`, `/home` where possible).

**Capability anti-patterns.** `cap_sys_admin` (≈ root), `cap_dac_read_search` (read any file), `cap_setuid`/`cap_setgid` on an interpreter, `cap_net_admin`. Grant the one capability needed and no more.

---

## Concept 2 — Namespaces, seccomp, Landlock, LSMs

**Definition.** Namespaces isolate a process's view of the system (user, mount, net, pid, ipc, uts, cgroup). seccomp-bpf filters syscalls. Landlock is an unprivileged, self-imposed filesystem/network sandbox. AppArmor/SELinux are mandatory-access-control LSMs.

```bash
# Build a throwaway sandbox with no root, no network, private mounts:
unshare --user --map-root-user --mount --net --pid --fork --mount-proc bash
```

- **Unprivileged user namespaces** power rootless containers and bubblewrap but are a large kernel attack surface. Ubuntu 24.04+ restricts them via AppArmor: `sysctl kernel.apparmor_restrict_unprivileged_userns=1`.
- **seccomp** reaches you mostly through systemd `SystemCallFilter=` (below), Docker's default profile, or bubblewrap `--seccomp` (Stage 3). Always pin `SystemCallArchitectures=native` so a 32-bit syscall ABI can't bypass the filter.
- **Landlock** (Linux ≥5.13; network rules since 6.7) lets a program drop its own filesystem/network access with no privilege. The Rust `landlock` crate is a clean fit for CLIs that parse untrusted files — restrict to the input dir and nothing else.

**AppArmor (path-based) minimal profile** (`/etc/apparmor.d/usr.local.bin.srv`):
```
#include <tunables/global>
profile srv /usr/local/bin/srv {
  include <abstractions/base>
  /etc/srv/** r,
  owner /var/lib/srv/** rw,
  network inet stream,
  deny /home/** rwx,
  deny /etc/shadow r,
}
```
```bash
sudo apparmor_parser -r /etc/apparmor.d/usr.local.bin.srv
sudo aa-status; sudo aa-complain /usr/local/bin/srv   # learning mode
sudo aa-logprof                                        # build rules from denials
```

**SELinux (type-based):**
```bash
sudo semanage fcontext -a -t httpd_sys_content_t '/srv/site(/.*)?'
sudo restorecon -Rv /srv/site
sudo ausearch -m AVC -ts recent | audit2why
```
Never `setenforce 0` to "fix" an app. Use per-domain permissive mode while authoring policy; keep the system enforcing.

---

## Concept 3 — systemd unit hardening

**Definition.** systemd exposes dozens of sandboxing directives; `systemd-analyze security <unit>` scores a unit's exposure 0 (locked down) → 10 (unsafe).

```bash
systemd-analyze security myapp.service          # baseline score
systemctl edit myapp.service                    # add the drop-in below, then re-score
```
```ini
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
ProcSubset=pid
CapabilityBoundingSet=
AmbientCapabilities=
RestrictAddressFamilies=AF_UNIX AF_INET AF_INET6
RestrictNamespaces=yes
RestrictSUIDSGID=yes
LockPersonality=yes
MemoryDenyWriteExecute=yes        # breaks JITs/some interpreters — test first
SystemCallArchitectures=native
SystemCallFilter=@system-service
SystemCallFilter=~@privileged @resources @mount @debug @obsolete
UMask=0077
IPAddressDeny=any
IPAddressAllow=localhost 10.0.0.0/8
```

**Pitfalls.** The score is a heuristic — don't chase 0 at the cost of breaking the app. `ProtectSystem=strict` makes the whole FS read-only, so you must list `ReadWritePaths=`. `MemoryDenyWriteExecute=yes` breaks V8/PyPy/some native extensions. Most directives also work in `systemctl --user` units — use them to sandbox local daemons and MCP servers (Stage 6).

---

## Concept 4 — Auditing with auditd

```bash
# Watch sensitive files and root execs by real users:
sudo auditctl -w /etc/sudoers -p wa -k sudoers
sudo auditctl -w /etc/ssh/sshd_config -p wa -k sshd
sudo auditctl -a always,exit -F arch=b64 -S execve -F euid=0 -F auid>=1000 -F auid!=unset -k root_exec
sudo ausearch -k sudoers -i
```
Persist rules in `/etc/audit/rules.d/*.rules`; `-e 2` makes the ruleset immutable until reboot. To catch CVE-2025-32463 attempts, alert on `sudo` invoked with `-R`/`--chroot` and on user-writable `*/etc/nsswitch.conf`.

---

## Concept 5 — OpenSSH hardening

**What changed.** OpenSSH **10.0** (2025-04-09): removed DSA entirely; made `mlkem768x25519-sha256` (hybrid post-quantum) the default key exchange; moved user auth into a separate `sshd-auth` binary (smaller pre-auth attack surface); dropped finite-field DH from server defaults. **9.9p2** (2025-02-18) fixed CVE-2025-26465 (client MitM when `VerifyHostKeyDNS=yes`) and CVE-2025-26466 (pre-auth memory/CPU DoS). Upgrade.

```bash
ssh-keygen -t ed25519 -a 100                                 # modern key
ssh-keygen -t ed25519-sk -O resident -O verify-required      # FIDO2 hardware key
ssh -Q kex | grep mlkem                                      # confirm PQ KEX available
pipx run ssh-audit example.com                               # audit a server
```
```
# ~/.ssh/config
Host *
  IdentitiesOnly yes
  ForwardAgent no               # prefer ProxyJump over agent forwarding
  HashKnownHosts yes
  StrictHostKeyChecking ask
  VerifyHostKeyDNS no
  AddKeysToAgent yes
```
```
# /etc/ssh/sshd_config.d/10-hardening.conf
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
AuthenticationMethods publickey
AllowGroups ssh-users
X11Forwarding no
AllowAgentForwarding no
AllowTcpForwarding no
ClientAliveInterval 300
LoginGraceTime 20
```
For teams, SSH **certificates** (`ssh-keygen -s ca -I user -n principal -V +8h key.pub`) beat sprawling `authorized_keys` files and eliminate trust-on-first-use.

---

## Concept 6 — Encryption at rest, firewall

- **age** (modern, minimal) for file encryption; **sops** for structured files; keep GPG for OpenPGP signing/interop.
  ```bash
  age -R ~/.ssh/id_ed25519.pub -o secrets.env.age secrets.env   # encrypt to an SSH pubkey
  age -d -i ~/.ssh/id_ed25519 secrets.env.age > secrets.env      # decrypt
  ```
- **Firewall.** Default-deny inbound; on build/agent boxes add an egress allowlist (Stage 8).
  ```bash
  sudo ufw default deny incoming
  sudo ufw allow from 192.168.1.0/24 to any port 22 proto tcp
  sudo ufw enable
  ```
  nftables: `policy drop` on input, accept established + `lo`, allowlist output. **Docker-published ports bypass ufw** — bind to `<bind_host>` or filter in the `DOCKER-USER` chain (Stage 3).

---

## Concept 7 — WSL2 specifics

**WSL2 is a lightweight VM, but interop bridges it to your Windows identity:** Linux processes can launch `powershell.exe` *as you*, and Windows can read the distro via `\\wsl.localhost\`.

```ini
# /etc/wsl.conf  (inside a distro used for untrusted work)
[automount]
options = "metadata,umask=077,fmask=077"   # umask/fmask only take effect WITH metadata
[interop]
enabled = false
appendWindowsPath = false
[boot]
systemd = true
```
```ini
# %UserProfile%\.wslconfig   (global, Windows side)
[wsl2]
networkingMode=mirrored
firewall=true
dnsTunneling=true
```
Apply with `wsl --shutdown`. Rules:

1. **Never store Linux secrets on `/mnt/c`** (DrvFs over 9p). Without `metadata`, `chmod 600` is a no-op, and Windows processes, sync clients, and AV can read the files. Keep `~/.ssh`, keys, conda envs, and repos on the ext4 VHDX.
2. **Bind dev servers to `<bind_host>`.** In mirrored networking, binding `0.0.0.0` can expose the port to the LAN.
3. **One distro per trust level** (`wsl --import untrusted ...`); run risky work in the throwaway one with interop off.
4. **Don't blanket-exclude `\\wsl$` from Defender.** Files crossing the boundary should still be scanned.

---

## Concept 8 — macOS specifics

```bash
spctl --assess -vv /Applications/App.app          # Gatekeeper assessment
codesign --verify --deep --strict -vv /Applications/App.app
csrutil status                                     # System Integrity Protection
# Keychain instead of plaintext tokens:
security add-generic-password -s pypi-token -a "$USER" -w
TOKEN=$(security find-generic-password -s pypi-token -w)
```

- macOS 15 removed the Control-click Gatekeeper bypass; unsigned apps need a Settings trip.
- **Binaries fetched with `curl` carry no quarantine attribute**, so Gatekeeper never checks them — verify hashes/signatures yourself (Stage 1 Pair 6).
- **Full Disk Access is a TCC grant that attaches to the terminal app.** Granting it to your main terminal means every tool it spawns (including agents) inherits it. Use a separate, un-granted terminal for untrusted work.
- `sandbox-exec` (Seatbelt) is deprecated but still functional for ad-hoc profiles; Claude Code uses the same Seatbelt mechanism (Stage 7).

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — setuid-root binary for a port bind
```bash
chmod u+s /usr/local/bin/srv                 # ANTI: full root on any bug
setcap cap_net_bind_service=+ep /usr/local/bin/srv   # SAFE: one capability
```
### Pair 2 — Service runs as root
```ini
# ANTI: no [Service] sandboxing
# SAFE: DynamicUser=yes + ProtectSystem=strict + CapabilityBoundingSet= (Concept 3)
```
### Pair 3 — `setenforce 0` to fix an AVC
```bash
setenforce 0                                  # ANTI: disables SELinux globally
semanage fcontext ... && restorecon -Rv ...   # SAFE: label the path
```
### Pair 4 — Secrets on `/mnt/c` in WSL
```
~/project -> ${USER_HOME}/project          # ANTI: Windows-readable, chmod no-op
~/project on ext4 VHDX                         # SAFE
```
### Pair 5 — Password SSH + root login
```
PermitRootLogin yes / PasswordAuthentication yes   # ANTI
publickey-only + AllowGroups + no root (Concept 5) # SAFE
```
### Pair 6 — `curl | installer` on macOS
```bash
curl -L https://x/app.pkg -o app.pkg; installer -pkg app.pkg -target /   # ANTI: no quarantine, no verify
# SAFE: verify codesign + sha256 before install
```
### Pair 7 — World-writable early PATH
```bash
PATH=".:$PATH"                                 # ANTI: cwd binaries shadow system
PATH="/usr/local/bin:/usr/bin:/bin"            # SAFE: no "." , no writable dirs first
```
### Pair 8 — Unrestricted user namespaces
```bash
# ANTI: default on some distros — broad kernel attack surface
sysctl kernel.apparmor_restrict_unprivileged_userns=1   # SAFE on Ubuntu 24.04+
```

---

## Try-it-yourself prompts

```bash
# 1. What capabilities does your shell have right now?
capsh --print | sed -n '1,3p'

# 2. Score a unit, harden it, re-score. What moved the needle most?
systemd-analyze security sshd.service

# 3. In WSL, does chmod work on /mnt/c without metadata?
touch /mnt/c/Users/$USER/t && chmod 600 /mnt/c/Users/$USER/t && stat -c '%a' /mnt/c/Users/$USER/t

# 4. Is DSA still offered by your ssh client?
ssh -Q key | grep -i dsa || echo "no DSA (OpenSSH 10+)"
```

---

## Hands-on lab — harden one real service + one WSL distro

**Part A (Linux, ~45 min).** Pick a service you run. Record the baseline `systemd-analyze security` score. Add the Concept-3 drop-in, adjusting `ReadWritePaths`/`SystemCallFilter` until it still works. Target a meaningful score drop and document which directives you couldn't apply and why.

**Part B (WSL, ~30 min).** Create a dedicated "untrusted" distro:
```powershell
wsl --install -d Ubuntu --name untrusted        # or wsl --import
```
Inside it: write the Concept-7 `wsl.conf` (interop off, metadata mount), move no secrets onto `/mnt/c`, and verify `chmod` now works on an ext4 path. `wsl --shutdown` and confirm `powershell.exe` is not callable from the distro.

**Verify.**
```bash
systemd-analyze security myapp.service     # lower than baseline
grep -q 'enabled = false' /etc/wsl.conf && echo "interop off"
```
Artifact: a committed `hardening/myapp.service.d/override.conf` and a `hardening/wsl.conf`.

---

## Tools used in this stage

| Tool | Purpose | Install | Catches | Misses |
|---|---|---|---|---|
| `systemd-analyze security` | Score unit exposure | built-in | missing sandbox directives | app-logic flaws |
| `capsh`/`getcap`/`setcap` | Inspect/grant capabilities | `libcap` | over-broad caps | what the cap enables |
| `aa-status`/`apparmor_parser`/`aa-logprof` | AppArmor profiles | `apparmor` | path-based violations | type confusion |
| `ausearch`/`auditctl` | Kernel auditing | `audit` | sensitive file/exec access | prevention (it's detection) |
| `ssh-audit` | SSH config audit | `pipx run ssh-audit` | weak KEX/ciphers/keys | enterprise logic |
| `age`/`sops` | Encryption at rest | `brew/apt install age` | plaintext secrets | key management |
| `ufw`/`nft` | Host firewall | distro | unwanted ingress/egress | Docker-published ports |

---

## References

- man7.org: `capabilities(7)`, `namespaces(7)`, `user_namespaces(7)`, `seccomp(2)`, `acl(5)`, `systemd.exec(5)`, `systemd-analyze(1)`, `auditctl(8)`, `sshd_config(5)`
- Linux kernel: Landlock — `https://docs.kernel.org/userspace-api/landlock.html`; seccomp — `https://docs.kernel.org/userspace-api/seccomp_filter.html`; no_new_privs — `https://docs.kernel.org/userspace-api/no_new_privs.html`
- Arch Wiki Security — `https://wiki.archlinux.org/title/Security`
- OpenSSH 10.0 / 9.9p2 release notes — `https://www.openssh.com/releasenotes.html`
- CVE-2025-32463 / CVE-2025-32462 (sudo) — `https://www.sudo.ws/security/advisories/`
- CVE-2025-26465 / CVE-2025-26466 (OpenSSH) — Qualys advisory
- Microsoft WSL config — `https://learn.microsoft.com/windows/wsl/wsl-config`; WSL security — `https://learn.microsoft.com/windows/wsl/`
- Apple: Gatekeeper / `codesign(1)` / `security(1)` — `https://support.apple.com/guide/security/`

---

## Connections

- **Python curriculum Stage 3** — `setrlimit` and seccomp basics; this stage provides the systemd and LSM mechanisms around them.
- **Stage 1** — `setpriv`, sudoers pitfalls, the sudo CVE.
- **Stage 3** — containers reuse these primitives (namespaces, seccomp, caps) with friendlier defaults.
- **Stage 8** — `IPAddressDeny`/`IPAddressAllow` and host firewalling are the egress-control layer.

---

## Self-check

1. How do you let a service bind port 443 without running as root?
2. What does `systemd-analyze security` measure, and why not aim for 0?
3. Why is `setenforce 0` the wrong fix for an SELinux denial?
4. Why does `chmod 600` on `/mnt/c` do nothing by default in WSL?
5. Name two things OpenSSH 10.0 changed.
6. What's the risk of granting Full Disk Access to your main terminal on macOS?
7. Why pin `SystemCallArchitectures=native`?
8. How does `age` let you encrypt to a colleague without a new key exchange?

<details><summary>Answers</summary>

1. `setcap cap_net_bind_service=+ep` on the binary. 2. A heuristic exposure score; chasing 0 can break the app (`MemoryDenyWriteExecute`, `ProtectSystem=strict` without `ReadWritePaths`). 3. It disables MAC system-wide; the fix is to label the path/port with `semanage`+`restorecon`. 4. 9p/DrvFs drops Unix metadata unless `metadata` is set in `wsl.conf`; permissions are synthesized, not stored. 5. Removed DSA; hybrid PQ KEX default; separate `sshd-auth` binary (any two). 6. TCC grants attach to the terminal app, so every spawned tool (including agents) inherits full-disk read. 7. Otherwise a process can issue syscalls via a different ABI (e.g., 32-bit) and bypass the seccomp filter. 8. `age -R id_ed25519.pub` encrypts directly to their existing SSH public key.
</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** root is not one privilege but many; a compromised process should hold the fewest you can give it. Capabilities, namespaces, seccomp, and systemd directives each subtract a reachable thing.
- **For future →** every new service ships with a hardened systemd drop-in scored by `systemd-analyze security`; every new SSH key is ed25519/FIDO2; every WSL work split by trust level with secrets off `/mnt/c`.
- **Automate it →** a `sysctl.d` hardening file, a baseline systemd drop-in template, `ssh-audit` in CI against staging, and an auditd ruleset in `rules.d` deployed by config management.
- **Watch out for →** interop and `/mnt/c` in WSL — the quiet path from "isolated VM" to the Windows user. And `curl`-downloaded binaries on macOS bypassing Gatekeeper.
- **Post-mortem →** after any host incident, ask: which capability/syscall/path did the process not need? Encode the answer as a tighter `CapabilityBoundingSet`, `SystemCallFilter`, or AppArmor rule.

---

**Docs →** Store at `GENERIC_GUIDES/secure-engineering/02-unix-linux-wsl-macos-hardening.md`.
**Next:** `03-container-and-sandbox-security.md` — Container & Sandbox Security.
