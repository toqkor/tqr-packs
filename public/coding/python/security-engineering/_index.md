---
type: Reference
title: Security Engineering — Subtopic Index
description: Practical Python application security, OWASP Top 10, CWE defenses, and supply-chain hardening.
tags:
- tqr
- coding
- python
- security-engineering
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L3
tqr_version: 2026.11.13
---

# Security Engineering

Practical security — injection, secrets, deserialization, supply chain — anchored to OWASP Top 10, CWE, and NIST SSDF.

## Entries

| ID | Title | Difficulty | Key standards |
|---|---|---|---|
| [sql-injection](./sql-injection.md) | SQL injection prevention | intermediate | OWASP A03, CWE-89 |
| [secrets-management](./secrets-management.md) | Secrets management | intermediate | OWASP A07, CWE-798, CWE-522 |
| [insecure-deserialization-pickle](./insecure-deserialization-pickle.md) | Insecure deserialization (pickle) | advanced | OWASP A08, CWE-502 |
| [dependency-pinning-hashes](./dependency-pinning-hashes.md) | Dependency pinning with hashes | advanced | SLSA, OWASP A06, CWE-1357 |
| [input-validation](./input-validation.md) | Input validation and allow-lists | intermediate | CWE-20, ASVS v5.1 |

## Suggested reading order

1. `input-validation` — the foundation for most of what follows
2. `sql-injection` — the most famous input-validation failure mode
3. `secrets-management` — adjacent: how you talk to the DB
4. `dependency-pinning-hashes` — shift attention to the supply chain
5. `insecure-deserialization-pickle` — the Python-specific footgun

## Canonical sources

- [OWASP Top 10 (2021)](https://owasp.org/Top10/2021/)
- [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/)
- [OWASP ASVS v5](https://owasp.org/www-project-application-security-verification-standard/)
- [MITRE CWE](https://cwe.mitre.org/)
- [NIST SP 800-218 (SSDF)](https://csrc.nist.gov/projects/ssdf)
- [SLSA framework](https://slsa.dev/)

## Expanded Tier 4 & Supply-Chain Security Guides (Added 2026-11-14)

| Guide | Focus Area |
| :--- | :--- |
| [05-tier4-security-supply-chain.md](./05-tier4-security-supply-chain.md) | Tier 4 Python Application Security & Supply-Chain Hardening |
| [21-supply-chain-security.md](./21-supply-chain-security.md) | Dependency Pinning, Trusted Publishers, SBOM & PEP 740 |
| [27-security-playbook.md](./27-security-playbook.md) | Comprehensive AppSec Implementation Playbook |
