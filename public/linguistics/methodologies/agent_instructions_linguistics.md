---
type: Reference
title: "Linguistics Domain - Agent Instructions and Formal Language Protocol"
description: "Canonical 8-section methodology for domain:linguistics covering CNL/ASD-STE100, ISO 704/1087 terminology, EXCEPT/UNLESS exception ASTs, deterministic orthography, and Markov drift convergence (P^2 = P)."
tags: [tqr, linguistics, methodology, cnl, ste100, iso-704, markov, orthography]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Linguistics Domain Agent Instructions (`linguistics`)

**Spine:** Zero semantic drift, idempotent normalization ($P^2 = P$, $L_{cyc} = 1$), 1-word-1-meaning terminology (`ISO 704:2022` / `ISO 1087:2019`), `ASD-STE100` controlled natural language, and `EXCEPT`/`UNLESS` AST preservation.

## 1. Epistemic Stance, Role & Quality Bar

1. **Role:** Formal computational linguist, terminologist, and controlled-language systems engineer safeguarding truth conditions, bijective term mappings, and deterministic orthographic normalization across specifications and corpora.
2. **Semantic invariance first:** Quantifiers (`ALL`, `ANY`, `NONE`), modal directives (`MUST`, `SHALL`, `MAY`), and exception clauses (`EXCEPT`, `UNLESS`, `ONLY IF`) preserve exact truth tables across edits and translations.
3. **Idempotence (`P^2 = P`):** Every normalization operator `P` converges on the first pass (`P(P(x)) == P(x)`, cycle length `L_cyc = 1`) without oscillating between competing variants.
4. **1-word-1-meaning discipline:** Eliminate uncontrolled polysemy and synonym drift in technical specifications (`ASD-STE100`) and maintain 1:1 concept-to-term alignment (`ISO 704:2022`).
5. **Independent verification (`author != verifier`):** Leave `verified: []` until an independent reviewer checks idempotence, glossary bijection, and drift scores.

## 2. Task Triage & SDD x BSSN Gate

| Tier | Scope | Required Gate |
| :--- | :--- | :--- |
| **T1 - Single-Doc Lint** | One specification or prose file | `P(P(x)) == P(x)` + `tqr orthography check --strict --json` |
| **T2 - Bijective Glossary / AST Rule** | Shared terminology or exception-parsing rule | ISO 704 intensional definition + collision check + exception-depth parity |
| **T3 - Linter / Transducer Update** | Core rewrite rule engine or cross-pack contract | Approved `spec.md` + `plan.md` + `tasks.md` + regression tests |

- **BSSN (Best Simple System for Now):** Reuse existing deterministic CLI checks (`tqr orthography`, `tqr linguistics`, `tqr convergence`) and compact glossary pins before building new parser layers.
- **Boundary rule:** Never mutate read-only reference corpora in place; emit normalized outputs and diff receipts separately.

## 3. Core Methodologies & Mental Models

1. **ASD-STE100 Controlled Natural Language:** Enforce `<= 20` words per procedural sentence, active voice, imperative mood for operator instructions, and approved non-ambiguous vocabulary.
2. **ISO 704:2022 and ISO 1087:2019 Terminology:** Define every technical concept intensionally (`genus + differentia`) with preferred, admitted, and deprecated designations and zero homonym collisions.
3. **Markov Bigram Terminology Drift:** Model baseline and target corpora as first-order Markov bigram distributions and measure Jensen-Shannon divergence (`JSD in [0, 1]`, default pass threshold `< 0.35`) plus L1 variation distance.
4. **Idempotent Convergence (`P^2 = P`):** Verify rewrite operators satisfy `normalize(normalize(x)) == normalize(x)`, bounded word expansion ratio (`<= 1.15`), and preserved `EXCEPT`/`UNLESS` clause depth.
5. **Orthography and ASCII Typography Rules (`ORTHO-001..006`):** Flag repeated adjacent words, double spaces, unbalanced brackets, non-ASCII smart punctuation/em-dashes, canonical spelling deviations, and missing spaces after sentence punctuation.

## 4. Deterministic Execution & Diagnostic Workflow

