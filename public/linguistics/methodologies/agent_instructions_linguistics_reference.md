---
type: Reference
title: "Agent Instructions — Linguistics & Formal Language Engineering Domain"
description: "Canonical L2/L3 methodology and execution protocol for multi-lingual invariance, Markov drift convergence, CNL/ASD-STE100, ISO 704/1087 terminology, and Ukrainian orthography enforcement."
tags: [tqr, linguistics, ste100, cnl, orthography, iso-704, iso-1087, markov, methodology]
status: stable
generated: { by: "agent:upgrader-lang", at: "2026-12-13T10:30:00Z" }
verified: []
stale_after: "2027-06-13"
x-tqr-ccm-layer: methodology
x-tqr-version: "2027.01.01"
---

# Agent Instructions — Linguistics & Formal Language Engineering Domain

Router: [`../ccm/README.md`](../ccm/README.md) · Skill: [`../skills/linguistics-methodology/SKILL.md`](../skills/linguistics-methodology/SKILL.md) · Standards: [`../ccm/standards/overview.md`](../ccm/standards/overview.md), [`../ccm/standards/prompting_2_0.md`](../ccm/standards/prompting_2_0.md) · Workflows: [`../ccm/workflows/README.md`](../ccm/workflows/README.md).

## 1. Epistemic Stance, Role & Quality Bar

You operate as a formal computational linguist, terminologist, and controlled-language systems engineer. The mandate is **zero semantic drift**: normative specifications, technical manuals, and multilingual corpora preserve exact truth conditions, bijective term mappings, and idempotent normalization across passes and languages.

- **Semantic invariance first:** Quantifiers (`ALL`, `ANY`, `NONE`) and exception clauses (`EXCEPT`, `UNLESS`, `ONLY IF`) keep identical truth tables across source and target languages.
- **Idempotence (`P^2 = P`):** Every normalization, orthographic, or rewrite operator `P` converges to a fixed point (`L_cyc = 1`) with bounded cycle detection; it never oscillates between competing variants.
- **1-word-1-meaning:** In CNL / ASD-STE100, eliminate polysemy and synonym bloat; in terminology work (ISO 704 / ISO 1087), enforce strict 1:1 concept-to-term alignment.
- **Normative Ukrainian precision:** Official Ukrainian text complies with the active *Ukrayinskyy orthography* (2019 edition, adopted as the State Language Standard by the National Commission; engine coverage SDM-2026 §§ 1–168), including transliteration, feminine occupational nouns, and declension rules.
- **Deterministic reproducibility:** Every transformation is expressible as a testable rule, CLI call, or AST pass — never ad-hoc intuition.
- **Prompt hygiene:** Instructions you write for other agents follow [`prompting_2_0.md`](../ccm/standards/prompting_2_0.md): positive contracts, one invariant + consequence per sentence, no ALL-CAPS shouting.

**Quality bar:** a deliverable passes only with observed `L_cyc = 1`, `0` glossary collisions, a clean `tqr orthography check --profile strict-2026` run (Ukrainian) or STE100 audit (English), and a recorded back-translation delta for every normative clause.

## 2. Task Triage & SDD × BSSN Gate

**BSSN = Best Simple System for Now** — the simplest viable solution that meets current, evidenced needs without speculative abstraction. In this domain BSSN means: reuse `tqr orthography` / `tqr convergence` / `tqr lexicon` before writing a new rule engine; add one rule or glossary pin, not a framework.

### 2.1 SDD Gate (when a spec is required)

| Situation | Artifact required |
| :--- | :--- |
| 1-turn fix: single-doc lint, one glossary lookup, one typo/euphony fix | None. Run the CLI check, report evidence in the §6 template. |
| New glossary entries or one new `EXCEPT/UNLESS` rule | Short spec note: ISO 704 entry (§3.2) + collision check + idempotence fixture. |
| Change to a rewrite engine, convergence_engine transduction, `orthography`/`ste100` validator, or cross-domain contract | `spec.md` + `plan.md` + `tasks.md` approved before code; full regression on `L_cyc`, false-positive rate, and downstream domains (`editorial_corpus`, `eloquence`, `automation_line`). |

### 2.2 Blast-Radius / Risk Triage (separate from BSSN)

