---
type: Runbook
title: Stage 3 — Container & Sandbox Security (Local)
description: Your Python curriculum (Stage 3, Concept 6) says the interpreter is not a sandbox — use containers/gVisor/Firecracker for untrusted code. This stage makes that concrete and current.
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

# Stage 3 — Container & Sandbox Security (Local)

> **Time:** ~8 hours · **Prerequisites:** Stage 2 · **Learning objective:** Build and run containers that fail closed: minimal/pinned images, non-root, dropped capabilities, read-only rootfs, no host sockets; and reach for stronger isolation (gVisor, microVMs, bubblewrap) when running untrusted code or AI-agent workloads.
> **Environment:** Docker/Podman on Linux or Docker Desktop on macOS/WSL2. Rootless where possible.

---

## Why this stage matters

Your Python curriculum (Stage 3, Concept 6) says the interpreter is not a sandbox — use containers/gVisor/Firecracker for untrusted code. This stage makes that concrete and current. The 2025 container incidents:

- **runc CVE-2025-31133 / CVE-2025-52565 / CVE-2025-52881** (disclosed 2025-11-05): three bugs that chain into a **container escape to host root**. They abuse mount/symlink races before masked paths or LSM labels are applied; a malicious image or a Dockerfile with custom mounts is enough, so **build time is exposed too**. Fixed in runc 1.2.8, 1.3.3, 1.4.0-rc.3.
- **Docker Desktop CVE-2025-9074** (CVSS 9.3, Aug 2025): any container could reach the Engine API at `192.168.65.7:2375` with **no authentication**, even with Enhanced Container Isolation on. Two API calls (create with a host bind mount, then start) gave host filesystem access. Fixed in **4.44.3**.
- Evergreen: members of the `docker` group are effectively root — `docker run -v /:/host alpine chroot /host sh`.

The discipline: minimal, pinned, non-root, capability-stripped containers for your own code; a real VM/userspace-kernel boundary for anyone else's.

---

## Concept 1 — The container is not a strong boundary by default

**Definition.** A standard container shares the host kernel; isolation is namespaces + cgroups + seccomp + capabilities, not virtualization. One kernel bug (see runc above) can cross it.

**Why it matters.** Threat-model containers as *defense-in-depth*, not a trust boundary, unless you add a VM/userspace-kernel layer (Concept 5). Never run untrusted code in a plain `runc` container and assume the host is safe.

**Never do these:**
- `--privileged`
- mount `/var/run/docker.sock` into a container (instant host root)
- `--pid=host` / `--network=host` / `--ipc=host`
- add `SYS_ADMIN`, `SYS_PTRACE`, `NET_ADMIN` unless truly required
- `--security-opt seccomp=unconfined` / `apparmor=unconfined`

---

## Concept 2 — Dockerfile hardening

```dockerfile
# syntax=docker/dockerfile:1
FROM python:3.13-slim@sha256:<digest> AS build
WORKDIR /src
COPY pyproject.toml uv.lock ./
RUN --mount=type=secret,id=idx_token,env=UV_INDEX_TOKEN \
    pip install uv && uv sync --frozen --no-dev
COPY src/ src/

FROM gcr.io/distroless/python3-debian12:nonroot@sha256:<digest>
COPY --from=build --chown=65532:65532 /src /app
USER 65532:65532
HEALTHCHECK --interval=30s --timeout=3s CMD ["/app/.venv/bin/python","-m","app.health"]
ENTRYPOINT ["/app/.venv/bin/python","-m","app"]
```

| Anti-pattern | Why it's bad | Safe pattern |
|---|---|---|
| `FROM python:3.13` or `:latest` | mutable tag; non-reproducible | pin by `@sha256:` digest; bump via Renovate |
| `ENV TOKEN=...` / `ARG TOKEN` | visible in `docker history` | `RUN --mount=type=secret,...` |
| `COPY .env .` | ships secrets into layers | `.dockerignore` excludes it |
| no `USER` (runs as root) | root in container = more to escalate | numeric non-root UID (`65532`) |
| `ADD https://...`, `curl \| sh` | unverified remote fetch | `ADD --checksum=sha256:...` or verify-then-run |
| shell-form `CMD foo` | PID 1 doesn't get signals | exec-form `["foo"]` |
| no `.dockerignore` | `.git`, keys, `.venv` leak into context | exclude `.git .env* *.pem .ssh target/ .venv` |

