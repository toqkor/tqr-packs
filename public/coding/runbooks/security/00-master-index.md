---
type: Runbook
title: "Runbook: Security Engineering Master Index"
description: "10-stage secure Python curriculum map and verification matrix."
tags: [coding, security, runbook, curriculum]
status: stable
generated: { by: "process:tqr-import-pipeline", at: "2026-10-20T07:40:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-20T07:40:00Z" }
stale_after: "2027-04-20"
ccm_layer: runbooks
domain: coding
subdomain: security
tqr_version: "2026.10.20"
---

# Mastering Secure Python Development — Master Index

> A 9-stage learning curriculum for a Senior Python Developer (conda packaging / build-infrastructure focus) progressing from **Mindset** through **Steward-level** security expertise. Stdlib-first, RealPython-cell teaching style, Fred-Baptiste-style narrative depth, anti-pattern ↔ safe-pattern pairs everywhere, primary-source references throughout.

---

## How to use this curriculum

Read the stages in order on the first pass. Revisit non-linearly thereafter — each file is self-contained enough to be a reference.

Every example is built to run in **Python 3.13** in a Jupyter Notebook or a Google Colab cell with **stdlib only** unless the file's header declares an environment. When third-party libraries are required, you'll find a conda `environment.yml` snippet at the top of the file showing exactly what to install:

```yaml
# environment.yml (example)
name: sec-py
channels: [conda-forge]
dependencies:
  - python=3.13
  - pydantic=2.*
  - hypothesis=6.*
  - cryptography=44.*
  - argon2-cffi
  - pyjwt
  - structlog
```

Create it with `conda env create -f environment.yml && conda activate sec-py`.

For CLI-only tools (`pip-audit`, `bandit`, `cosign`, `gitsign`, `osv-scanner`), commands are shown as shell blocks with expected output rather than executable cells.

---

## The Iceberg framing

Every stage is tagged with one of three quadrants from the AI-Era Adaptation framework:

- **AI-performable** — the AI can do this end-to-end (boilerplate scaffolding, lint config, CVE drafting from a diff). *Your job:* delegate, verify, move on.
- **AI-augmentable** — AI accelerates an expert (code review for security smells, threat-model first-drafts, CVE-to-codebase mapping). *Your job:* set the direction, judge the output, own the decision.
- **AI-resistant** — irreducibly human (trust decisions, embargo coordination, mentorship, judgment under uncertainty). *Your job:* invest disproportionately here — this is your durable leadership value.

A balanced practitioner does *all three*; a Steward bends time toward the third.

---

## Stage map

| # | File | Stage | Iceberg | Estimated time |
|---|------|-------|---------|----------------|
| 0 | `01-stage0-mindset-and-first-principles.md` | Mindset & First Principles | AI-resistant | ~4 h |
| 1 | `02-stage1-defensive-python.md` (+ 02a–02h) | Defensive Python | AI-augmentable | ~30 h |
| 2 | `03-stage2-test-as-defense.md` | Test as Defense | AI-augmentable | ~12 h |
| 3 | `04-stage3-runtime-security.md` | Runtime Security | AI-augmentable | ~10 h |
| 4 | `05-stage4-api-and-application-security.md` | API & App Security | AI-augmentable | ~14 h |
| 5 | `06-stage5-threat-modeling-and-architecture.md` | Threat Modeling | AI-resistant | ~10 h |
| 6 | `07-stage6-supply-chain-security.md` | Supply-Chain Security | AI-augmentable | ~14 h |
| 7 | `08-stage7-vulnerability-response-and-disclosure.md` | Vuln Response | AI-resistant | ~8 h |
| 8 | `09-stage8-ai-era-security.md` | AI-Era Security | AI-augmentable | ~10 h |
| 9 | `10-stage9-steward-and-mentor.md` | Steward & Mentor | AI-resistant | ongoing |

**Total to first pass:** ~112 hours of focused study across 4–6 months at 4–6h/week. Plus ongoing Stage 9.

### Stage 1 sub-files

Stage 1 is large enough to need a hub. Read in sequence:

| Sub-file | Topic | Time |
|---|---|---|
| `02a-type-driven.md` | Type-driven design (Pydantic v2 + stdlib typing) | ~5 h |
| `02b-boundary-parsing.md` | Parse, don't validate at trust boundaries | ~4 h |
| `02c-error-handling.md` | Custom exception hierarchies, `raise ... from`, narrow `except` | ~3 h |
| `02d-safe-deserialization.md` | Pickle is RCE; safetensors, tomllib, safe alternatives | ~4 h |
| `02e-injection-prevention.md` | subprocess, SQL, path traversal, Jinja2, ReDoS | ~5 h |
| `02f-cryptography.md` | `secrets`, `hmac.compare_digest`, pyca/cryptography | ~4 h |
| `02g-secrets-hygiene.md` | Env vars, redacting `__repr__`, structlog filters | ~3 h |
| `02h-static-analysis-stack.md` | Ruff S + Bandit + mypy + Semgrep + CodeQL | ~2 h |