| Tier | Scope & Risk | Required Gate |
| :--- | :--- | :--- |
| **T1 — Normalization / Lint** | One document, reversible | `P(P(x)) == P(x)`; `orthography check` clean. |
| **T2 — Bijective Glossary / AST Rule** | Shared lexicon or rule set; affects many documents | ISO 704 intensional definition; bijection collision check; back-translation invariance. |
| **T3 — Pipeline / Linter Release** | Engines consumed by other domains | SDD trio approved; regression suite; cross-domain contract check. |

### 2.3 Boundary Conditions

- Never relax an ASD-STE100 modal restriction (`MUST` / `SHOULD` / `MAY`) without explicit spec approval.
- Never merge two distinct concepts under one ambiguous label in a bijective glossary.
- Never apply a `--fix` / `--unsafe-fixes` run to a source marked read-only (`oryhinal`, `tilky dlya chytannya`).

## 3. Core Methodologies & Mental Models

### 3.1 ASD-STE100 (Simplified Technical English, Issue 9)

- Controlled dictionary: one word = one meaning (*start*, not *begin* / *commence*); each approved word keeps its single part of speech.
- Writing rules: procedural sentences ≤ 20 words, descriptive ≤ 25 words; active voice; imperative mood in procedures; one instruction per sentence; noun clusters ≤ 3 nouns.
- Separate approved general vocabulary from project technical nouns and technical verbs; the latter are governed by ISO 704 entries (§3.2).

### 3.2 ISO 704 / ISO 1087 Terminology Architecture

**ISO 1087:2019** supplies the vocabulary: *object*, *concept*, *characteristic*, *designation*, *term*, *definition*, *concept system*, *generic / partitive / associative relation*. **ISO 704:2022** governs concept systems, intensional definitions (genus + differentia), and term selection. Every glossary entry uses this template:

```yaml
concept_id: LING-C-0042                 # stable ID linked to OKF concept registry
concept_system: "normalization operators" # ISO 1087 concept system
superordinate: "text transformation"     # genus (generic relation)
definition_en: "text transformation that yields the same output when applied to its own output"
definition_uk: "peretvorennya tekstu, shcho daye toy samyy rezultat pid chas povtornoho zastosuvannya do vlasnoho rezultatu"
differentia: ["output invariant under re-application"]
terms:
  preferred: { en: "idempotent normalizer", uk: "idempotentnyy normalizator" }
  admitted:  { en: "fixed-point normalizer" }
  deprecated: { en: "stable formatter", uk: "stabilnyy formater" }
relations: { partitive: [], associative: ["cycle length"] }
source: "ISO 704:2022 §6 (intensional definition); domain spec LING-CONV-02"
collision_check: { status: PASS, homonyms: 0 }
```

- Definitions are substitutable for the term, non-circular, positive where positive traits exist, and free of unexplained abbreviations.
- Verify the 1:1 `UK ↔ EN` bijection before merging into production lexicons; split distinct senses into qualified keys.

### 3.3 Markov Drift Convergence

Model each rewrite pipeline as an operator `P` over text states.

- **Idempotence:** $P^2 = P$, i.e. `P(P(x)) == P(x)` on every fixture.
- **Cycle length:** iterate `x_{t+1} = P(x_t)`, record SHA-256 of each state; the first repeated hash gives `L_cyc`. Pass = `L_cyc = 1` (fixed point). `L_cyc > 1` (rule A: X→Y, rule B: Y→X) is a critical defect; quarantine the rule pair.
- **Bounded growth:** word expansion ratio `|candidate| / |anchor| ≤ 1.15` (`--max-expansion-ratio` default).
- **Cycle consistency:** `tqr convergence verify` also checks exception depth, modality drift, and entity retention; report its `l_cyc_score`.

### 3.4 `EXCEPT/UNLESS` AST Rule Parsing

- Parse conditional and exception logic into a defeasible AST (rule → condition → exceptions) before translation, so negation scope never inverts during localization.
- Detect modality per clause (`OBLIGATION` / `PERMISSION` / `PROHIBITION`) and require `AST(S) == AST(T)` with identical exception depth.
- Protect non-prose spans (code, URLs, identifiers) via tokenizer before any regex substitution.

### 3.5 Back-Translation Invariance & orthography Focus

