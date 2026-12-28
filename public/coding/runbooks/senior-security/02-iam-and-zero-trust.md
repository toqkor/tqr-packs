---
type: Runbook
title: Stage 2 — IAM, AuthN/AuthZ & Zero Trust Architecture
description: 'Identity is where modern breaches happen. 2025 examples: UNC6395 stole Salesloft Drift OAuth access/refresh tokens and exfiltrated Salesforce data (Aug 8–18, 2025); Entra ID CVE-20.'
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

# Stage 2 — IAM, AuthN/AuthZ & Zero Trust Architecture

> **Time:** ~3–4 weeks · **Prerequisites:** Stage 1 · **Learning objective:** Make identity the perimeter — implement OAuth 2.1/OIDC correctly, understand SAML's failure modes, choose the right authorization model (RBAC/ABAC/ReBAC), manage secrets and workload identity at scale (Vault/OpenBao, SPIFFE/SPIRE), and apply NIST Zero Trust (800-207) with phishing-resistant auth.
> **Environment:** Keycloak, `authlib`/`py_webauthn`, OpenBao (dev mode), OpenFGA, SPIRE (optional). Lab only; authorized systems.

---

## Why this stage matters

Identity is where modern breaches happen. 2025 examples: **UNC6395** stole Salesloft **Drift OAuth access/refresh tokens** and exfiltrated Salesforce data (Aug 8–18, 2025); **Entra ID CVE-2025-55241** let a cross-tenant actor token impersonate any user; **ruby-saml CVE-2025-25291/25292** were XML parser-differential auth bypasses. None were memory-corruption bugs — they were identity/protocol mistakes. A senior engineer must read an OAuth flow and a SAML assertion the way they read code.

The standards baseline shifted in 2025: **RFC 9700** (OAuth Security BCP, Jan 2025) and **NIST SP 800-63-4** (final Jul 2025) changed what "correct" and "strong" mean.

---

## Concept 1 — Zero Trust Architecture (NIST SP 800-207)

**Definition.** No implicit trust by network location. A **Policy Decision Point** (Policy Engine + Policy Administrator) evaluates each request against identity, device posture, and context; **Policy Enforcement Points** allow/deny per session with least privilege.

**CISA Zero Trust Maturity Model 2.0** — 5 pillars (**Identity, Devices, Networks, Applications & Workloads, Data**) + 3 cross-cutting capabilities (Visibility & Analytics, Automation & Orchestration, Governance), across 4 stages (Traditional → Initial → Advanced → Optimal). **NIST SP 1800-35** gives build guidance.

**Anti-pattern ↔ Safe-pattern**
```
ANTI: VPN connects you to the flat LAN; once in, you can reach everything.
SAFE: per-application access brokered by identity + device posture (ZTNA); default-deny east-west.
```

---

## Concept 2 — OAuth 2.1 / OIDC done correctly (RFC 9700)

**Rules (from RFC 9700 / BCP 240, folded into OAuth 2.1):**
- Use **Authorization Code + PKCE (S256)**. Public clients **MUST**; confidential clients **SHOULD**.
- **No implicit grant, no ROPC** (password grant).
- **Exact** redirect-URI matching (no wildcards/prefix).
- Short-lived, **audience-restricted** access tokens; **rotate refresh tokens** or sender-constrain them.
- **Sender-constrained tokens**: DPoP (RFC 9449) or mTLS-bound (RFC 8705) — a stolen token is useless without the key.
- Return **`iss`** (RFC 9207) to defeat mix-up attacks; consider **PAR** (RFC 9126) and JAR/JARM for request integrity.
- **OIDC ID token** validation: check `iss`, `aud`, `exp`, `nonce`; never send an ID token to an API as an access token.

**Common vulnerabilities to test for:** loose/lax redirect URIs, missing `state`/PKCE (CSRF/code injection), JWT `alg=none` or RS256↔HS256 confusion, `aud` not validated, token leakage in logs/referrer, over-broad consents/scopes, mix-up across IdPs.

```python
# authlib confidential client — Auth Code + PKCE + nonce (sketch)
from authlib.integrations.requests_client import OAuth2Session
sess = OAuth2Session(client_id, client_secret, scope="openid profile",
                     redirect_uri="https://app.example.com/cb", code_challenge_method="S256")
uri, state = sess.create_authorization_url(AUTH_ENDPOINT, nonce=make_nonce())
# ... user authenticates ...
token = sess.fetch_token(TOKEN_ENDPOINT, authorization_response=cb_url, code_verifier=verifier)
claims = jwt.decode(token["id_token"], jwks, algorithms=["RS256"],
                    audience=client_id, issuer=ISSUER)   # validate aud/iss/exp/nonce
```