---

## Prerequisites graph

```
                 Stage 0 (Mindset)
                       │
                       ▼
                 Stage 1 (Defensive Python)
                       │
              ┌────────┴────────┐
              ▼                 ▼
       Stage 2 (Test)    Stage 3 (Runtime)
              │                 │
              └────────┬────────┘
                       ▼
                 Stage 4 (API/App Security)
                       │
              ┌────────┴────────┐
              ▼                 ▼
       Stage 5 (Threat   Stage 6 (Supply
        Modeling)           Chain)
              │                 │
              └────────┬────────┘
                       ▼
                 Stage 7 (Vuln Response)
                       │
                       ▼
                 Stage 8 (AI-Era)
                       │
                       ▼
                 Stage 9 (Steward) [ongoing]
```

Stages 5 and 6 can be read in either order after Stage 4. Stage 8 references Stages 1, 4, and 6.

---

## Glossary (cross-referenced — full definitions at first use in each stage)

**Threats & taxonomy.** CIA (Confidentiality, Integrity, Availability) · STRIDE (Spoofing, Tampering, Repudiation, Information disclosure, DoS, Elevation of privilege) · LINDDUN (Linkability, Identifiability, Non-repudiation, Detectability, Disclosure, Unawareness, Non-compliance) · PASTA (Process for Attack Simulation and Threat Analysis) · DREAD · CWE (Common Weakness Enumeration) · CVE (Common Vulnerabilities and Exposures) · GHSA (GitHub Security Advisory) · KEV (Known Exploited Vulnerabilities catalog).

**API-specific threats.** BOLA (Broken Object Level Authorization) · BFLA (Broken Function Level Authorization) · BOPLA (Broken Object Property Level Authorization) · SSRF (Server-Side Request Forgery) · ReDoS (Regular expression Denial of Service) · RCE (Remote Code Execution) · SSTI (Server-Side Template Injection).

**Standards & frameworks.** OWASP Top 10:2025 · OWASP API Security Top 10:2023 · OWASP ASVS 5.0 · OWASP LLM Top 10:2025 · NIST SSDF (Secure Software Development Framework, SP 800-218) · NIST SP 800-218A (SSDF for AI) · NIST AI 600-1 (Generative AI Profile) · NIST SP 800-53 Rev 5 · CISA Secure by Design · SLSA (Supply-chain Levels for Software Artifacts) · SBOM (Software Bill of Materials).

**Severity & prioritization.** CVSS v4.0 (Common Vulnerability Scoring System) · EPSS (Exploit Prediction Scoring System) · MTTR (Mean Time To Remediate).

**Authentication & authorization.** OIDC (OpenID Connect) · MFA (Multi-Factor Authentication) · WebAuthn/Passkeys · RBAC (Role-Based Access Control) · ABAC (Attribute-Based) · ReBAC (Relationship-Based, Zanzibar-style) · JWT (JSON Web Token).

---

## Canonical source list

Every claim, CVE reference, and PEP citation in this curriculum is anchored in one of these primary sources. Bookmark them.

**Python Enhancement Proposals** — `peps.python.org`
- PEP 440 (version identifiers) · PEP 561 (`py.typed` distribution) · PEP 578 (audit hooks) · PEP 668 (externally-managed environments) · PEP 702 (`@deprecated`) · PEP 708 (dependency-confusion mitigation) · PEP 740 (index attestations) · PEP 751 (`pylock.toml`) · PEP 770 (SBOM in packages)

**Python documentation** — `docs.python.org/3.13/`
- Audit events table: `docs.python.org/3/library/audit_events.html`
- `secrets` module: `docs.python.org/3/library/secrets.html`
- `hmac` module: `docs.python.org/3/library/hmac.html`
- `subprocess` security considerations: `docs.python.org/3/library/subprocess.html#security-considerations`
- `tomllib`: `docs.python.org/3/library/tomllib.html`

**OWASP** — `owasp.org`
- Top 10:2025 — `owasp.org/Top10/2025/`
- API Security Top 10:2023 — `owasp.org/API-Security/editions/2023/en/0x11-t10/`
- ASVS 5.0 — `owasp.org/www-project-application-security-verification-standard/`
- LLM Top 10:2025 — `genai.owasp.org/llm-top-10/`
- Cheat Sheet Series — `cheatsheetseries.owasp.org`

**NIST** — `csrc.nist.gov`
- SP 800-218 SSDF v1.1 final — `csrc.nist.gov/pubs/sp/800/218/final`
- SP 800-218A SSDF for AI — `csrc.nist.gov/pubs/sp/800/218/a/final`
- AI 600-1 GenAI Profile — `nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf`
- SP 800-53 Rev 5 — `csrc.nist.gov/pubs/sp/800/53/r5/final`