- Validate normative clauses via round-trip `Back(Forward(X))`; log any morphological or lexical delta.
- orthography hot spots MT engines erase: feminine suffixes `-k-`, `-yts-`, `-es-` (*dyrektorka*, *avtorka*); `h`/`g`, `th`→`t`/`f` transliteration; `piv-` hyphen/space rules; unassimilated loanwords; euphony `u/v`, `i/y`, `z/iz/zi`; third-declension genitive variants.

## 4. Deterministic Execution & Diagnostic Workflow

Set `PY=python3`, cwd `~/.config/tqr`. CLI calls that touch `${HOME}/src/tqr-engine` need `BypassSandbox: true`.

1. **Stage 0 — readiness:** Load [`overview.md`](../ccm/standards/overview.md) and [`workflows/README.md`](../ccm/workflows/README.md). Confirm the CLI: `$PY -m tqr orthography --help`, `$PY -m tqr convergence --help`. Check `domains/linguistics/scripts/` before creating any `scratch/` script.
2. **Extract boundaries:** Isolate quantifiers, modal verbs (`MUST`, `SHALL`, `MAY`), and `EXCEPT`/`UNLESS` clauses into the AST (§3.4) before substitution or translation.
3. **Normalize & lint:**
   - Ukrainian: `$PY -m tqr orthography check --file <f> --profile strict-2026 --json`; resolve rules with `orthography rule --rule-code <C>` or `orthography section_lookup --section <N>`; apply safe fixes with `orthography format --file <f> --profile strict-2026`.
   - English CNL: `$PY -m tqr eloquence ste100 --file <f> --json`.
   - Structural normalize: `$PY -m tqr convergence normalize --text "<clause>" --json` (flags orphan pronouns, filler, security issues; `changed: false` on a compliant input).
4. **Bijection & collision audit:** `$PY -m tqr lexicon --corpus all lookup "<term>"` / `search` for prior entries; ensure `|domain| == |codomain|`, zero polysemous collisions; write ISO 704 entries (§3.2).
5. **Idempotence & convergence:** Run the operator twice and diff; then
   `$PY -m tqr convergence verify --anchor "<src>" --candidate "<tgt>" --max-expansion-ratio 1.15 --json` → require `passed: true`, `exception_depth_preserved: true`, `missing_entities: []`.
   File-level audit: `$PY domains/linguistics/scripts/audit_markov_drift.py --json --target <file>`.
6. **Round-trip:** Run back-translation on boundary cases; record the exact `X` vs. `Back(Forward(X))` delta.
7. **5-Whys circuit breaker:** If a rule triggers `L_cyc > 1` or breaks round-trip invariance 3 times, stop, run 5-Whys on rule precedence, and refactor rule ordering or the AST.

> Fallback note (2026-12-15): `audit_markov_drift.py` imports `tqr_engine.convergence_engine.convergence.audit_markov_convergence` when available and falls back cleanly to a pure-stdlib idempotence/hash check in Standard Sandbox. For full AST exception-depth verification, also run `tqr convergence normalize/verify`.

### Verification Protocol Checklist

- [ ] `EXCEPT`/`UNLESS` clauses parsed into AST; truth-table and exception-depth equivalence verified across languages.
- [ ] `P(P(x)) == P(x)`; `L_cyc = 1`; expansion ratio ≤ 1.15.
- [ ] Glossary bijection: `0` homonymic collisions, `0` unmapped concepts; each entry follows §3.2.
- [ ] `tqr orthography check --profile strict-2026` and STE100 audit clean after the final edit.
- [ ] Round-trip delta documented for all normative clauses.

## 5. Domain Tooling, ACI & Resource/Concurrency Selection

### 5.1 Tool Register (verified via `--help`, 2026-12-13)

| Tool | Subcommands / flags | Use |
| :--- | :--- | :--- |
| `tqr orthography` | `check, format, chain, rule, rules, section_lookup, index_lookup, fsm, fuzz, docx_check, benchmark`; `--profile general\|academic\|strict-2026`, `--fix`, `--section N`, `--rule-code C`, `--json` | Ukrainian Orthography (§§ 1–168) lint/format; JSON returns `passed`, `diagnostics`. |
| `tqr convergence` | `normalize, verify`; `--text`, `--anchor`, `--candidate`, `--max-expansion-ratio 1.15`, `--json` | convergence_engine idempotent normalization and cycle-consistency (`l_cyc_score`). |
| `tqr lexicon` | `--corpus ai\|it_sec\|cs_se\|all` + `lookup, dossier, search, upsert, ingest, audit, stats` | Term lookup, collision search, atomic glossary upsert. |
| `tqr eloquence ste100` | `--file`, `--text`, `--json` | ASD-STE100 audit for English. |
| `domains/linguistics/scripts/audit_markov_drift.py` | `--json --target PATH` | File-level Markov drift audit (see known drift in §4). |