---

## Concept 3 — SAML: when and how it breaks

**Definition.** SAML 2.0 exchanges signed XML assertions between IdP and SP for browser SSO. Still ubiquitous in enterprise/B2B.

**Failure modes (know these):** **XML Signature Wrapping** (move the signed element, inject an unsigned one the SP reads); **canonicalization / parser-differential** bugs where the signature-verifier and the data-reader disagree (ruby-saml CVE-2025-25291/25292, March 2025; similar historical bugs across python/golang libs); missing `Audience`/`NotOnOrAfter`/`InResponseTo` checks; accepting unsigned responses.

**Safe pattern.** Use a maintained library; verify the signature over the *exact* element you consume; pin the IdP cert; enforce `Audience`, `Recipient`, time bounds, and `InResponseTo`. Prefer **OIDC** for new integrations; keep SAML for legacy SPs only.

---

## Concept 4 — Authorization: RBAC → ABAC → ReBAC

| Model | Decision basis | Use when | Tooling |
|---|---|---|---|
| **RBAC** | role → permissions | small, stable permission sets | built-in |
| **ABAC** | attributes of subject/resource/env | context-dependent rules | OPA/Rego, Cedar |
| **ReBAC** | relationships in a graph (Google **Zanzibar**) | shared docs, multi-tenant, "member-of/owner-of" | **OpenFGA**, **SpiceDB** |

Separate the **Policy Decision Point** (engine) from **Policy Enforcement Points** (your services). **AWS Cedar / Amazon Verified Permissions** and **OPA** are PDP options; **OpenFGA/SpiceDB** implement Zanzibar-style ReBAC.

**Anti-pattern ↔ Safe-pattern**
```
ANTI: `if user.is_admin or user.id == resource.owner_id:` scattered across the codebase.
SAFE: central authz service; app asks "can user U do action A on object O?"; policy lives in one place, testable.
```
```python
# OpenFGA check (ReBAC) — authz as a question, not inline logic
allowed = fga.check(user="user:alice", relation="editor", object="doc:roadmap").allowed
```

---

## Concept 5 — Secrets at scale: Vault / OpenBao

**Definition.** A secrets manager issues **dynamic, short-lived** credentials, encrypts data as a service, and brokers PKI — so apps hold no long-lived secrets.

**Licensing:** HashiCorp Vault is **BSL** (since 2023). **OpenBao** is the **MPL-2.0** Linux Foundation fork with an API-compatible core.

Core engines: **dynamic secrets** (DB creds minted per-lease, auto-revoked), **transit** (encrypt/decrypt without exposing keys — encryption-as-a-service), **PKI** (short-lived certs, see Stage 6), plus auth methods (OIDC, Kubernetes, AppRole) and auto-unseal.

```bash
bao server -dev        # OpenBao dev mode (lab only)
bao secrets enable database
# configure a role → each app request gets a fresh, expiring Postgres credential
bao read database/creds/app-readonly
bao secrets enable transit && bao write -f transit/keys/app   # encrypt-as-a-service
```

**The "secret zero" problem:** something must authenticate to the vault. Solve it with workload identity (Concept 6), not a static token in the image.

---

## Concept 6 — Workload identity (SPIFFE/SPIRE) & PAM/JIT

- **SPIFFE/SPIRE**: every workload gets an attested **SVID** (X.509 or JWT), scoped to a **trust domain**, auto-rotated — the identity that underpins mTLS and service meshes, and dissolves "secret zero." Cloud analogs: **IRSA/EKS Pod Identity, GKE/AKS workload identity federation**.
- **PAM + Just-in-Time access**: no standing admin. Elevate on request with approval, time limits, and session recording — **Entra PIM, Teleport, AWS short-lived access, SSH certificate authorities**. Keep a tested **break-glass** path.
- **Phishing-resistant auth (NIST SP 800-63-4):** AAL2 must *offer* phishing-resistant; **syncable passkeys** are allowed at AAL2 but **not AAL3** (AAL3 needs device-bound, non-exportable keys — FIDO2 security keys or PIV). SMS OTP no longer meets AAL2.

