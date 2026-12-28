---
type: Reference
title: "Coding, Security & Cognitive AI Systems Runbooks Index"
description: Master navigation catalog and task-to-procedure routing matrix for all 60 TQR engineering runbooks across 6 tracks.
tags: [coding, security, cognitive-os, runbooks, routing, ccm]
status: stable
generated: { by: "process:tqr-import-pipeline", at: "2026-10-19T19:45:00Z" }
verified: []
stale_after: "2027-05-15"
ccm_layer: runbooks
domain: coding
tqr_version: "2026.11.14"
---

# Master Runbooks Catalog & Execution Matrix

This registry catalogs all 60 operational runbooks within the TQR engineering domain across 6 specialized tracks. Each runbook provides deterministic, step-by-step procedures, compliant code patterns, and verification receipts.

---

## 🛡️ 1. Security Engineering Runbooks (`security/` — 24 Runbooks)

| ID | Title & Procedure | Focus Area & Key Standards | File Link |
| :--- | :--- | :--- | :--- |
| **RB-SEC-00** | Security Engineering Master Index | 10-stage curriculum map & verification matrix | `00-master-index.md` |
| **RB-SEC-01** | Mindset & First Principles | Defender's asymmetric advantage, STRIDE, Zero Trust | `01-mindset-and-first-principles.md` |
| **RB-SEC-02** | Defensive Python Core Hub | Boundary parsing, error handling, crypto, injection | `02-stage1-defensive-python.md` |
| **RB-SEC-02A** | Type-Driven Defensive Design | Mypy strict, Pydantic v2 strict, illegal states unrepresentable | `02a-type-driven-design.md` |
| **RB-SEC-02B** | Boundary Parsing & Untrusted Inputs | Trust boundaries, safe paths, tomllib, zip bomb defense | `02b-boundary-parsing.md` |
| **RB-SEC-02C** | Defensive Error Handling | Exception hierarchy, `raise ... from` cause preservation | `02c-error-handling.md` |
| **RB-SEC-02D** | Safe Deserialization & Anti-Pickle | Pickle RCE mitigation, defusedxml, safe YAML/JSON | `02d-safe-deserialization.md` |
| **RB-SEC-02E** | Injection Prevention | Safe subprocess argv, parameterized SQL, template escaping | `02e-injection-prevention.md` |
| **RB-SEC-02F** | Cryptography & Randomness | `secrets` module, constant-time compare, Argon2id, AES-GCM | `02f-cryptography.md` |
| **RB-SEC-02G** | Secrets Hygiene & Env Loading | Pydantic-settings `SecretStr`, memory scrubbing, zero leak | `02g-secrets-hygiene.md` |
| **RB-SEC-02H** | Static Analysis Stack | Ruff S rules, Semgrep, Bandit, Mypy strict, pip-audit | `02h-static-analysis-stack.md` |
| **RB-SEC-03** | Testing as Defensive Armor | Property-based testing (Hypothesis), mutmut, fuzzing | `03-stage2-test-as-defense.md` |
| **RB-SEC-04** | Runtime Security & Audit Hooks | PEP 578 `sys.addaudithook`, Seccomp, structured telemetry | `04-stage3-runtime-security.md` |
| **RB-SEC-05** | API & Application Security | OWASP Top 10:2025, OWASP API 2023, FastAPI security | `05-stage4-api-and-application-security.md` |
| **RB-SEC-06** | Threat Modeling & Architecture | Component-level STRIDE, PASTA, trust boundary analysis | `06-stage5-threat-modeling-and-architecture.md` |
| **RB-SEC-07** | Python Supply-Chain Security | PEP 740 attestations, Trusted Publishers, SBOM, hash pinning | `07-stage6-supply-chain-security.md` |
| **RB-SEC-08** | Vulnerability Response & Disclosure | `SECURITY.md`, CVE coordination, CVSS triage, embargoes | `08-stage7-vulnerability-response-and-disclosure.md` |
| **RB-SEC-09** | AI-Era Security & LLM Defense | Simon Willison's Lethal Trifecta, OWASP Agentic 2026 | `09-stage8-ai-era-security.md` |
| **RB-SEC-10** | Security Stewardship & Incident Drills | Personal CVE corpus, tabletop drills, security champions | `10-stage9-steward-and-mentor.md` |
| **RB-SEC-DID** | 20-Layer Defense-in-Depth | Complete 20-layer security checklist spanning dev to infra | `defense-in-depth-python-checklist.md` |
| **RB-SEC-OWASP**| OWASP Python Security Reference | 14 defensive categories and robust mitigations | `owasp-python-security-reference.md` |
| **RB-SEC-AGENT**| Security Rules for Assistants | Meta's Rule of Two, Lethal Trifecta, MCP tool safety | `security-rules-and-best-practices.md` |
| **RB-SEC-UPL** | Secure File Uploads & Notes | Multi-stage upload validation, MIME sniffing defense | `file-upload-and-notes-guide.md` |
| **RB-SEC-CURR**| Mastering Secure Python Curriculum | Iceberg quadrants, learning milestones, and exercises | `mastering-secure-python-curriculum.md` |