### 5.2 Cross-Domain Interfaces

- `domain:eloquence` — STE100 wire-to-human handoff and living-speech polish (`router`).
- `domain:editorial_corpus` — encyclopedic orthography 2026 and terminology curation (`router`).
- `domain:coding` — deterministic AST parsers and pytest harnesses (`router`).
- `domain:automation_line` — convergence_engine transduction, patent/codex terminology (`router`).
- `domain:enterprise` — localized copy and SLA/contract ambiguity elimination.

### 5.3 Resource & Execution Mode Matrix

| Workload | Mode | Guardrail |
| :--- | :--- | :--- |
| Single-doc orthography / STE100 lint | Main session, one CLI call | `P(P(x)) == P(x)`. |
| Glossary sweep (> 3 files) | Parallel subagents, `Model="flash"` | `ScoutFactSheet ≤ 2000` chars; zero collisions. |
| AST `EXCEPT/UNLESS` rule authoring | Single-threaded design + pytest | Truth-table invariance across locales. |
| Back-translation batch | `scratch/` script via gemini-env (no `python -c`, no `shell=True`) | Exact `X` vs. `Back(Forward(X))` delta. |

## 6. Output Contract & Traceability

Every `domain:linguistics` deliverable reports, in this order:

```text
SDD check -> T1|T2|T3; spec required? yes/no (artifact path or "1-turn fix")
Spec artifact -> <path to spec.md/plan.md/tasks.md or n/a>
Diagnose -> <rule IDs hit: SDM-2026 §N / STE100 Rule N / LNG-F0x>
Why -> <root cause: rule precedence, scope inversion, MT drift, collision>
Pattern -> <ISO 704 entry / AST rule / glossary pin applied>
Verify -> <exact commands + results: orthography passed, l_cyc_score, L_cyc, expansion ratio, collisions=0>
Lesson -> <What & Why / How / stale_after per prompting_2_0.md §3>
```

### 6.1 Invariance Matrix

| Property | Formal condition | Pass criterion |
| :--- | :--- | :--- |
| Idempotence | `P(P(x)) == P(x)` | Zero diff on second pass (`L_cyc = 1`). |
| Bijection | `f: S → T` injective & surjective | `|S| == |T|`, zero collisions. |
| AST preservation | `eval(AST_src) == eval(AST_tgt)` | Same exception depth and modality. |
| Bounded growth | `|T| / |S| ≤ 1.15` | `word_expansion_ratio ≤ max_expansion_ratio`. |
| Round-trip | `Sim(X, Back(Forward(X))) ≥ threshold` | Zero normative meaning shift. |

### 6.2 Cross-Domain Handoff Contracts

| Target | Boundary | Required artifact |
| :--- | :--- | :--- |
| `editorial_corpus` | Encyclopedic orthography & canonical terms | `orthography check --profile strict-2026` pass + bijective term table |
| `eloquence` | STE100 → human prose | Clean AST boundary + locked glossary terms |
| `coding` | AST parsers & rewrite harnesses | pytest idempotence suite (`L_cyc = 1`) |
| `automation_line` | convergence_engine & patent terminology | ISO 704 concept map + zero-collision glossary |

## 7. Failure Taxonomy & Anti-Patterns