**Distroless / Chainguard** images have no shell and no package manager, so a successful RCE finds no `sh`, `curl`, or `apt` to pivot with. Debug with `:debug` variants or `docker debug`.

---

## Concept 3 — Runtime hardening flags

```bash
docker run --rm \
  --user 65532:65532 \
  --cap-drop=ALL \
  --security-opt=no-new-privileges:true \
  --read-only --tmpfs /tmp:rw,noexec,nosuid,size=64m \
  --network=none \
  --pids-limit=256 --memory=512m --cpus=1 \
  -p <bind_host>:8080:8080 \
  myimg@sha256:<digest>
```

Compose equivalent:
```yaml
services:
  app:
    image: myimg@sha256:<digest>
    read_only: true
    user: "65532:65532"
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    pids_limit: 256
    mem_limit: 512m
    tmpfs: ["/tmp:noexec,nosuid,size=64m"]
    ports: ["<bind_host>:8080:8080"]
```

**Rootless.** Run Docker rootless (`dockerd-rootless-setuptool.sh install`) or use **Podman** (rootless by default). An escape then lands on your UID, not root — but your UID owns your SSH keys and tokens, so keep every flag above. Note: Docker-published ports still bypass `ufw`; bind to `<bind_host>` or filter `DOCKER-USER`.

---

## Concept 4 — Scanning, SBOM, signing

```bash
trivy image --severity HIGH,CRITICAL myimg@sha256:<digest>   # CVEs + misconfig + secrets
grype myimg@sha256:<digest>                                   # second opinion
syft myimg@sha256:<digest> -o cyclonedx-json > sbom.json      # SBOM
docker buildx build --provenance=mode=max --sbom=true -t myimg .   # SLSA provenance + SBOM
cosign sign myimg@sha256:<digest>                             # keyless (OIDC) signature
cosign attest --type cyclonedx --predicate sbom.json myimg@sha256:<digest>
cosign verify-attestation --type cyclonedx myimg@sha256:<digest>
```

Always sign and verify by **digest**, never by tag (tags are mutable — see Stage 4). This reuses the sigstore/cosign/SLSA machinery your Python curriculum Stage 6 already covers, applied to OCI images.

| Tool | Catches | Misses |
|---|---|---|
| Trivy | OS + language CVEs, IaC misconfig, secrets, licenses | vendored/static code without metadata |
| Grype | CVEs from image or SBOM | same |
| Docker Scout | CVEs + base-image upgrade advice | Docker-centric |
| Syft | SPDX/CycloneDX SBOM | not a scanner |

---

## Concept 5 — Stronger isolation for untrusted code

| Option | Boundary | Use for | How |
|---|---|---|---|
| runc + seccomp/caps | shared kernel | your own images | the flags in Concept 3 |
| **gVisor** | user-space kernel (intercepts syscalls) | untrusted code, agent code-exec | `docker run --runtime=runsc ...` |
| **Kata / Firecracker** | real microVM | disposable per-task VMs, CI for untrusted PRs | `--runtime=kata`, or Firecracker directly |

**bubblewrap** — unprivileged, minimal, no daemon (Flatpak and Claude Code use it):
```bash
bwrap --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib \
  --proc /proc --dev /dev --tmpfs /tmp \
  --bind "$PWD" /work --chdir /work \
  --unshare-all --die-with-parent --new-session \
  -- python3 untrusted_script.py        # add --share-net ONLY if network is required
```

**Avoid firejail for new work.** It is a **setuid-root** binary with a history of local-root bugs (e.g., CVE-2022-31214); a sandbox whose own TCB is setuid-root inverts the goal. Prefer bubblewrap, `systemd-run --user -p ...`, or a container.