---

## 🔄 2. Refactoring & Code Quality Runbooks (`refactoring/` — 2 Runbooks)

| ID | Title & Procedure | Focus Area & Key Standards | File Link |
| :--- | :--- | :--- | :--- |
| **RB-REF-01** | Python Refactoring & Quality Playbook | Invariants, 2026 toolchain, AST simplification | `python-refactoring-playbook.md` |
| **RB-REF-02** | Master AI Pedagogy & Learning Prompt | Diátaxis, Fowler catalog, OWASP, NIST, 12-Factor | `ai-prompt-python-learning-playbook.md` |

---

## ⚙️ 3. Modern Engineering & Scaffolding Runbooks (`engineering/` — 9 Runbooks)

| ID | Title & Procedure | Focus Area & Key Standards | File Link |
| :--- | :--- | :--- | :--- |
| **RB-ENG-01** | Python Project Scaffolding & Layout | Clean src-layout, pyproject.toml standards, setuptools-scm | `python-project-scaffolding.md` |
| **RB-ENG-02** | PEP 561 Typing Marker & Package Exports | `py.typed` marker, typed package exports, mypy packaging | `pep561-and-typing-marker.md` |
| **RB-ENG-03** | Modern Pre-commit & CI Quality Gate | Automated pre-commit hooks, ruff, bandit, CI matrices | `precommit-and-linting-toolchain.md` |
| **RB-ENG-04** | How to Use Coding & Security Skills | Quick reference, step-by-step procedures, playbooks, safety | `how-to-use-coding-and-security-skills.md` |
| **RB-ENG-05** | Unvendoring & Debugging Compiled Libraries | `conda-build` `host:` vs `run:`, linkage tests, `nm` checks | `unvendoring-compiled-libraries-conda.md` |
| **RB-ENG-06** | Classic AI-Driven TDD & Review Remediation Playbook | Plan-gated Red -> Green -> Refactor, `ub-mode`, Bernstein waves, PR #179 telemetry | `classic-tdd-and-review-remediation-playbook.md` |
| **RB-ENG-10** | Methodology Selection & System Design Playbook | Decision matrices for methodology, architecture, storage engines, concurrency, and Python/Rust/Bash/C | `methodology-selection-and-system-design-playbook.md` |
| **RB-ENG-11** | OSS Portfolio Batch Upgrade & 7-Gate Playbook | 5-tier testing, `#![forbid(unsafe_code)]` Rust subpackages, PEP 639 licensing, Eloquence docs & GitHub sync | `oss-portfolio-batch-upgrade-playbook.md` |
| **RB-ENG-12** | WSL Native ECDSA P-384 Commit & Stack Signing | ECDSA P-384 SSH/GPG signing, `allowed_signers`, `keychain`, `--update-refs -S`, `zsh` HTTPS push | `wsl-ecdsa-p384-commit-and-stack-signing-runbook.md` |

---

## 🛡️ 4. Secure Systems Engineering Runbooks (`secure-engineering/` — 9 Runbooks)

| ID | Title & Procedure | Focus Area & Key Standards | File Link |
| :--- | :--- | :--- | :--- |
| **RB-SENG-00** | Secure Engineering Master Index | Systems hardening curriculum map & quick routing | `00-master-index.md` |
| **RB-SENG-01** | Shell Scripting Security | Strict quoting, `[[ ... ]]`, safe traps, zero `eval` (CWE-78) | `01-shell-scripting-security.md` |
| **RB-SENG-02** | UNIX, Linux, WSL & macOS Hardening | Permissions, sysctl, SSH, auditd, WSL2 boundary controls | `02-unix-linux-wsl-macos-hardening.md` |
| **RB-SENG-03** | Container & Sandbox Security | Rootless OCI/Docker, seccomp, distroless, cap drops | `03-container-and-sandbox-security.md` |
| **RB-SENG-04** | Developer Environment Security | Git signing, IDE supply-chain, dotfile & token hygiene | `04-developer-environment-security.md` |
| **RB-SENG-05** | Rust Security Engineering | `unsafe` invariants, FFI/PyO3 boundaries, `cargo-audit`/`deny` | `05-rust-security.md` |
| **RB-SENG-06** | MCP Protocol Security | Tool-poisoning defenses, authz, consent, sandboxed servers | `06-mcp-protocol-security.md` |
| **RB-SENG-07** | Security Harness & Defense-in-Depth | CI policy-as-code, automated verification gates, invariants | `07-security-harness-and-defense-in-depth.md` |
| **RB-SENG-08** | Network, TLS & Zero Trust | mTLS, TLS 1.3 cipher hygiene, Egress filtering, WireGuard | `08-network-tls-zero-trust.md` |