**Anti-pattern ↔ Safe-pattern**
```
ANTI: service-to-service auth via a shared static API key in every pod.
SAFE: SPIRE-attested SVIDs → mTLS; no shared secret, auto-rotated, revocable per workload.
```
```
ANTI: 40 engineers hold standing `AdministratorAccess`.
SAFE: zero standing admin; JIT elevation with approval + 1-hour TTL + session log.
```

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — Implicit grant / tokens in URL
```
ANTI: response_type=token → access token in the redirect fragment, leaks via referrer/history.
SAFE: Authorization Code + PKCE; tokens never in the browser URL.
```
### Pair 2 — Accept any IdP JWT
```
ANTI: jwt.decode(tok, key)  # algorithm/audience/issuer unchecked
SAFE: jwt.decode(tok, jwks, algorithms=["RS256"], audience=AUD, issuer=ISS, leeway=60)
```
### Pair 3 — Wildcard redirect
```
ANTI: redirect_uri allow-list = https://app.example.com/*
SAFE: exact match of the full redirect URI, registered per client.
```
### Pair 4 — Non-rotating refresh tokens
```
ANTI: long-lived refresh token, never rotated → theft = persistent access (Salesloft Drift).
SAFE: rotate on use; sender-constrain (DPoP/mTLS); short access-token TTL; revoke on anomaly.
```
### Pair 5 — SMS/push as "strong MFA"
```
ANTI: SMS OTP or push for admin login.
SAFE: FIDO2/WebAuthn passkeys (device-bound for AAL3); phishing-resistant by design.
```
### Pair 6 — Static secrets in images
```
ANTI: DB password baked into the container image/env.
SAFE: workload identity → Vault/OpenBao dynamic creds at runtime; nothing long-lived on disk.
```
### Pair 7 — Inline authz
```
ANTI: permission checks duplicated in every handler.
SAFE: central PDP (OpenFGA/Cedar/OPA); services ask, policy is one testable artifact.
```

---

## Try-it-yourself prompts

1. Stand up Keycloak; build an `authlib` client with Auth Code + PKCE. Then attempt: (a) replay the code without the verifier, (b) `alg=none` ID token, (c) prefix-redirect. Fix each.
2. Add a passkey login with `py_webauthn`; distinguish a device-bound vs syncable credential.
3. Run OpenBao dev mode; mint a dynamic Postgres credential and watch it expire.
4. Model "folder editors inherit on child docs" in OpenFGA and check access.

---

## Hands-on lab — an identity-first service

**Goal.** A small service that holds **no long-lived secrets** and makes **no inline authz decisions**.

**Steps.**
1. OIDC login via Keycloak (Auth Code + PKCE + nonce); validate ID token claims strictly.
2. Enroll a WebAuthn passkey as second factor.
3. All DB access uses an OpenBao **dynamic** credential (leased, auto-revoked).
4. Encrypt a sensitive field with the OpenBao **transit** engine (app never sees the key).
5. Authorization goes through **OpenFGA** (ReBAC) — the service only asks `check()`.
6. (Stretch) Give the service a **SPIRE SVID** and require mTLS to its dependencies.

**Verify.** Grep the repo/image: no static DB password, no API key, no inline `is_admin`. Kill the lease and confirm DB access stops. Present a forged `aud` token and confirm rejection.

Artifact: a reference service + `authz model` + `vault policy`, reusable as the org template.

---

## Tools used in this stage

| Tool | What | Install | Catches/Provides | Misses |
|---|---|---|---|---|
| Keycloak | OSS IdP (OIDC/SAML) | Docker | Realistic flows to test | Prod hardening |
| authlib / py_webauthn | OAuth/OIDC + WebAuthn in Python | `pip install authlib webauthn` | Correct client flows, passkeys | Server-side policy |
| OpenBao / Vault | Dynamic secrets, transit, PKI | `brew install openbao` | Removes static secrets | Unseal ceremony, policy sprawl |
| SPIRE | Workload identity (SVIDs) | binary | Attested mTLS identity | Apps must consume SVIDs |
| OpenFGA / SpiceDB | Zanzibar ReBAC | Docker | Fine-grained authz | Each other's edge strengths |
| Cedar / OPA | ABAC/policy PDP | `brew install opa` | Attribute/policy decisions | Relationship graphs |
| jwt_tool / SAML Raider | Token/assertion testing | git | `alg` confusion, sig wrapping | Consent/logic bugs |

