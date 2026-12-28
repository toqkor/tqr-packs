---
type: Runbook
title: Stage 6 — PKI, Key Management & Post-Quantum Migration
description: Two forces make cryptography a lifecycle problem, not a one-time config.
tags:
- tqr
- coding
- security
- senior-security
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

# Stage 6 — PKI, Key Management & Post-Quantum Migration

> **Time:** ~2–3 weeks · **Prerequisites:** Stages 1–2 · **Learning objective:** Run certificates as short-lived, automated assets (ACME, private CA, SSH certs); manage keys per NIST SP 800-57 (HSM/KMS, cryptoperiods, ceremonies); and lead a post-quantum migration (FIPS 203/204/205, NIST IR 8547, CNSA 2.0) with crypto-agility and a CBOM.
> **Environment:** step-ca, cert-manager, certbot/lego, OpenSSL 3.5+ / OpenSSH 10.0, a CBOM tool.

---

## Why this stage matters

Two forces make cryptography a *lifecycle* problem, not a one-time config:
1. **Certificate validity is collapsing.** CA/Browser Forum **SC-081v3** reduces max public TLS validity to **200 days (Mar 15, 2026) → 100 days (Mar 15, 2027) → 47 days (Mar 15, 2029)**, with domain-validation reuse dropping to **10 days**. Manual renewal is no longer viable — **ACME automation is mandatory**.
2. **Post-quantum migration is now dated policy.** **NIST IR 8547** (final, Oct 2026) deprecates RSA/ECC **after 2030** and disallows them **after 2035**; **CNSA 2.0** gates NSS acquisitions from **Jan 1, 2027**. "Harvest now, decrypt later" means you must protect long-lived secrets today.

A senior engineer owns this lifecycle and crypto-agility across the org.

---

## Concept 1 — Certificate lifecycle management

