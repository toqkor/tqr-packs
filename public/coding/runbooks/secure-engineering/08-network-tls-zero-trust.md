---
type: Runbook
title: Stage 8 — Network, TLS & Zero-Trust for Developers
description: Your Python curriculum Stage 1f covers crypto APIs and client TLS; Stage 4 covers app-layer SSRF. This stage fills the network/config gaps those don't.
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

# Stage 8 — Network, TLS & Zero-Trust for Developers

> **Time:** ~4 hours · **Prerequisites:** Python curriculum Stage 1f (crypto/TLS) · **Learning objective:** Get TLS right at the config layer, verify certificates correctly, defend SSRF at the network (not just app) layer, lock down egress on build/agent boxes, and reach dev resources over zero-trust transport instead of exposed ports.
> **Environment:** any dev box; `testssl.sh`, `mkcert`, WireGuard/Tailscale optional. Concise by design — the Python curriculum already covers crypto primitives.

---

## Why this stage matters

Your Python curriculum Stage 1f covers crypto APIs and client TLS; Stage 4 covers app-layer SSRF. This stage fills the **network/config** gaps those don't:

- TLS **configuration** (versions, ciphers, ACME) — where misconfig, not bad crypto, causes incidents.
- **Egress control** — the control that would have blunted Shai-Hulud (exfil to `webhook.site`), the `faster_log` crates (keys to a Cloudflare Worker), and MCP SSRF to cloud metadata. CISA's Shai-Hulud guidance explicitly included blocking exfil endpoints.
- **Zero-trust access** — so you stop exposing SSH/dev servers to the LAN or internet.

**2026-12-02 NSA PQC Advisory:** Prioritize RFC 10024 TLS groups (`X25519MLKEM768:SecP384r1MLKEM1024:secp384r1`), keep `ecdsa_secp256r1_sha256` at the tail of outbound WebPKI client `SignatureAlgorithms` for public compatibility, use Certbot `--elliptic-curve secp384r1` (or `RSA-3072+`) stopgap leaf certs, and require a 256-bit `PresharedKey` (or Rosenpass ML-KEM) on WireGuard tunnels (whose `Noise_IKpsk2` uses Curve25519).

2025–2026 currency: hybrid post-quantum `X25519MLKEM768` is now default in major browsers, OpenSSL 3.5+, and rustls; the CA/Browser Forum is shrinking max certificate lifetime toward **47 days by 2029** (phased from March 2026), so **ACME automation is mandatory**, not optional.

---

## Concept 1 — TLS configuration

**Definition.** Generate config from Mozilla's SSL Config Generator rather than hand-writing cipher strings. **Intermediate** (TLS 1.2+1.3, ECDHE+AEAD) is the default; **Modern** (TLS 1.3 only) is for clients you control.

```bash
testssl.sh --severity HIGH example.com       # grade a live endpoint
# Verify hybrid PQ key exchange is negotiated (OpenSSL 3.5+):
openssl s_client -connect example.com:443 -groups X25519MLKEM768 </dev/null 2>&1 | grep -i group
```

| Anti-pattern | Safe pattern |
|---|---|
| hand-rolled cipher list, TLS 1.0/1.1 enabled | Mozilla Intermediate/Modern generated config; TLS 1.2 floor |
| long-lived manual certs | ACME (certbot/lego/caddy) auto-renewal — required under 47-day lifetimes |
| self-signed cert trusted globally | `mkcert` local CA (protect `rootCA-key.pem`), scoped to dev |

---

## Concept 2 — Certificate verification pitfalls

The dominant real-world TLS bug is **turning verification off**. Never ship any of these:

```python
requests.get(url, verify=False)                 # Python  (ANTI)
```
```bash
curl -k https://host                            # curl    (ANTI)
export NODE_TLS_REJECT_UNAUTHORIZED=0           # Node    (ANTI)
```
```rust
ClientBuilder::new().danger_accept_invalid_certs(true)   // Rust (ANTI)
```

Safe patterns: keep hostname checking on; point clients at the right CA bundle via `SSL_CERT_FILE`/`REQUESTS_CA_BUNDLE`; prefer the OS trust store (Python `truststore`, Rust `rustls-platform-verifier`). For a private internal CA, add *that* bundle — don't disable verification.