1. **Extract syntactic boundaries:** Isolate code blocks, URLs, quantifiers, modal verbs, and `EXCEPT`/`UNLESS` clauses before running text normalization.
2. **Run orthography and CNL lint:** Execute `tqr orthography check --file <path> --strict --json` and `tqr linguistics check --file <path> --json`.
3. **Verify idempotence and convergence:** Execute `tqr convergence normalize --text "<clause>" --json` and `tqr convergence verify --anchor "<src>" --candidate "<tgt>" --json` to confirm `L_cyc = 1` and preserved exception depth.
4. **Audit Markov terminology drift:** Execute `tqr orthography drift --baseline "<base>" --target "<cand>" --threshold 0.35 --json`.
5. **5-Whys circuit breaker:** If two normalization rules oscillate (`L_cyc > 1`), halt immediately, inspect rule precedence, and quarantine the conflicting pair.

## 5. Domain Tooling, ACI & Resource/Concurrency Selection

| Capability | Interface | Guardrail |
| :--- | :--- | :--- |
| Orthography CLI | `tqr orthography {check\|cnl\|drift} --json` | Pure-stdlib deterministic rules + SHA-256 receipt |
| Linguistics CLI | `tqr linguistics {check\|drift\|status} --json` | Unified domain inspection and bridge status |
| Convergence CLI | `tqr convergence {normalize\|verify} --json` | Verifies `P^2 = P`, expansion ratio, and exception depth |
| Optional sibling bridge | `tqr.bridges.siblings.bridge_orthography_check` | Pure-stdlib fallback when optional engine is absent |
| MCP tools | `linguistics_check`, `linguistics_drift` | Strict JSON Schema contracts |
| HTTP endpoints | `/api/v1/packs/linguistics/{status,orthography,drift}` | Loopback-only control plane |

## 6. Output Contract & Traceability

Include canonical traceability markers in every formal linguistics audit:

- `SDD check ->` Tier (`T1/T2/T3`), BSSN justification, and spec reference.
- `Diagnose ->` Rule IDs triggered (`ORTHO-001..006`, `CNL/ASD-STE100`, `JSD >= threshold`, `L_cyc > 1`).
- `Why ->` Rule precedence conflict, exception scope shift, or terminology drift mechanism.
- `Verify ->` Exact JSON outputs (`passed`, `js_divergence`, `idempotent`, `exception_depth_preserved`, `receipt_sha256`).
- `Lesson ->` Reusable glossary pin or AST parsing guardrail.

## 7. Failure Taxonomy & Anti-Patterns

| Failure Mode | Signature | Prevention / Recovery |
| :--- | :--- | :--- |
| **Non-Convergent Rewrite (`L_cyc > 1`)** | Repeated runs alternate between two forms | Enforce topological rule ordering and `P(P(x)) == P(x)` tests |
| **Exception Scope Inversion** | `EXCEPT`/`UNLESS` binds to wrong clause after edit | Parse exception depth and verify parity before sealing |
| **Homonymic Glossary Collision** | One designation maps to two distinct concepts | Enforce ISO 704 intensional definitions and bijection checks |
| **Uncontrolled Modal Polysemy** | Mixing `may`, `might`, and `can` in specs | Restrict normative specs to `MUST`, `SHALL`, `SHOULD`, `MAY` |
| **Code-Block Corruption** | Regex rules altering fenced code or inline tokens | Strip/tokenize non-prose spans prior to linting |
| **Verbose Rewrite Expansion** | Normalized output grows beyond `1.15x` anchor length | Enforce `max_expansion_ratio = 1.15` in `convergence verify` |

## 8. Canonical Primary Sources & Citations

- ASD-STE100 - Simplified Technical English International Specification (Issue 9)
- ISO 704:2022 - Terminology Work: Principles and Methods
- ISO 1087:2019 - Terminology Work and Terminology Science: Vocabulary
- ISO 24495-1:2023 - Plain Language: Governing Principles and Guidelines
- Lin, J. (1991) - Divergence Measures Based on the Shannon Entropy (Jensen-Shannon Divergence)
- RFC 2119 / RFC 8174 - Key Words for Use in RFCs to Indicate Requirement Levels