**Reproducible builds:** pin digests + lockfiles, set `SOURCE_DATE_EPOCH`, use BuildKit `rewrite-timestamp=true`, and diff two builds with `diffoscope`.

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — Mounted Docker socket
```yaml
volumes: ["/var/run/docker.sock:/var/run/docker.sock"]   # ANTI: host root
# SAFE: use a scoped API proxy (tecnativa/docker-socket-proxy) or avoid entirely
```
### Pair 2 — `latest` tag
```dockerfile
FROM node:latest                 # ANTI
FROM node:22-slim@sha256:<d>     # SAFE
```
### Pair 3 — Root container
```bash
docker run myimg                              # ANTI (likely root)
docker run --user 65532:65532 myimg@sha256:<d> # SAFE
```
### Pair 4 — Full capabilities
```bash
docker run myimg                                        # ANTI: default cap set
docker run --cap-drop=ALL --cap-add=NET_BIND_SERVICE …  # SAFE: add back only what's needed
```
### Pair 5 — Writable rootfs
```bash
docker run myimg                               # ANTI
docker run --read-only --tmpfs /tmp:noexec …   # SAFE
```
### Pair 6 — Secret in build ARG
```dockerfile
ARG NPM_TOKEN                                   # ANTI: in docker history
RUN --mount=type=secret,id=npm npm ci           # SAFE
```
### Pair 7 — Unpinned image in prod
```bash
docker pull myimg:prod                          # ANTI: tag can be repointed
docker pull myimg@sha256:<d> && cosign verify … # SAFE: digest + signature
```
### Pair 8 — Untrusted code in plain runc
```bash
docker run untrusted-img                         # ANTI: shares host kernel
docker run --runtime=runsc untrusted-img@sha256:<d>   # SAFE: gVisor
```

---

## Try-it-yourself prompts

```bash
# 1. Prove the docker group is root-equivalent (in a THROWAWAY VM only):
docker run --rm -v /:/host alpine cat /host/etc/shadow | head -1   # predict output

# 2. Compare image size and shell presence:
docker run --rm gcr.io/distroless/static-debian12 /bin/sh || echo "no shell (good)"

# 3. Confirm capabilities are dropped:
docker run --rm --cap-drop=ALL alpine sh -c 'apk add --no-cache libcap; capsh --print' 2>&1 | head

# 4. Check your runc version against the Nov-2025 fixes:
runc --version    # need >= 1.2.8 / 1.3.3
```

---

## Hands-on lab — harden one image end to end

**Goal.** Take a working app Dockerfile from `FROM lang:latest` + root to: digest-pinned multi-stage build on distroless, non-root, read-only, cap-dropped, scanned, SBOM'd, and signed.

**Steps.**
1. Pin the base by digest; add a `.dockerignore`.
2. Split build/runtime stages; final stage = distroless `:nonroot`.
3. Add `USER 65532:65532`, exec-form `ENTRYPOINT`, `HEALTHCHECK`.
4. Build with `--provenance=mode=max --sbom=true`.
5. `trivy image` and `grype` the result; drive HIGH/CRITICAL to zero or document exceptions.
6. `syft ... -o cyclonedx-json`; `cosign sign` + `cosign attest` by digest.
7. Write the `docker run` / Compose invocation with all Concept-3 flags.

**Verify.**
```bash
trivy image --exit-code 1 --severity CRITICAL myimg@sha256:<d>   # passes
docker run --rm myimg@sha256:<d> id                              # uid=65532, not 0
docker run --rm --read-only myimg@sha256:<d> touch /x 2>&1 || echo "rootfs read-only (good)"
cosign verify myimg@sha256:<d> --certificate-identity-regexp '.*' --certificate-oidc-issuer-regexp '.*'
```
Artifact: the hardened `Dockerfile`, `.dockerignore`, `compose.yaml`, and a `docs/threat-models/<image>.md` STRIDE row (reuse the Python curriculum template).

---

## Tools used in this stage