```python
import truststore; truststore.inject_into_ssl()   # use the OS trust store (SAFE)
```

---

## Concept 3 — mTLS, HSTS, pinning

- **mTLS** for service-to-service: issue **short-lived** client certs from `step-ca`; rotate automatically. Mutual auth beats a shared bearer token on an internal network.
- **HSTS:** `Strict-Transport-Security: max-age=63072000; includeSubDomains; preload` — only when *every* subdomain is HTTPS (preload is hard to undo).
- **Pinning:** HPKP is dead; leaf pinning breaks under 47-day certs. If you must pin, pin the **CA SPKI** with a backup pin; otherwise rely on Certificate Transparency and `CAA` DNS records to constrain issuance.

---

## Concept 4 — DNS, SSRF, and egress (the high-value control)

**DNS.** DoH/DoT keep lookups private but **don't authenticate** records — DNSSEC does. The local risk is **DNS rebinding**: validate `Host`/`Origin` and require tokens on any dev server (Concept 6).

**Network-layer SSRF defense.** App-layer URL checks (Python curriculum Stage 4) are necessary but insufficient — back them with an **egress proxy** that blocks private/link-local/metadata ranges at connect time, defeating DNS rebinding and redirect tricks:

```bash
# Block cloud metadata from containers (host nftables / DOCKER-USER):
iptables -I DOCKER-USER -d 169.254.169.254 -j DROP
# Prefer a vetted egress filter:
#   stripe/smokescreen  — HTTP CONNECT proxy with a deny-by-default IP policy
```

**Default-deny egress on build/agent boxes.** The single most effective supply-chain mitigation: allow only what builds need.

```
# nftables sketch (output chain)
table inet egress {
  chain output {
    type filter hook output priority 0; policy drop;
    ct state established,related accept
    oifname "lo" accept
    # allowlist package indexes + VCS by resolved IP sets maintained out-of-band:
    ip daddr @pkg_indexes tcp dport 443 accept
    # everything else dropped (exfil to webhook.site/pastebin/etc. blocked)
  }
}
```

Equivalents: systemd `IPAddressAllow=`/`IPAddressDeny=` (Stage 2) for a unit; `--network=none` + a proxy (Stage 3) for a container; the agent sandbox's `allowedDomains` (Stage 7). Allowlist the indexes you actually use: `pypi.org`, `files.pythonhosted.org`, `conda.anaconda.org`, `index.crates.io`, `static.crates.io`, `ghcr.io`, `github.com`.

---

## Concept 5 — Securing localhost / dev servers

```python
app.run(host="0.0.0.0", debug=True)    # ANTI: LAN-exposed + debugger = RCE
app.run(host="<bind_host>")              # SAFE: loopback only
```

- Bind dev servers to `<bind_host>`; publish containers as `-p <bind_host>:port:port` (Stage 3). In WSL mirrored networking, `0.0.0.0` can reach the LAN (Stage 2).
- Prefer `0600` **Unix domain sockets** for local IPC over TCP.
- Put a **per-session token** on any local API (Jupyter does; MCP Inspector added one after CVE-2025-49596, Stage 6).
- Any tunnel (ngrok, cloudflared, `tailscale funnel`) must carry its own authentication — a tunnel is transport, not authorization.

---

## Concept 6 — Zero-trust dev access

Instead of exposing SSH or a dev server, put resources on an overlay network with identity-based ACLs:

- **WireGuard** (minimal, kernel-fast) or **Tailscale/Headscale** (WireGuard + identity + ACLs).
- Use **default-deny ACLs** keyed on tags; enable **Tailnet Lock** (prevents a compromised coordination server from adding nodes); use **Tailscale SSH** in check mode for re-auth on sensitive hosts.
- The tailnet is **transport**, not authorization — still authenticate the application behind it.