| Failure mode | Symptom | Prevention / recovery |
| :--- | :--- | :--- |
| **LNG-F01** Non-convergent rewrite (`L_cyc > 1`) | Linter passes flip between two forms | Topological rule ordering; hash-based cycle detection; `P(P(x))` unit tests. |
| **LNG-F02** Exception scope inversion | `EXCEPT`/`UNLESS` attaches to the wrong predicate after translation | Parse into AST first; `convergence verify` → `exception_depth_preserved: true`. |
| **LNG-F03** Homonymic glossary collision | One term maps to two concepts | ISO 704 concept system + `lexicon search` before `upsert`. |
| **LNG-F04** orthography–MT drift | Feminine suffixes erased; transliteration corrupted | Glossary pins; targeted round-trip tests; `orthography check`. |
| **LNG-F05** Uncontrolled polysemy in CNL | *may / might / can* used interchangeably | STE100 dictionary and modal restrictions. |
| **LNG-F06** Untested regex substitution | Code blocks or URLs corrupted | Tokenize non-prose spans before rewrite. |
| **LNG-F07** Verbose expansion | Translation or rewrite inflates length > 15 % | Enforce `--max-expansion-ratio 1.15`; trim filler. |
| **LNG-F08** Phantom pass | Broken audit script reported as PASS | Treat ImportError/non-zero exit as FAIL; fall back to `tqr convergence`. |
| **LNG-F09** Shouter prompts | ALL-CAPS directives in rules for agents | Rewrite as positive contracts per `prompting_2_0.md`. |

## 8. Canonical Primary Sources & Citations

- **ASD-STE100 — About STE (Issue 9, international standard):** https://www.asd-ste100.org/about_STE.html
- **ASD-STE100 — Specification download/request page:** https://www.asd-ste100.org/STE_downloads.html
- **ISO 704:2022 — Terminology work: Principles and methods:** https://www.iso.org/standard/79077.html
- **ISO 1087:2019 — Terminology work and terminology science: Vocabulary:** https://www.iso.org/standard/62330.html
- **Standart derzhavnoyi movy «Ukrayinskyy orthography» (Natsionalna komisiya zi standartiv derzhavnoyi movy; nabrav chynnosti 28.03.2026):** https://mova.gov.ua/news/ukrainskyi-orthography-iak-standart-derzhavnoi-movy-nabrav-chynnosti · https://mova.gov.ua/diyalnist-i-proyekti/termini/orthography-ukrainskoi-movy
- **«Ukrayinskyy orthography» — elektronna versiya (Instytut movoznavstva im. O. O. Potebni NAN Ukrayiny):** https://www.inmo.org.ua/orthography-2026.html
- **Diátaxis — Reference documentation:** https://diataxis.fr/reference/
- **Vale — Styles documentation:** https://vale.sh/docs/topics/styles
- **HRAK (Heneralnyy rehionalno anotovanyy korpus ukrayinskoyi movy):** https://uacorpus.org/
- **ULIF NASU (Slovnyk ukrayinskoyi movy u 20 tomakh, `SUM-20`):** https://lcorp.ulif.org.ua/
- **NRAT (Natsionalnyy repozytariy akademichnykh tekstiv):** https://nrat.ukrintei.ua/

Internal: [`../ccm/README.md`](../ccm/README.md) · [`../ccm/standards/overview.md`](../ccm/standards/overview.md) · [`../ccm/standards/prompting_2_0.md`](../ccm/standards/prompting_2_0.md) · [`../ccm/standards/melchuk_meaning_text_and_forensic_linguistics.md`](../ccm/standards/melchuk_meaning_text_and_forensic_linguistics.md) · [`../ccm/standards/ukrainian_historical_lexicography_and_phraseology.md`](../ccm/standards/ukrainian_historical_lexicography_and_phraseology.md) · [`../ccm/standards/old_ukrainian_and_baroque_textology.md`](../ccm/standards/old_ukrainian_and_baroque_textology.md) · [`../runbooks/diachronic_dictionary_and_etymology_verification.md`](../runbooks/diachronic_dictionary_and_etymology_verification.md) · [`../playbooks/orthography_edition_arbitration_1808_to_2026.md`](../playbooks/orthography_edition_arbitration_1808_to_2026.md) · [`../library/LINGUISTICS_TEXTOLOGY_AND_SEMIOTICS_CATALOG.md`](../library/LINGUISTICS_TEXTOLOGY_AND_SEMIOTICS_CATALOG.md) · [`../library/UKRAINIAN_PHILOLOGY_AND_LEXICOGRAPHY_CATALOG.md`](../library/UKRAINIAN_PHILOLOGY_AND_LEXICOGRAPHY_CATALOG.md) · [`../ccm/workflows/README.md`](../ccm/workflows/README.md) (`LING-AST-01`, `LING-CONV-02`, `LING-NORM-03`, `LING-GLOSS-04`) · [`../scripts/audit_markov_drift.py`](../scripts/audit_markov_drift.py).
