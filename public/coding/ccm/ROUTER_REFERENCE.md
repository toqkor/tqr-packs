---
type: Reference
title: CCM — Coding & Engineering Domain Index
description: Compact JIT router for software engineering, AI-era code review, Python/Rust/Shell craft, security, and TDD.
tags: [ccm, coding, code-review, python, security, routing]
status: stable
generated: { by: "corp-vp-eng", at: "2026-12-12T22:50:00Z" }
stale_after: "2027-06-12"
x-tqr-ccm-layer: domain
---

# Coding & Engineering Domain Index

JIT router for coding standards, AI-era code review, refactoring, security, and systems craft.

## Task -> JIT File Routing Matrix

| Task Category | Read (in order) | Scope |
| :--- | :--- | :--- |
| **Coding Agent Instructions & BSSN/SDD** | `methodologies/agent_instructions_coding.md` -> `.ai/rules/systematic-debugging-and-bssn.md` -> `.ai/okf/standards/bssn-cupid-sdd-gating.md` | 8-section manual, CUPID, SDDxBSSN triage, concurrency/memory matrix. |
| **Build & Packaging Debugging** | `python/packaging/_index.md` -> `python/packaging/systematic-build-and-packaging-debugging.md` -> `skills/systematic-build-debugger/SKILL.md` | PEP 517/621, `conda-build`/`rattler-build`, RPATH/`otool`/`patchelf`, `ddmin`. |
| **AI-Era Code Review (T3.1-T3.7)** | `rules/subtractive-ai-consolidation-and-verification.md` -> `standards/ai_era_code_review.md` -> `runbooks/ai-code-review/ast_codemod_and_semantic_review.md` | `COD-R001..R008`, `<=700` LOC slices, 5-check review, `statefuzz`, undo-the-fix. |
| **Classic TDD & Remediation** | `.ai/rules/classic-tdd.md` -> `.ai/skills/classic-tdd/SKILL.md` -> `.ai/okf/standards/classic-tdd.md` | Red -> Minimal Green -> AST/Benchmark Refactor, test write-lock. |
| **Code Review & Simplification** | `.ai/skills/elephant-goldfish-review/SKILL.md` -> `.ai/skills/find-bugs/SKILL.md` -> `.ai/skills/code-simplifier/SKILL.md` | Cold review, security/bug audit, LibCST/ast-grep simplification. |
| **Python Mastery & Patterns** | `python/README.md` -> `python/roadmaps/` -> `python/idiomatic-mastery/_index.md` | 19-track Python corpus, sans-IO, typing, FastAPI, DDIA. |
| **CS, Architecture & Systems** | `cs-fundamentals/README.md` -> `software-engineering/README.md` -> `rust/README.md` -> `shell/README.md` | Algorithms, SOLID/DDD, Rust ownership/FFI, POSIX/Bash. |
| **Defensive & LLM Security** | `.ai/rules/rule-of-two-and-agent-security.md` -> `runbooks/security/00-master-index.md` -> `security/gap-topic-security-guide-2026.md` | Rule of Two, STRIDE, Semgrep, supply-chain, 20-layer DiD. |
| **Frontend & Web Standards** | `.ai/rules/modern-frontend.md` -> `frontend/modern-frontend-standards.md` -> `.ai/okf/standards/agent-readiness-and-static-web-hardening.md` | HTML5, WCAG 2.1 AA, Core Web Vitals, SRI/CSP. |
| **CI/CD, Releases & Portfolio** | `cicd/ci_cd.md` -> `.ai/skills/python-release-workflow/SKILL.md` -> `.ai/skills/oss-portfolio-upgrader/SKILL.md` | OIDC releases, `semver-gate`, Bernstein waves, `tqr portfolio`. |
| **Cognitive OS & Harness** | `runbooks/cognitive-os/qloom-state-loom-protocol.md` -> `.ai/skills/hazy-rtk-context-engine/SKILL.md` -> `.ai/skills/qloom/SKILL.md` | QLOOM/QUIPU, RTK context hygiene, 5-Layer Harness. |

## Core Surfaces
- **Python Review Gates:** `src/tqr/review/{ai_code_review.py, undo_fix.py}`
- **Runbooks:** `runbooks/README.md`
- **Rules:** `subtractive-ai-consolidation-and-verification.md` (`COD-R001`..`COD-R008`)
- **Standards:** `ai_era_code_review.md`