```jsonc
// Tailscale ACL sketch (default deny; only tagged dev boxes reach the db)
{ "acls": [
    { "action": "accept", "src": ["tag:dev"], "dst": ["tag:db:5432"] }
] }
```

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — Verification off
```python
requests.get(url, verify=False)                  # ANTI
requests.get(url)  # + truststore/CA bundle      # SAFE
```
### Pair 2 — `0.0.0.0` dev server with debug
```python
app.run("0.0.0.0", debug=True)                   # ANTI (RCE + LAN)
app.run("<bind_host>")                             # SAFE
```
### Pair 3 — No egress control on a build box
```
unrestricted outbound                            # ANTI: exfil anywhere
default-deny egress + index allowlist            # SAFE
```
### Pair 4 — App-only SSRF defense
```python
if host not in ALLOW: reject                      # necessary but bypassable (rebinding)
# + network egress proxy blocking private/metadata IPs   # SAFE: defense in depth
```
### Pair 5 — Long-lived manual certs
```
renew by hand once a year                         # ANTI (breaks at 47-day lifetimes)
ACME auto-renewal (certbot/caddy/lego)            # SAFE
```
### Pair 6 — Exposed SSH on the internet
```
port 22 open to 0.0.0.0/0                          # ANTI
WireGuard/Tailscale overlay, default-deny ACLs     # SAFE
```
### Pair 7 — Unauthenticated tunnel
```bash
ngrok http 8080                                   # ANTI: public, no auth
cloudflared tunnel + access policy / token         # SAFE
```
### Pair 8 — Trusting DoH for integrity
```
"DoH, so DNS is secure"                            # ANTI: privacy ≠ integrity
DNSSEC for integrity; Host/Origin checks for rebinding  # SAFE
```

---

## Try-it-yourself prompts

```bash
# 1. Grade a server you own:
testssl.sh --quiet --severity MEDIUM your-host:443

# 2. Is hybrid PQ KEX negotiated?
openssl s_client -connect cloudflare.com:443 </dev/null 2>&1 | grep -iE 'group|kyber|mlkem'

# 3. From a container, can you reach metadata? (should fail with egress rules)
docker run --rm curlimages/curl -sS --max-time 3 http://169.254.169.254/ || echo "blocked (good)"

# 4. What binds 0.0.0.0 on your box right now?
ss -tlnp | awk '$4 ~ /0.0.0.0|\[::\]/'
```

---

## Hands-on lab — egress allowlist + verified TLS

**Goal.** Make one build/agent box default-deny on egress with an index allowlist, and prove TLS verification is on everywhere.

**Steps.**
1. Enumerate the domains your builds actually contact (watch a clean build through a logging proxy like `mitmproxy` in transparent mode, then allowlist only those).
2. Apply default-deny egress via nftables **or** a container `--network=none` + Smokescreen **or** systemd `IPAddressAllow=`.
3. Grep the codebase/CI for verification-off patterns (`verify=False`, `-k`, `NODE_TLS_REJECT_UNAUTHORIZED`, `danger_accept_invalid_certs`); fix each.
4. Add `truststore` (Python) / `rustls-platform-verifier` (Rust) so the OS trust store is used.
5. Confirm metadata and `webhook.site` are unreachable; confirm the build still succeeds.

**Verify.**
```bash
curl -sS --max-time 3 https://webhook.site/ && echo "LEAK" || echo "egress blocked (good)"
grep -rniE 'verify=false|danger_accept_invalid|NODE_TLS_REJECT' . || echo "no verification-off"
testssl.sh --quiet your-host:443 | grep -i 'TLS 1.3'
```
Artifact: the egress ruleset (nftables/systemd/proxy config) and a CI grep guard for verification-off patterns.

---

## Tools used in this stage

| Tool | Purpose | Install | Catches | Misses |
|---|---|---|---|---|
| testssl.sh | TLS endpoint grading | `brew install testssl` | weak versions/ciphers, cert issues | app logic |
| Mozilla SSL Config Generator | correct server config | web | misconfigured TLS | runtime |
| mkcert | local dev CA | `brew install mkcert` | self-signed friction | prod use (dev only) |
| Smokescreen | egress SSRF filter | `https://github.com/stripe/smokescreen` | SSRF to private/metadata | allowlisted-domain abuse |
| mitmproxy | observe build egress | `pipx install mitmproxy` | unexpected outbound | — |
| WireGuard / Tailscale | zero-trust transport | distro / `tailscale` | exposed ports | app-layer authz |
| truststore / rustls-platform-verifier | OS trust store | `pip install truststore` | wrong CA bundles | verification turned off in code |

---

## References

