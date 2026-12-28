---
type: Reference
title: Post-Quantum Cryptography (NSA Advisory 2026-12-02) — Assessment & Safe Migration Guide for editorial_corpus & WSL
description: Impact assessment, Ubuntu 16.04 origin constraints, upstream PQC edge options, and non-breaking WSL/OpenSSH compatibility templates with backup/rollback procedures.
tags:
- editorial_corpus
- docs
- security
- pqc
- tls
- ssh
status: stable
generated:
  by: agent:antigravity
  at: '2026-12-02T22:07:00Z'
stale_after: '2027-06-02'
---

# Post-Quantum Cryptography (NSA Advisory 2026-12-02) — Assessment & Safe Migration Guide

**Project:** Velyka ukrayinska entsyklopediya (`https://encyclopedia.example.org/{Title}`)  
**Date:** 2026-12-02  
**Scope:** Documentation & operator reference only (zero live system or origin mutations)

---

## 1. Threat Model & Summary of the 2026-12-02 NSA Advisory

On December 2, 2026, the NSA/ONCD/CISA issued an emergency advisory accelerating the transition to Post-Quantum Cryptography (PQC) following disclosures from frontier AI/SI companies regarding classical cryptanalytic advances:

| Primitive / Family | Status Under 2026-12-02 Advisory | Action Required |
| :--- | :--- | :--- |
| **256-bit ECC** (`P-256` / `secp256r1`, `X25519` / `Curve25519`, `Ed25519`, `BLS12-381`, JWT `ES256`) | **Deprecated / At Risk** | Drop standalone 256-bit ECC key exchange immediately; rotate auth keys/certs to `ML-DSA` or approved classical stopgaps. |
| **ML-KEM** (FIPS 203; RFC 10024 `X25519MLKEM768`, `SecP384r1MLKEM1024`) | **Recommended (Primary KEX)** | Deploy hybrid `X25519MLKEM768` immediately for TLS/SSH confidentiality (defends against Harvest-Now-Decrypt-Later). |
| **ML-DSA** (FIPS 204; `ML-DSA-44/65/87`, OpenSSH 10.6 `ssh-mldsa44-ed25519`) | **Recommended (Primary Auth)** | Target for PKI, code signing, and SSH once peer/CA/OpenSSH 10.6 support is available. |
| **`P-384` (`secp384r1`), `RSA-3072+`** (`RSA-2048` legacy footnote) | **Approved Interim Stopgap** | Use for PKI roots/leaves, SSH keys, and TLS curves when `ML-DSA` is not yet supported. |
| **Symmetric & Hash** (`AES-256-GCM`, `SHA-256/512`, `HMAC-SHA256`, `Argon2id`) | **Unaffected** | No change required (e.g., `editorial_corpus generate-key` AES PII encryption and Quipu `HMAC-SHA256` envelopes remain sound). |

---

## 2. Why `encyclopedia.example.org` Origin (Ubuntu 16.04 LTS) Cannot Run Native PQC In-Place

Based on editorial_corpus infrastructure documentation, the origin host runs **Ubuntu 16.04 LTS** (`Nginx 1.10.3` / `OpenSSL 1.0.2g` / `OpenSSH 7.2p2`) fronting the `editorial_corpus-www` LXC container (`Nginx 1.14.2`):

1. **No TLS 1.3 or PQC in `OpenSSL 1.0.2g`:** `OpenSSL 1.0.2g` supports at most TLS 1.2 and lacks `X25519`, `ML-KEM`, and `ML-DSA`.
2. **Do NOT Compile or Force-Upgrade OpenSSL/OpenSSH In-Place on Ubuntu 16.04:** Replacing system `libssl` or `openssh-server` on an EOL OS risks breaking `nginx`, `php-fpm`, `apt`, or locking out administrative SSH access.

---

## 3. Safe Options for `encyclopedia.example.org` Without Mutating Ubuntu 16.04

### Option A (Recommended): Zero-Origin-Change Upstream Edge Proxy / CDN
Terminate public HTTPS at a modern PQC-capable edge in front of the Ubuntu 16.04 origin:
- **Cloudflare Proxy / External Ubuntu 24.04 or 26.04 Reverse Proxy (`Nginx 1.28+` / `OpenSSL 3.5.5+`)**:
  - Advertises `X25519MLKEM768` (`SecP384r1MLKEM1024`, `secp384r1` fallback) to browsers and `WikiService` API clients (`https://encyclopedia.example.org/api.php`).
  - Protects visitor traffic and API sessions against Harvest-Now-Decrypt-Later **with zero package or config changes on the Ubuntu 16.04 host**.
  - Preserve canonical root routing (`https://encyclopedia.example.org/{Title}`, never `/wiki/`) and single-emitter security headers (`proxy_hide_header` so headers are not duplicated).

### Option B (Optional Classical Stopgap on `Nginx 1.10.3`, If Evaluated Later)
If edge termination is not yet active and the 16.04 `Nginx 1.10.3` config is ever adjusted:
- **Critical `Nginx 1.10.3` Syntax Pitfall:** Prior to Nginx `1.11.0`, `ssl_ecdh_curve` accepts **only a single curve name** (colon-separated lists like `secp384r1:prime256v1` fail `nginx -t`). Use `ssl_ecdh_curve secp384r1;` (supported by `OpenSSL 1.0.2g`), or omit `P-256`.
- **Keep RSA Certificates:** Retain `RSA-2048` / `RSA-3072+` certificates on 16.04; do **not** switch ACME/Certbot on 16.04 to `P-256` (`secp256r1`) ECDSA.
- **Mandatory Pre-Flight Backup & Rollback:**
  ```bash
  sudo mkdir -p /var/backups/nginx-pqc-$(date -u +%Y%m%dT%H%M%SZ)
  sudo chmod 700 /var/backups/nginx-pqc-*
  sudo cp -a /etc/nginx/sites-enabled/editorial_corpus-www /var/backups/nginx-pqc-*/
  sudo chmod 600 /var/backups/nginx-pqc-*/*
  # After any edit, ALWAYS validate before reload:
  sudo nginx -t && sudo systemctl reload nginx
  ```

