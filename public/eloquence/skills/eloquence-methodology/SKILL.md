---
type: Skill
name: eloquence-methodology
title: "Eloquence Methodology"
description: "Applies the Eloquence v3.4 human-presentation methodology (Diátaxis, Williams, Orwell, Kurylo, Quintilian, Duarte, maintainer Voice-DNA) with eloquence-engine, tqr domain and anti-slop linters to any text a human will read. Do NOT trigger when: the output is a machine-wire payloa"
status: draft
tags: [tqr, skill, eloquence]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Eloquence, Rhetoric & Human Presentation Methodology

Operationalizes [`agent_instructions_eloquence.md`](../../methodologies/agent_instructions_eloquence.md) as TQR's final human-presentation layer. BSSN = Best Simple System for Now: reuse an existing target and register before inventing structure.

## Do NOT trigger when:

- The artifact is machine-to-machine (`JSON`, `YAML`, `QUIPU/2.0`, SQL, diffs, logs) — use schema formatting or `eloquence-engine ste100`.
- The task is orthography, STE100 conformance or Markov drift without a reader-facing goal — use `domain:linguistics`.
- The task is code, refactoring or tests with no prose deliverable.

## 📐 TQR Concept Contract

```yaml
routing:
  when: "Text, talk, doc or post for human readers: polish, structure, register, domain prose, TED-style talk, domain article, LinkedIn/Medium post."
  reads:
    - ../../methodologies/agent_instructions_eloquence.md
    - ../../ccm/README.md
    - ../../personas/maintainer/domain_style_registry.json
    - ../../personas/maintainer/platform_playbooks.md
    - ../../rules/10-anti-ai-slop-and-synthetic-prose-firewall.md
    - ../../targets/README.md
  never_load:
    - ../../worldview/archive/
    - ../../personas/maintainer/corpus_blog_extracts.json
    - ../../personas/maintainer/corpus_scholarly_extracts.json
    - ../../personas/maintainer/corpus_domain_extracts.json
  tools: [eloquence-engine, "tqr eloquence", "tqr domain", human_prose_linter.py, target_linter.py, ted_story_linter.py]
  artifact: "Final text + throughline + axis tag + audit evidence block"
  eval_cases: [eloquence-gp-01, eloquence-gp-02]
```

## Commands & Gates

`PY=python3`, cwd `~/.config/tqr`, `tqr` = `$PY -m tqr`. Script paths are relative to `domains/eloquence/`.

| Gate | Command | Pass condition |
| :--- | :--- | :--- |
| G1 Blueprint | `eloquence-engine plan --audience <a> --intent <i> --domain <d> --target <t> --json` | Axes locked |
| G2 Structure | `eloquence-engine fsm --file draft.md --target <t> --json` | 7-Law FSM pass |
| G3 Slop audit | `eloquence-engine audit --file draft.md --target <t> --language uk --json` | Zero slop markers |
| G4 Linter | `$PY scripts/human_prose_linter.py --file draft.md --lang uk --profile domain --json` | PASS; `--protect-term` for domain terms |
| G5 Orthography | `tqr domain check --file draft.md --profile strict-2026 --json` | 0 errors (domain) |
| G6 Target | `$PY scripts/target_linter.py --target <slug> --file draft.md --language uk` | PASS |
| G7 Talk | `$PY scripts/ted_story_linter.py --file talk.md` | PASS (talks/stories only) |
| G8 Preservation | `tqr eloquence preserve --file draft.md --json` | Numbers, negations, terms intact |

Other engine subcommands: `polish, ste100, chain, svg, locales, catalog, benchmark, rules, mcp`. `eloquence-engine mcp` serves **11 MCP tools** (`eloquence_plan … eloquence_rules`, source `mcp_server.py`); "10 MCP Tools" in the domain README/ccm is stale.

## Workflow

1. **Triage (BSSN + risk):** Tier 1 polish (1 turn), Tier 2 long-form/public (target + persona + G5), Tier 3 new target/FSM/rules (`spec.md` + `plan.md` + `tasks.md` first).
2. **Calibrate 7 axes:** Domain, Audience, Intent, Surface (`../../targets/`), Register (`blog_social`, `popular`, `pop_science`, `scientific_research`, `scientific_academic`, `encyclopedic_domain`), Language, Constraint (STE100 vs living prose). Run G1.
3. **Write the throughline** (`<= 20` words) before any draft.
4. **Macro pass:** Diátaxis quadrant purity for docs (Tutorials / How-to / Reference / Explanation); Quintilian *Inventio → Dispositio → Elocutio → Memoria → Pronuntiatio* and Duarte *What is / What could be* for talks. Run G2.
5. **Micro pass:** Williams (actors as subjects, actions as verbs, old-to-new); Orwell's 6 rules; Kurylo anti-calque syntax and euphony (`/`, `/`) for domain; persona phrasebook for `@maintainer` surfaces.
6. **Audit loop:** G3 → G4 → G5 → G6 (→ G7) → G8 on the final draft. After 3 failed loops, stop and fix structure (quadrant, throughline, register), not sentences.
7. **Deliver** with the output block below.

## Output Block

```text
Throughline -> <one sentence>
Axes -> audience=<a> intent=<i> surface=<t> register=<r> lang=<uk|en> quadrant=<q|n/a>
SDD check -> Tier <1|2|3>; spec <n/a|path>
Diagnose -> <main defect found>
Why -> <root cause>
Verify -> G3 slop=0; G4 PASS; G5 0 errors; G8 intact
Lesson -> <one reusable rule>
```

## Verification Checklist

- [ ] Throughline stated and echoed in opening and closing.
- [ ] Register matches `domain_style_registry.json` for the surface.
- [ ] No quadrant bleed (docs) / sparkline present (talks).
- [ ] G3–G6 outputs pasted from the final draft, not an earlier one.
- [ ] Numbers, negations, URLs, code and `protect_terms` unchanged (G8).
- [ ] No chatbot openers/closers or «  X,  Y» reversals (RB-10).

## References

- Manual: [`../../methodologies/agent_instructions_eloquence.md`](../../methodologies/agent_instructions_eloquence.md) · Router: [`../../ccm/README.md`](../../ccm/README.md)
- Persona: `../../personas/maintainer/README.md` · `phrasebook_and_lexicon.md`
- Rules: [`RB-09`](../../rules/eloquence-governance.md) · `RB-10` · `RB-12`
- External: https://diataxis.fr/compass/ · https://vale.sh/docs/styles · https://www.asd-ste100.org/about.html · https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Quintilian/Institutio_Oratoria/home.html · https://www.encyclopediaofukraine.com/display.asp?linkpath=pages%5CK%5CU%5CKuryloOlena.htm · https://iul-nasu.org.ua/pro-instytut/istoriya-instytutu.html