- Mozilla SSL Config Generator — `https://ssl-config.mozilla.org`; TLS Guidelines — `https://wiki.mozilla.org/Security/Server_Side_TLS`
- RFC 8446 (TLS 1.3), RFC 9325 (TLS BCP) — `https://datatracker.ietf.org`
- OWASP TLS Cheat Sheet — `https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html`
- OWASP SSRF Prevention Cheat Sheet — `https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html`
- CA/Browser Forum SC-081 (certificate lifetime reduction) — `https://cabforum.org`
- testssl.sh — `https://testssl.sh`; mkcert — `https://github.com/FiloSottile/mkcert`
- Smokescreen — `https://github.com/stripe/smokescreen`; mitmproxy — `https://mitmproxy.org`
- step-ca (short-lived mTLS) — `https://smallstep.com/docs/step-ca/`
- WireGuard — `https://www.wireguard.com`; Tailscale ACLs/Tailnet Lock — `https://tailscale.com/kb/`
- Python `truststore` — `https://truststore.readthedocs.io`; `rustls-platform-verifier` — `https://docs.rs/rustls-platform-verifier`

---

## Connections

- **Python curriculum Stage 1f** — crypto primitives and client-TLS verification; this stage is the config/network layer around them.
- **Python curriculum Stage 4** — app-layer SSRF; here it's backstopped at the network.
- **Stage 2** — systemd `IPAddress*` and host firewalling.
- **Stage 3** — container `--network=none` + proxy.
- **Stages 4/6/7** — egress allowlists blunt supply-chain exfil, MCP SSRF, and agent data exfiltration.

---

## Self-check

1. Why is ACME automation now mandatory rather than nice-to-have?
2. Why is app-layer SSRF checking insufficient on its own?
3. What does DoH give you, and what does it not?
4. Why is `verify=False` the most common real TLS bug, and how do you avoid needing it for an internal CA?
5. What single network control would have blunted Shai-Hulud/`faster_log` exfil?
6. Why bind dev servers to `<bind_host>` (especially in WSL)?
7. When is leaf-certificate pinning a bad idea now?
8. Why is "we're on the tailnet" not the same as "authorized"?

<details><summary>Answers</summary>

1. Max certificate lifetimes are dropping toward 47 days (phased from 2026), so manual renewal breaks production. 2. Hostname allowlists are bypassed by DNS rebinding and redirects; a connect-time egress proxy that blocks private/metadata IPs is needed too. 3. Privacy of lookups; not authenticity of records (that's DNSSEC). 4. It's the quickest way to "make TLS errors go away"; instead add the internal CA bundle via `SSL_CERT_FILE`/`truststore` and keep verification on. 5. Default-deny egress with a package-index allowlist. 6. `0.0.0.0` exposes the port to the LAN (and in WSL mirrored mode, beyond the VM). 7. Under short (47-day) cert lifetimes leaf pins break constantly; pin the CA SPKI with a backup instead, or rely on CT/CAA. 8. The overlay is transport; the application behind it still needs its own authentication/authorization.
</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** most TLS incidents are configuration and verification-off, not broken crypto; most exfiltration is unrestricted egress. Fix both at the config/network layer.
- **For future →** every new server uses Mozilla-generated TLS + ACME; every build/agent box is default-deny egress with an index allowlist; every dev server binds loopback with a token; remote access goes over WireGuard/Tailscale, not exposed ports.
- **Automate it →** `testssl.sh` in CI against staging; a CI grep guard for verification-off patterns; egress rules deployed by config management; cert renewal via ACME with expiry alerting.
- **Watch out for →** `verify=False`/`-k` creeping in "just for testing," `0.0.0.0` dev servers, unauthenticated tunnels, and trusting DoH for integrity.
- **Post-mortem →** after any exfiltration or TLS incident, ask: was egress default-deny? was verification on? was the dev port loopback-only? Encode the fix as an egress rule or a CI guard.

---

**Docs →** Store at `GENERIC_GUIDES/secure-engineering/08-network-tls-zero-trust.md`.

**Collection complete.** Return to `00-master-index.md` for the stage map and source list. Revisit quarterly: re-score hosts (Stage 2), re-scan images and crates (Stages 3/5), re-freeze pins (Stage 4), re-run agent probes (Stage 7), and re-verify egress + TLS (Stage 8).