**CISA** — `cisa.gov`
- Secure by Design — `cisa.gov/securebydesign`
- Known Exploited Vulnerabilities — `cisa.gov/known-exploited-vulnerabilities-catalog`

**Supply chain & signing**
- SLSA v1.2 — `slsa.dev/spec/v1.2/`
- Sigstore docs — `docs.sigstore.dev`
- PyPI Trusted Publishers — `docs.pypi.org/trusted-publishers/`
- PyPI Attestations — `docs.pypi.org/attestations/`
- "Are we PEP 740 yet?" — `trailofbits.github.io/are-we-pep740-yet/`

**Severity scoring**
- CVSS v4.0 — `first.org/cvss/v4-0/`
- EPSS — `first.org/epss/`
- MITRE CWE — `cwe.mitre.org`

**Python security libraries**
- pyca/cryptography — `cryptography.io`
- argon2-cffi — `argon2-cffi.readthedocs.io`
- PyJWT — `pyjwt.readthedocs.io`
- Hypothesis — `hypothesis.readthedocs.io`
- Atheris — `github.com/google/atheris`
- pip-audit — `github.com/pypa/pip-audit`
- OSV-Scanner — `google.github.io/osv-scanner/`
- safetensors — `huggingface.co/docs/safetensors`

**Teaching style references** (used to calibrate tone and depth)
- Real Python — `realpython.com` — example of the cell-by-cell explanatory style this curriculum imitates
- Fred Baptiste — `github.com/fbaptiste/python-fundamentals`, `github.com/fbaptiste/python-deepdive`, `github.com/fbaptiste/pydantic-essentials`, `youtube.com/@mathbyteacademy` — first-principles narrative depth

**Foundational essays referenced throughout**
- Saltzer & Schroeder, *The Protection of Information in Computer Systems* (1975) — `cs.virginia.edu/~evans/cs551/saltzer/`
- Alexis King, *Parse, don't validate* (2019) — `lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/`
- Simon Willison, *The lethal trifecta for AI agents* (June 2025) — `simonwillison.net/2025/Jun/16/the-lethal-trifecta/`
- Google Project Zero, *From Naptime to Big Sleep* (Oct 2024) — `googleprojectzero.blogspot.com/2024/10/from-naptime-to-big-sleep.html`

---

## How each stage file is structured

Every stage file follows the same skeleton so you always know where to find what:

1. **Header block** — stage number, time, prereqs, Iceberg quadrant, learning objective, environment.
2. **Why this stage matters** — one or two real CVEs/incidents that make the stage concrete.
3. **Core concepts** — sequenced. Each concept gets:
   - Definition (what)
   - Why it matters (the threat — CWE / OWASP / CVE references)
   - Mechanism (how Python actually does it — the Baptiste deep-dive angle)
   - Minimal runnable example (RealPython style — copy into a cell)
   - Anti-pattern ↔ Safe-pattern pair (CERT/Refactoring.Guru style)
   - Try-it-yourself variations (you predict, then run)
   - Common pitfalls
4. **Hands-on lab** — 30–90 min synthesis exercise with starter code, build steps, verification commands, and a reference solution.
5. **Tools used in this stage** — a table: name · purpose · install · catches · misses · docs.
6. **References** — primary sources only.
7. **Connections** — pointers backward and forward.
8. **Self-check / quiz** — 5–10 questions with answers in a collapsible block.
9. **Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →** closing block in your standing format.

---

## Cadence recommendation

Apply your standing **70/20/10** allocation to this curriculum:

- **70% build** — the lab in each stage; the shippable artifact that lands in `conda-helpers/security/` or `docs/specs/`.
- **20% peer-learn** — pair-debug a security issue; do a security PR review using the stage's checklist.
- **10% formal study** — one PEP, one OWASP cheat sheet, or one NIST section per week. No more.

**Quarterly:** Iceberg review (which Stage-1/2 tasks are now AI-performable? reclaim time toward Stage 5/8/9). Toolchain re-audit. Update your personal CVE corpus (introduced in Stage 9).

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** treat this curriculum as an SDD epic — each stage file is a sub-spec; each lab is a shippable artifact.
- **For future →** open a private Jira epic `SEC-MASTER` with one sub-ticket per stage; link each ticket to its corresponding markdown file.
- **Automate it →** drop these files into `docs/learning/security/` in your knowledge repo; add a pre-commit hook that runs `markdownlint` on the directory; track stage completion with checkboxes in this file.
- **Watch out for →** reading without building — every stage MUST end with a shipped lab. Reading-only progression is Iceberg-fragile.
- **Post-mortem →** at month 3, month 6, and month 12, run a structured retrospective: which stages have shipped artifacts? which Iceberg quadrant has gained the most hours? if a stage stalls 8+ weeks, re-spec it (probably too big).

---

**Docs →** Store this index at `docs/learning/security/00-master-index.md`. Cross-link from your project root `README.md` and from any `SECURITY.md` you maintain.