---

## References

- NIST SP 800-207 (ZTA) — `https://csrc.nist.gov/pubs/sp/800/207/final`; SP 1800-35 — `https://www.nccoe.nist.gov/projects/implementing-zero-trust-architecture`
- CISA Zero Trust Maturity Model 2.0 — `https://www.cisa.gov/zero-trust-maturity-model`
- RFC 9700 OAuth Security BCP — `https://www.rfc-editor.org/info/rfc9700/`; OAuth 2.1 draft — `https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/`
- RFC 9449 DPoP — `https://www.rfc-editor.org/rfc/rfc9449`; RFC 8705 mTLS — `https://www.rfc-editor.org/rfc/rfc8705`; RFC 9207 iss — `https://www.rfc-editor.org/rfc/rfc9207`; RFC 9126 PAR — `https://www.rfc-editor.org/rfc/rfc9126`
- OIDC Core — `https://openid.net/specs/openid-connect-core-1_0.html`
- NIST SP 800-63-4 — `https://pages.nist.gov/800-63-4`; CISA phishing-resistant MFA — `https://www.cisa.gov/resources-tools/resources/implementing-phishing-resistant-mfa`
- Google Zanzibar — `https://research.google/pubs/zanzibar-googles-consistent-global-authorization-system/`; OpenFGA — `https://openfga.dev/docs`; SpiceDB — `https://authzed.com/docs`; Cedar — `https://docs.cedarpolicy.com`
- OpenBao — `https://openbao.org/docs/`; Vault — `https://developer.hashicorp.com/vault/docs`
- SPIFFE/SPIRE — `https://spiffe.io/docs/latest/`
- ruby-saml CVE-2025-25291/25292 — GitHub Security Lab advisory; Salesloft Drift — Google Threat Intelligence Group writeup

---

## Connections

- **Python curriculum Stage 4** (JWT/OIDC basics) — this stage is the depth layer and the attack catalog.
- **secure-engineering Stage 6** (MCP) — no-token-passthrough and audience validation are the same discipline at protocol scale.
- **This track Stage 6** — OpenBao/SPIRE PKI issue the short-lived certs behind mTLS.

---

## Self-check

1. Why doesn't PKCE authenticate the client — what does it prevent?
2. Name three OIDC ID-token claims you must validate and why.
3. What is XML signature wrapping, and what stops it?
4. When do you pick ReBAC over ABAC?
5. What's "secret zero" and how do SPIRE/workload identity solve it?
6. Why are syncable passkeys allowed at AAL2 but not AAL3?

<details><summary>Answers</summary>

1. PKCE binds the authorization code to the client instance that started the flow, preventing code interception/injection; it's not client authentication. 2. `iss` (trust the right IdP), `aud` (token meant for you), `exp` (not expired), plus `nonce` (replay) — any three with reasons. 3. Moving the signed element and injecting an unsigned one the SP reads; fix by verifying the signature over the exact consumed element + schema/canonicalization hardening + maintained libs. 4. When permissions follow a relationship graph (membership/ownership/sharing) rather than static attributes. 5. The bootstrap credential needed to reach the vault; attested workload identity (SVID) replaces a static token so nothing long-lived is stored. 6. AAL3 requires device-bound, non-exportable authenticators; synced passkeys can be exported/copied across devices, so they only meet AAL2.
</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** identity is the perimeter; most breaches are protocol/identity mistakes, not memory bugs. Read flows and assertions like code.
- **For future →** every new service: OIDC with strict validation, workload identity for machine-to-machine, central authz, zero standing admin.
- **Automate it →** CI checks that reject `alg=none`, wildcard redirects, missing `aud`; a linter for inline `is_admin`; passkey-only policy for admins.
- **Utility improvement →** `conda-helpers/security/iam/validate_oidc.py` (strict claim validation wrapper) + an `authz/` OpenFGA model template.
- **Watch out for →** long-lived refresh tokens in SaaS integrations (the Salesloft Drift lesson) and SAML parser-differentials.
- **Post-mortem →** for every identity incident, ask: was the token sender-constrained? audience-bound? rotated? the authz decision central and logged? Encode the gap as a validation check.

---

**Docs →** Store at `GENERIC_GUIDES/security/senior-track/02-iam-and-zero-trust.md`.
**Next:** `03-offensive-and-purple-team.md`.
