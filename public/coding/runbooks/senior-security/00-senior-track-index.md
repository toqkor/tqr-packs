---
type: Runbook
title: Senior Security Engineer Track — Index
description: Your existing materials are deep on secure coding, supply chain, threat modeling, vuln disclosure, AI/agent/MCP, and toolchain/OS/container hardening — i.e. building and shipping s.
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

# Senior Security Engineer Track — Index

> The senior/leadership and T-shape breadth layer that complements the build-and-ship depth in `../python-security-curriculum/` and `../secure-engineering/`. These seven guides cover what an AppSec-strong engineer is expected to own as a **Senior Security Engineer**: governance, identity, offense-for-defense, enterprise network, data/privacy, cryptography lifecycle, and a leadership roadmap. Current to 2025–2026.

---

## Why this track exists

Your existing materials are deep on secure coding, supply chain, threat modeling, vuln disclosure, AI/agent/MCP, and toolchain/OS/container hardening — i.e. **building and shipping securely**. The senior role adds **running, governing, and defending** at org scale, plus the breadth to sit in architecture reviews and incident bridges. This track fills that.

The through-line across all seven: **identity first, then platform, then detection; measure everything; make the secure path the default.**

---

## Stage map

| # | File | Domain | Priority |
|---|------|--------|----------|
| 1 | `01-grc-and-program-maturity.md` | NIST CSF 2.0, ISO 27001:2022, SOC 2, PCI DSS 4.0.1, CIS v8.1, SAMM/BSIMM, FAIR | Core |
| 2 | `02-iam-and-zero-trust.md` | NIST 800-207, OAuth 2.1/OIDC/SAML, PAM, Vault/OpenBao, SPIFFE/SPIRE | Core |
| 3 | `03-offensive-and-purple-team.md` | OWASP WSTG, AD attacks, Atomic Red Team/Caldera, purple loop | Round-out |
| 4 | `04-enterprise-network-security.md` | Segmentation, WAF/CRS v4, Suricata/Zeek, DNS security, SASE | Round-out |
| 5 | `05-data-security-and-privacy.md` | Classification, DLP, KMS/envelope, GDPR/CCPA, RLS, differential privacy | Round-out |
| 6 | `06-pki-key-management-pqc.md` | ACME/cert lifecycle, NIST SP 800-57, FIPS 203/204/205, IR 8547, CNSA 2.0 | Advanced |
| 7 | `07-certification-and-leadership-roadmap.md` | CISSP/CCSP/AWS SCS-C03/GIAC/OSCP+ mapped to your background; home lab | leadership |

Recommended order: 1 → 2 → (3,4,5 in any order) → 6 → 7. Gaps 5–6 (this track's Stages 1–2) are where senior expectations concentrate.

---

## What changed in 2025–2026 (quick reference)

- **NIST CSF 2.0** (Feb 2024) adds the **Govern** function and `GV.SC` supply-chain category.
- **NIST SP 800-63-4** (final Jul 2025): AAL2 must *offer* phishing-resistant auth; syncable passkeys allowed at AAL2 but **not** AAL3; SMS OTP no longer counts as strong MFA.
- **RFC 9700 / BCP 240** (Jan 2025): OAuth security BCP — PKCE S256, no implicit/ROPC, sender-constrained tokens.
- **ISO/IEC 27001:2022**: 93 Annex A controls in 4 themes; 2013→2022 transition ended **Oct 31, 2025**.
- **PCI DSS 4.0.1**: future-dated requirements (incl. e-skimming controls **6.4.3** and **11.6.1**) mandatory since **Mar 31, 2025**.
- **NIST IR 8547** (final Oct 2026): RSA/ECC **deprecated after 2030, disallowed after 2035**.
- **CA/B SC-081v3**: TLS cert max validity 200→100→**47 days** (2026→2027→2029) — ACME automation mandatory.
- **AWS Security Specialty SCS-C03** live since **Dec 2, 2025**; adds GenAI/ML security.
- Notable incidents: Salesloft Drift OAuth token theft (UNC6395, Aug 2025); Entra ID actor-token flaw (CVE-2025-55241); ruby-saml parser-differential (CVE-2025-25291/25292); edge-device exploitation surge (Ivanti/Citrix/Cisco).

---

## Conventions

Each stage follows the house template: header → why it matters → concepts with **anti-pattern ↔ safe-pattern** pairs → try-it-yourself → hands-on lab → tools table (name · what · install · catches · misses) → primary-source references → connections → self-check → Lesson/For future/Automate it/Watch out for/Post-mortem.

> Depth note: these were synthesized from a focused research pass. The two that most reward a deeper follow-up pass are **Stage 2 (IAM/Zero Trust)** and **Stage 6 (PKI/PQC)** — flag them if you want expanded control-by-control detail.

---

**Docs →** Store at `GENERIC_GUIDES/security/senior-track/00-senior-track-index.md`. Cross-link from the repo `README.md` and from `../secure-engineering/00-master-index.md`.

**Next:** `01-grc-and-program-maturity.md`.