---

## 🏛️ 5. Senior Security Engineer Track (`senior-security/` — 8 Runbooks)

| ID | Title & Procedure | Focus Area & Key Standards | File Link |
| :--- | :--- | :--- | :--- |
| **RB-SSEC-00** | Senior Security Track Index | Staff/Senior security engineering architecture map | `00-senior-track-index.md` |
| **RB-SSEC-01** | GRC & Program Maturity | NIST CSF 2.0, SOC 2, ISO 27001, risk registers | `01-grc-and-program-maturity.md` |
| **RB-SSEC-02** | IAM & Zero Trust Architecture | OIDC, SAML, SPIFFE/SPIRE, workload identity, RBAC/ABAC | `02-iam-and-zero-trust.md` |
| **RB-SSEC-03** | Offensive & Purple Team Drills | Adversary emulation, MITRE ATT&CK, detection validation | `03-offensive-and-purple-team.md` |
| **RB-SSEC-04** | Enterprise Network Security | Segmentation, VPC flow telemetry, DNSSEC, DDoS defense | `04-enterprise-network-security.md` |
| **RB-SSEC-05** | Data Security & Privacy | Field-level encryption, tokenization, DLP, GDPR/privacy | `05-data-security-and-privacy.md` |
| **RB-SSEC-06** | PKI, Key Management & PQC | ACME, HSM/KMS envelopes, ML-KEM/ML-DSA post-quantum readiness | `06-pki-key-management-pqc.md` |
| **RB-SSEC-07** | Certifications & leadership Roadmap | Principal/Staff AppSec & Cloud Security progression guide | `07-certification-and-leadership-roadmap.md` |

---

## 🧠 6. Cognitive Agent OS & AI Architecture Runbooks (`cognitive-os/` — 11 Runbooks)

| ID | Title & Procedure | Focus Area & Key Standards | File Link |
| :--- | :--- | :--- | :--- |
| **RB-COG-01** | APEX-OS Cognitive Architecture | Four Pillars (The Spine), Cascade protocol, core axioms | `apex-os-architecture.md` |
| **RB-COG-02** | 5-Stage Autonomous Decision Engine | JTBD diagnosis, Via Negativa, Contradiction Resolution, IFR, 6 Fire Filters | `autonomous-decision-engine.md` |
| **RB-COG-03** | Hierarchical Task Networks & LATS | Contract goal decomposition, Language Agent Tree Search | `htn-planning-and-lats.md` |
| **RB-COG-04** | Tiered Memory & Context Dynamics | Core/Recall/Archival tiers, prompt cache, tombstone GC | `memory-hierarchy-and-compaction.md` |
| **RB-COG-05** | Saga Journal & Ephemeral Shadow Workspaces | Event-sourced WAL, copy-on-write staging, replay | `saga-journal-and-resilience.md` |
| **RB-COG-06** | Machine Receipts Protocol & ACI Ergonomics | Closable receipts `[RECEIPT]`, structured blockers, 50-line paging | `machine-receipts-and-aci.md` |
| **RB-COG-07** | Cascade Context Mapping (CCM) Standard | Progressive disclosure routing, router hierarchies, anti-patterns | `cascade-context-mapping-playbook.md` |
| **RB-COG-08** | TQR Portable Architecture | OKF v0.2 spec, response contract, attestation gates, PBOM | `tqr-portable-framework.md` |
| **RB-COG-09** | OKF + CCM Operational Rules & Skills | Standard rule profiles: Commits, Changelog, Plan State-Machine | `okf-ccm-rules-skills-guide.md` |
| **RB-COG-10** | QLOOM/1.0 State Loom & Handoff Protocol | 6-plane algebraic state, Quipu seal, L0–L4 projection, 8-law verification | `qloom-state-loom-protocol.md` |
| **RB-COG-11** | QUIPU × convergence_engine × QLOOM Practical Cookbook | Standalone & Triad recipes (CLI/SDK/MCP/REST), fault diagnostic matrix | `triad-quipu-convergence_engine-qloom-cookbook.md` |
| **RB-COG-12** | Pre-AI Publishing & Response Architecture | 6 editorial house profiles (`kr`/`oreilly`/`nostarch`/`pragprog`/`editorial_corpus`/`ste`), Williams flow, anti-slop | `pre-ai-publishing-and-response-architecture.md` |
| **RB-COG-13** | Question Archetypes & Response Blueprints | 8 question archetypes, 9 editorial house profiles, Provost cadence (`sigma >= 3.5`), bilingual UK/EN craft | `question-archetypes-and-response-blueprints.md` |