**Definition.** Automate issuance, renewal, and monitoring so short lifetimes are a non-event.
- **ACME (RFC 8555)** + **ARI** (renewal info): certbot / lego / Caddy for public certs; **cert-manager** in Kubernetes.
- **Certificate Transparency** monitoring (crt.sh, Cert Spotter) to catch mis-issuance.
- Revocation is shifting from OCSP toward **CRLs + short lifetimes** (Let's Encrypt ended OCSP in 2025).

```bash
# Kubernetes cert-manager (ACME) — issuer sketch
kubectl apply -f - <<'YAML'
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata: { name: letsencrypt }
spec:
  acme:
    server: https://acme-v02.api.letsencrypt.org/directory
    privateKeySecretRef: { name: le-key }
    solvers: [ { dns01: { ... } } ]   # DNS-01 for wildcards; 10-day DCV reuse under SC-081v3
YAML
```

**Anti-pattern ↔ Safe-pattern**
```
ANTI: calendar reminder to renew a 1-year cert by hand.
SAFE: ACME + ARI + expiry alerting; renewal is automatic and monitored.
```

---

## Concept 2 — Private CA & short-lived identities

**Definition.** For internal services, issue **short-lived** certs (hours–days) from a private CA, not multi-year ones.
- **step-ca** or **OpenBao/Vault PKI** engine: **offline root**, **name-constrained** intermediates, leaf + **SSH certificates**.
- Integrate with **SPIFFE/SPIRE** (Stage 2) so workloads get auto-rotated SVIDs behind mTLS.

```bash
step ca init                    # bootstrap a private CA
step ca certificate svc.internal svc.crt svc.key --not-after 24h   # 24h leaf
step ssh certificate alice id_ed25519-cert.pub id_ed25519 --not-after 8h  # SSH cert
```

**Anti-pattern ↔ Safe-pattern**
```
ANTI: 5–10-year internal certs; sprawling authorized_keys files.
SAFE: hours-long leaf certs + SSH CA; revocation by expiry; offline root.
```

---

## Concept 3 — Key management (NIST SP 800-57)

**Definition.** Keys have a lifecycle: generate (in a **FIPS 140-3** HSM/KMS) → distribute → use (single-purpose) → rotate (respect **cryptoperiods**) → revoke → destroy. Root-key operations use **dual control** and **split knowledge** (ceremonies).

Checklist: single-purpose keys; documented cryptoperiods; backup/escrow for recovery; audited rotation; secure destruction; separation between signing, encryption, and TLS keys.

---

## Concept 4 — Post-quantum migration

**Standards (finalized Aug 13, 2024):** **FIPS 203 ML-KEM** (key establishment), **FIPS 204 ML-DSA** (signatures), **FIPS 205 SLH-DSA** (hash-based signatures). **FN-DSA / FIPS 206** is in draft. **HQC** was selected as a backup KEM (Mar 2025).

**2026-12-02 NSA Emergency PQC Advisory:** Accelerated immediate transition off 256-bit ECC (`P-256`, `X25519`, `Ed25519`, `BLS12-381`) ahead of NIST IR 8547's 2030/2035 schedule. Explicitly authorizes RFC 10024 `X25519MLKEM768` / `SecP384r1MLKEM1024` hybrid KEX and `P-384` / `RSA-3072+` as interim PKI root/leaf stopgaps until `ML-DSA` (and OpenSSH 10.6 `ssh-mldsa44-ed25519`) is deployed.

**Timelines:**
- **NIST IR 8547 (final, Oct 27 2026):** RSA, ECDSA, EdDSA, DH, ECDH **deprecated after 2030** and **disallowed after 2035** at all strengths.
- **CNSA 2.0 (NSS):** new acquisitions CNSA-2.0-compliant from **Jan 1, 2027**; firmware signing exclusive by 2030; OS/web/cloud by 2033; full use by 2031. Suite: **ML-KEM-1024, ML-DSA-87, LMS/XMSS**.

**Deployed now:** Chrome/Firefox/Cloudflare use **`X25519MLKEM768`** hybrid KEX; **OpenSSL 3.5** ships ML-KEM/ML-DSA/SLH-DSA; **OpenSSH 10.0** defaults to `mlkem768x25519-sha256`.

**Priority:** migrate **key exchange first** (harvest-now-decrypt-later hits confidentiality), signatures later.

```bash
# verify hybrid PQ key exchange
openssl s_client -groups X25519MLKEM768 -connect cloudflare.com:443 </dev/null 2>&1 | grep -i group
ssh -Q kex | grep mlkem
openssl genpkey -algorithm ML-DSA-65 -out mldsa.key   # OpenSSL 3.5: PQ signature keypair
```

**Crypto-agility & CBOM.** Don't hard-code algorithms; inventory what you use with a **CBOM** (CycloneDX cryptography BOM) so you can find and swap RSA/ECC before the deadlines.

**Anti-pattern ↔ Safe-pattern**
```
ANTI: "we'll deal with PQC later"; algorithms hard-coded across the codebase.
SAFE: build a CBOM now; enable hybrid KEX in TLS/SSH; demand vendor PQC roadmaps.
```

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — Manual cert renewal
```
ANTI: renew by calendar → outage when you miss a 47-day cert.
SAFE: ACME + ARI + expiry alerts.
```
### Pair 2 — Long-lived internal certs
```
ANTI: 10-year service certs.
SAFE: hours-long leaf certs from step-ca/Vault; SPIFFE SVIDs.
```
### Pair 3 — Online root CA
```
ANTI: root key on a network-connected host.
SAFE: offline HSM root; name-constrained intermediates; ceremonies.
```
### Pair 4 — Hard-coded algorithms
```
ANTI: RSA/ECC assumed everywhere; no inventory.
SAFE: crypto-agility + CBOM; hybrid PQ KEX enabled.
```
### Pair 5 — Ignore harvest-now-decrypt-later
```
ANTI: long-lived secrets over classical KEX today.
SAFE: PQ/hybrid key exchange now for anything that must stay secret past ~2030.
```

---

## Try-it-yourself prompts

1. `step ca init`; issue a 24-hour cert and auto-renew it.
2. cert-manager with an ACME staging issuer; watch an auto-renewal.
3. `openssl s_client -groups X25519MLKEM768 ...` and `ssh -Q kex | grep mlkem` — is PQ KEX available?
4. Generate an ML-DSA keypair with OpenSSL 3.5; sign and verify a file.
5. Build a CBOM for one repo; list its RSA/ECC usage.

---

## Hands-on lab — crypto lifecycle + PQC readiness

**Goal.** Stand up automated short-lived certs and demonstrate PQC readiness.

**Steps.**
1. Private CA: `step-ca` with offline root + name-constrained intermediate; issue 24h leaf + 8h SSH certs.
2. Public: cert-manager + ACME staging; prove auto-renew.
3. PQC: negotiate `X25519MLKEM768` to a PQ-enabled endpoint; confirm OpenSSH 10 default KEX; generate an ML-DSA signature.
4. Inventory: produce a CBOM; identify every RSA/ECC usage and tag migration priority (KEX first).

**Verify.** Certs renew without human action; you can show a hybrid-PQ handshake and a PQ signature; and you have a dated crypto inventory with a migration order.

Artifact: a `pki/` setup (step-ca config, cert-manager issuer) + a CBOM + a one-page PQC migration plan.

---

## Tools used in this stage

| Tool | What | Install | Catches/Provides | Misses |
|---|---|---|---|---|
| step-ca | Private CA + SSH CA | `brew install step` | short-lived certs, ceremonies | HSM integration effort |
| cert-manager | ACME in Kubernetes | Helm | automated renewal | non-K8s workloads |
| certbot / lego / Caddy | ACME clients | `brew install certbot lego` | public cert automation | private CA |
| OpenSSL 3.5+ / oqs-provider | PQ algorithms | `brew install openssl` | ML-KEM/ML-DSA/SLH-DSA | app-level pinning logic |
| crt.sh / Cert Spotter | CT monitoring | web/API | mis-issuance | internal certs |
| cbomkit / CycloneDX | Crypto inventory (CBOM) | Docker/CLI | where RSA/ECC lives | runtime-only usage |
| testssl.sh / sslyze | TLS config audit | `brew install testssl` | weak config, PQ support | app pinning |

---

## References

- CA/B SC-081v3 — `https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/`
- RFC 8555 (ACME) — `https://www.rfc-editor.org/rfc/rfc8555`; ARI — `https://datatracker.ietf.org/doc/draft-ietf-acme-ari/`
- step-ca — `https://smallstep.com/docs/step-ca/`; cert-manager — `https://cert-manager.io/docs/`; Certificate Transparency — `https://certificate.transparency.dev`
- NIST SP 800-57 Part 1 Rev 5 — `https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final`
- FIPS 203 ML-KEM — `https://csrc.nist.gov/pubs/fips/203/final`; FIPS 204 ML-DSA — `https://csrc.nist.gov/pubs/fips/204/final`; FIPS 205 SLH-DSA — `https://csrc.nist.gov/pubs/fips/205/final`
- NIST IR 8547 (PQC migration) — `https://csrc.nist.gov/pubs/ir/8547/final`; HQC selection — `https://www.nist.gov/news-events/news/2025/03/nist-selects-hqc-fifth-algorithm-post-quantum-encryption`
- CNSA 2.0 — `https://media.defense.gov/2022/Sep/07/2003071834/-1/-1/0/CSA_CNSA_2.0_ALGORITHMS_.PDF`; CISA PQC — `https://www.cisa.gov/quantum`
- OpenSSL 3.5 PQ — `https://openssl-library.org/post/2025-04-08-openssl-35-final-release/`; OpenSSH 10 — `https://www.openssh.com/releasenotes.html`
- CycloneDX CBOM — `https://cyclonedx.org/capabilities/cbom/`

---

## Connections

- **Python curriculum Stage 1f / Stage 6** — crypto API usage + sigstore; this stage is the key/cert *lifecycle* around them.
- **This track Stage 2** — Vault/OpenBao PKI and SPIFFE issue the short-lived certs.
- **secure-engineering Stage 8** — TLS 1.3 + hybrid PQ KEX on the wire.
- **This track Stage 1 (GRC)** — the CBOM is evidence for crypto controls (ISO `A.8.24`, 800-53 `SC-12/13`).

---

## Self-check

1. Why does SC-081v3 make ACME mandatory?
2. Why migrate key exchange before signatures?
3. What do dual control + split knowledge protect?
4. What does a CBOM give you for PQC migration?
5. What's deployed today for hybrid PQ key exchange?

<details><summary>Answers</summary>

1. Max cert validity drops to 47 days by 2029 (DCV reuse to 10 days); manual renewal can't keep up. 2. Harvest-now-decrypt-later threatens confidentiality of recorded traffic now; signatures aren't retroactively breakable the same way. 3. Root/high-value key operations — no single person can use or exfiltrate the key. 4. A dated inventory of where RSA/ECC live so you can find and swap them before the 2030/2035 deadlines. 5. `X25519MLKEM768` in Chrome/Firefox/Cloudflare, OpenSSL 3.5, and OpenSSH 10's default `mlkem768x25519-sha256`.
</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** cryptography is a lifecycle: short-lived, automated certs; disciplined key management; and crypto-agility ready for PQC deadlines.
- **For future →** every service uses ACME/short-lived certs; a CBOM exists per repo; hybrid PQ KEX is enabled where secrets are long-lived.
- **Automate it →** ACME + ARI everywhere; CT monitoring alerts; a CI job emitting/refreshing the CBOM; expiry alerting.
- **Utility improvement →** `conda-helpers/security/pki/issue_short_cert.sh` + a `cbom/` generator wired into release.
- **Watch out for →** manual renewals under 47-day validity, online root CAs, and "PQC later" while recording long-lived secrets over classical KEX.
- **Post-mortem →** after any cert outage or crypto finding, ask: was renewal automated? the algorithm inventoried? the root offline? Encode the fix.

---

**Docs →** Store at `GENERIC_GUIDES/security/senior-track/06-pki-key-management-pqc.md`.
**Next:** `07-certification-and-leadership-roadmap.md`.