| Tool | Purpose | Install | Catches | Misses |
|---|---|---|---|---|
| Trivy | image/IaC/secret scan | `brew install trivy` | CVEs, misconfig, secrets | static/vendored code |
| Grype + Syft | CVE scan + SBOM | `brew install grype syft` | CVEs, bill of materials | runtime behavior |
| cosign | sign/verify/attest by digest | `brew install cosign` | unsigned/mutable images | source benignness |
| gVisor (`runsc`) | user-space kernel sandbox | `https://gvisor.dev/docs/user_guide/install/` | syscall-level escapes | perf-sensitive workloads |
| bubblewrap | unprivileged local sandbox | `apt install bubblewrap` | ambient FS/net access | kernel 0-days |
| dive / docker-slim | inspect/shrink layers | `brew install dive` | bloat, leaked files | — |

---

## References

- Docker security — `https://docs.docker.com/engine/security/`; rootless — `https://docs.docker.com/engine/security/rootless/`
- OCI runtime spec — `https://github.com/opencontainers/runtime-spec`
- NIST SP 800-190 Application Container Security Guide — `https://csrc.nist.gov/pubs/sp/800/190/final`
- runc advisories (CVE-2025-31133/52565/52881) — `https://github.com/opencontainers/runc/security/advisories`
- Docker Desktop CVE-2025-9074 — Docker release notes 4.44.3
- distroless — `https://github.com/GoogleContainerTools/distroless`; Chainguard Images — `https://images.chainguard.dev`
- gVisor — `https://gvisor.dev`; Firecracker — `https://firecracker-microvm.github.io`; Kata — `https://katacontainers.io`
- bubblewrap — `https://github.com/containers/bubblewrap`
- CIS Docker Benchmark (conceptual) — `https://www.cisecurity.org/benchmark/docker`

---

## Connections

- **Python curriculum Stage 3 (Concept 6)** — OS-level isolation for untrusted code; this stage is the container/VM implementation.
- **Python curriculum Stage 6** — cosign/SLSA/SBOM; reused here for images.
- **Stage 2** — containers compose namespaces, seccomp, and capabilities from the OS layer.
- **Stage 7** — agent code-execution should run in gVisor/microVM/bubblewrap with egress allowlists.

---

## Self-check

1. Why is a plain container not a trust boundary for untrusted code?
2. What did the Nov-2025 runc bugs abuse, and why is build time also exposed?
3. Why is mounting `docker.sock` equivalent to host root?
4. Why pin images by digest rather than tag?
5. When do you reach for gVisor or a microVM over runc?
6. Why avoid firejail for new sandboxes?
7. What does `--read-only --tmpfs /tmp:noexec` buy you?
8. Where should build secrets go instead of `ARG`/`ENV`?

<details><summary>Answers</summary>

1. It shares the host kernel; one kernel/runtime bug (e.g., runc 2025) escapes it. 2. Mount/symlink races before masked paths/LSM labels apply; `docker build` runs the same runtime with custom mounts, so a malicious Dockerfile triggers it. 3. The socket is the full Engine API; a container can create a privileged container mounting `/`. 4. Tags are mutable and can be repointed at a malicious image; digests are content-addressed and verifiable. 5. For any untrusted code, adversarial PRs, or AI-agent code execution. 6. It's setuid-root with a local-root bug history; its TCB is the thing you're trying to protect. 7. An attacker can't persist by writing to the image/rootfs and can't execute dropped payloads from `/tmp`. 8. BuildKit `RUN --mount=type=secret`, never baked into layers.
</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** harden containers as defense-in-depth (non-root, cap-drop, read-only, pinned), and add a real VM/userspace-kernel boundary before trusting them with someone else's code.
- **For future →** every image is multi-stage, distroless, digest-pinned, non-root, signed, and run with the full flag set; every untrusted workload runs under gVisor or a disposable microVM.
- **Automate it →** Trivy/Grype as a CI gate (fail on CRITICAL), cosign sign+verify in the release pipeline, Renovate to bump pinned digests, and a shared `compose.yaml` hardening template.
- **Watch out for →** `docker.sock` mounts, `--privileged`, and `latest` tags creeping into "temporary" dev compose files; and an out-of-date runc/Docker Desktop.
- **Post-mortem →** for every container incident, ask: which capability/mount/socket was present and unneeded? Remove it from the base template so no future image inherits it.

---

**Docs →** Store at `GENERIC_GUIDES/secure-engineering/03-container-and-sandbox-security.md`.
**Next:** `04-developer-environment-security.md` — Developer-Environment Security.
