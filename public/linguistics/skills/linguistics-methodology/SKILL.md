---
type: Skill
name: linguistics-methodology
title: "Linguistics Methodology"
description: "Apply zero-drift language engineering — ASD-STE100/CNL, ISO 704/1087 terminology entries, EXCEPT/UNLESS AST parsing, Markov convergence (P^2=P, L_cyc=1) and domain domain strict-2026 checks via tqr domain/convergence/lexicon. Do NOT trigger when: the task is rhetorical polish, pe"
status: draft
tags: [tqr, skill, linguistics]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Linguistics & Formal Language Engineering Methodology

Operationalizes the manual [`agent_instructions_linguistics.md`](../../methodologies/agent_instructions_linguistics.md). Router: [`../../ccm/README.md`](../../ccm/README.md).

## Do NOT trigger when:

- The goal is rhetorical calibration, persona voice, or audience polish → `domain:eloquence`.
- The goal is publishing to `example.org`, SMW templates, or wiki purge → `domain:domain`.
- The text has no normative, terminological, or orthographic constraint (casual chat, code-only diffs).

## 📐 TQR Concept Contract

```yaml
routing:
  when:
    - "domain orthography check/fix (domain §§ 1-168, profile strict-2026)"
    - "ASD-STE100 / CNL compliance of technical English"
    - "bilingual glossary entry, ISO 704 definition, term collision audit"
    - "EXCEPT/UNLESS clause translation or AST scope check"
    - "idempotence / Markov drift / cycle-consistency verification of a rewrite pipeline"
  reads:
    - ../../methodologies/agent_instructions_linguistics.md
    - ../../ccm/standards/overview.md
    - ../../ccm/standards/prompting_2_0.md
    - ../../ccm/workflows/README.md
  never_load:
    - ../../../eloquence/personas/
    - ../../../domain/
  tools:
    - "tqr domain {check,format,rule,section_lookup} --profile strict-2026 --json"
    - "tqr convergence {normalize,verify} --json"
    - "tqr lexicon --corpus all {lookup,search,upsert}"
    - "tqr eloquence ste100 --json"
    - "domains/linguistics/scripts/audit_markov_drift.py --json --target <file>"
  artifact: "§6 output block (SDD check/Diagnose/Why/Verify/Lesson) + ISO 704 term table"
  eval_cases: [linguistics-gp-01, linguistics-gp-02]
```

## ⚙️ Commands & Gates

`PY=python3`, cwd `~/.local/share/tqr` (or active package root).

| Gate | Command | Pass criterion |
| :--- | :--- | :--- |
| G1 Orthography | `$PY -m tqr domain check --file <f> --profile strict-2026 --json` | `"passed": true`, `diagnostics_count: 0` |
| G2 Rule lookup | `$PY -m tqr domain section_lookup --section <N>` / `rule --rule-code <C>` | Rule cited in `Diagnose ->` |
| G3 STE100 | `$PY -m tqr eloquence ste100 --file <f> --json` | No STE violations in procedures |
| G4 Normalize | `$PY -m tqr convergence normalize --text "<clause>" --json` | `changed: false` on second run; `has_orphan_pronouns: false` |
| G5 Cycle-consistency | `$PY -m tqr convergence verify --anchor "<src>" --candidate "<tgt>" --max-expansion-ratio 1.15 --json` | `passed: true`, `exception_depth_preserved: true`, `missing_entities: []` |
| G6 Glossary | `$PY -m tqr lexicon --corpus all search "<term>"` before `upsert` | `0` homonym collisions |
| G7 File drift | `$PY domains/linguistics/scripts/audit_markov_drift.py --json --target <file>` | Exit 0 + JSON. Currently fails with ImportError (stale `audit_markov_convergence` import) → record as FAIL, rely on G4/G5 |

Fix mode: `$PY -m tqr domain format --file <f> --profile strict-2026` only on writable copies, never on files marked `` / `  `.

## Workflow

1. **Triage (BSSN + SDD).** BSSN = Best Simple System for Now: reuse the CLI gates above before writing any new rule. 1-turn lint → no spec; new glossary/AST rule → ISO 704 entry + fixture; engine/validator change → `spec.md` + `plan.md` + `tasks.md` first. Rate blast radius T1/T2/T3 separately.
2. **Extract the AST.** Isolate quantifiers, modals (`MUST`/`SHALL`/`MAY`), and `EXCEPT`/`UNLESS`/`ONLY IF` clauses; record modality and exception depth per clause.
3. **Lint.** Run G1 (domain) or G3 (English); resolve each diagnostic via G2.
4. **Terminology.** For every new technical noun/verb write an ISO 704 entry: concept ID, genus + differentia definition, preferred / admitted / deprecated terms (EN+UK), source, collision status (ISO 1087 vocabulary). Run G6.
5. **Converge.** Run G4 twice and diff (`P(P(x)) == P(x)`); hash each pass and require `L_cyc = 1`. Run G5 on every translated normative clause; expansion ratio ≤ 1.15.
6. **Round-trip.** Back-translate boundary clauses; log the `X` vs. `Back(Forward(X))` delta, watching feminine suffixes, `/`, `-`, euphony `/`, `/`.
7. **Circuit breaker.** 3 failures of G4/G5 on one rule → stop, 5-Whys on rule precedence, refactor ordering.
8. **Report** using the block below.

## Output Block

```text
SDD check -> T1 lint, no spec required
Diagnose -> SDM-2026 §N / STE100 Rule N / LNG-F0x
Why -> root cause
Verify -> G1 passed=true; G5 l_cyc_score=1.0, ratio=1.02; collisions=0
Lesson -> What & Why / How / stale_after
```

## Verification Checklist

- [ ] AST exception depth and modality identical in source and target.
- [ ] `P(P(x)) == P(x)`, `L_cyc = 1`, expansion ratio ≤ 1.15.
- [ ] ISO 704 entry per new term; `0` collisions; `0` unmapped concepts.
- [ ] G1/G3 clean after the final edit; commands and JSON results quoted in `Verify ->`.
- [ ] Broken tooling reported as FAIL, never as PASS (LNG-F08).

## Eval Cases

- **linguistics-gp-01:** Translate "Close valve A EXCEPT when pump B runs" to domain → G5 `exception_depth_preserved: true`, G1 `passed: true`.
- **linguistics-gp-02:** Add term "idempotent normalizer" to the glossary → ISO 704 entry with preferred/deprecated terms, G6 shows 0 collisions.

## References

Manual §3 (methods), §4 (workflow), §7 (failure taxonomy), §8 (primary sources: ASD-STE100 Issue 9, ISO 704:2022, ISO 1087:2019,    « »): [`../../methodologies/agent_instructions_linguistics.md`](../../methodologies/agent_instructions_linguistics.md). Workflows LING-AST-01 … LING-GLOSS-04: [`../../ccm/workflows/README.md`](../../ccm/workflows/README.md).