### Option C: Blue/Green OS Migration Roadmap
Decommission EOL Ubuntu 16.04 + LXC 18.04 onto **Ubuntu 24.04/26.04 LTS** (`OpenSSL 3.5.5+`, `OpenSSH 10.2+/10.6`, `Nginx` with `ssl_ecdh_curve X25519MLKEM768:SecP384r1MLKEM1024:secp384r1;`, Certbot `--key-type ecdsa --elliptic-curve secp384r1`) via parallel staging, smoke-testing `https://encyclopedia.example.org/Holovna_storinka`, and DNS cutover.

---

## 4. WSL (`Ubuntu 26.04.1 LTS`) <-> Production (`Ubuntu 16.04`) Compatibility & Safe Templates

Our read-only WSL audit (`~/src/tqr/scripts/pqc_audit_2026.sh`) confirmed that your local workstation (`OpenSSL 3.5.9`, `OpenSSH 10.2p1`, Conda `gemini-env` `Python 3.14.10` + `OpenSSL 3.5.9`) already supports `X25519MLKEM768` and `ML-DSA`.

> **CRITICAL LOCKOUT WARNING (Do Not Break SSH to Ubuntu 16.04):**  
> Ubuntu 16.04 runs `OpenSSH 7.2p2`, whose default host keys are `RSA-2048`, `ECDSA-nistp256`, and `Ed25519`, and which **lacks** `diffie-hellman-group16-sha512` (added in OpenSSH 7.3).  
> Setting `RequiredRSASize 3072` globally or removing `curve25519-sha256` / `ssh-ed25519` globally in `~/.ssh/config` **will lock you out of Ubuntu 16.04**. Always exempt legacy 16.04 hosts in a scoped `Host` block placed *above* `Host *`!

### 4.1 Opt-In WSL OpenSSL 3.5+ Drop-In (With Backup & Rollback)
```bash
# Backup (if directory/file exists)
sudo mkdir -p /etc/ssl/openssl.conf.d
sudo tee /etc/ssl/openssl.conf.d/10-pqc-nsa2026.cnf >/dev/null <<'EOF'
# Non-breaking PQC priority for OpenSSL 3.5+ (NSA Advisory 2026-12-02)
# Keeps ecdsa_secp256r1_sha256 at tail for public WebPKI compatibility.
openssl_conf = openssl_init

[openssl_init]
ssl_conf = ssl_sect

[ssl_sect]
system_default = system_default_sect

[system_default_sect]
Groups = *X25519MLKEM768:*SecP384r1MLKEM1024:MLKEM768:MLKEM1024:secp384r1:secp521r1:x448:ffdhe3072
EOF

# Verify OpenSSL parses cleanly:
openssl version
# Rollback (1 command):
sudo rm -f /etc/ssl/openssl.conf.d/10-pqc-nsa2026.cnf
```

### 4.2 Opt-In Scoped `~/.ssh/config` Template (Preserves Ubuntu 16.04 Access)
```sshconfig
# 1. Explicit exemption for legacy Ubuntu 16.04 (OpenSSH 7.2p2) origin
Host editorial_corpus-prod-legacy
    HostName <REDACTED_ORIGIN_HOST>
    KexAlgorithms curve25519-sha256@libssh.org,ecdh-sha2-nistp256,diffie-hellman-group-exchange-sha256
    HostKeyAlgorithms ssh-ed25519,ecdsa-sha2-nistp256,rsa-sha2-512,rsa-sha2-256
    RequiredRSASize 2048

# 2. Default PQC + Stopgap hardening for modern hosts (GitHub, Ubuntu 24.04/26.04)
Host *
    KexAlgorithms mlkem768x25519-sha256,sntrup761x25519-sha512,ecdh-sha2-nistp384,ecdh-sha2-nistp521,diffie-hellman-group16-sha512,diffie-hellman-group18-sha512
    HostKeyAlgorithms ecdsa-sha2-nistp384,ecdsa-sha2-nistp521,rsa-sha2-512,rsa-sha2-256
    PubkeyAcceptedAlgorithms ecdsa-sha2-nistp384,ecdsa-sha2-nistp521,rsa-sha2-512,rsa-sha2-256
    RequiredRSASize 3072
```
*Note:* Before removing `ssh-ed25519` from `Host *`, generate and enroll an interim `ssh-keygen -t ecdsa -b 384` (or `4096`-bit RSA) key on GitHub/modern servers, and verify `ssh -T git@github.com` works before retiring your `256 (ED25519)` key. Once `OpenSSH 10.6+` is available on both client and server, migrate to `ssh-mldsa44-ed25519`. See the step-by-step Ukrainian operator guide: [WSL_SSH_P384_SAFE_ROTATION_GUIDE_2026.md](WSL_SSH_P384_SAFE_ROTATION_GUIDE_2026.md).
