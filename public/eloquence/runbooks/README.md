---
type: Reference
title: "Eloquence Operational Runbooks Index"
description: "Index of executable operational runbooks for keynote/speech production, longform book and monograph editing, forensic linguistic and argument audits, and modular Diataxis x ISO 24495 documentation migration."
tags: [eloquence, runbooks, index, operations, keynote, editing, forensic, iso24495, okf, ccm]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.03"
---

# Operatsiyni ranbuky `domain:eloquence/runbooks/`

**Stryzhen:** Kozhen ranbuk peretvoryuye teoriyu krasnomovstva, kanony y lintery na pokrokovu protseduru z peredumovamy, determinovanymy komandamy perevirky ta chitkymy vorotamy zavershennya.

---

## 📋 Kataloh ranbukiv

| Ranbuk | Tryher zapusku | Poverkhni ta rezhymy | Klyuchovi instrumenty perevirky |
| :--- | :--- | :--- | :--- |
| [`keynote-and-speech-production-runbook.md`](keynote-and-speech-production-runbook.md) | Pidhotovka 5–45-khv vystupu, TED-promovy, dopovidi na konferentsiyi abo klyuchovoho zvernennya | `speech`, `presentation` (`write`, `edit`) | `tqr eloquence plan/audit`, `target_linter.py`, `ted_story_linter.py`, `pause-effect`, `orthography` |
| [`longform-book-and-monograph-editing-runbook.md`](longform-book-and-monograph-editing-runbook.md) | Redahuvannya, korektura abo tekstolohichna pidhotovka knyhy, monohrafiyi chy velykoho rozdilu | `book`, `research` (`edit`, `proofread`, `review`) | `target_linter.py`, `eloquence_knowledge_engine.py`, Audit Diff Matrix, `orthography` |
| [`forensic-linguistic-and-argument-audit-runbook.md`](forensic-linguistic-and-argument-audit-runbook.md) | Linhvistychna ekspertyza, audyt arhumentatsiyi, pravovyy memorandum abo sprostuvannya tez | `legal_forensic_brief`, `executive_brief` (`review`, `debate_qa`) | `tqr_eloquence_library_search`, `rostra`, *Status Causae*, matrytsya 20 lohichnykh khyb |
| [`modular-diataxis-and-iso24495-migration-runbook.md`](modular-diataxis-and-iso24495-migration-runbook.md) | Mihratsiya zastariloyi chy byurokratychnoyi dokumentatsiyi na modulnu model Diátaxis × DITA 2.0 × ISO 24495 | `docs_runbook`, `rfc_adr_memo`, `legal_forensic_brief` (`edit`, `write`) | `tqr_eloquence_check_freshness`, `ASD-STE100` gate, `target_linter.py`, `okf_ccm_lint.py` |
| [`flagship-oss-monograph-and-veridical-visuals-runbook.md`](flagship-oss-monograph-and-veridical-visuals-runbook.md) | Pidhotovka odnotemnykh flagship-monohrafiy OSS (`1,750–2,600` sliv, `4–5` skhem) ta render `PyMuPDF + Pillow` | `article`, `pop_science_article` (`write`, `edit`, `review`) | `tqr eloquence audit --target article --file`, `rostra review-team`, `orthography --profile academic`, `ready_publish_pipeline.py` |

---

## Zv'yazok iz susidnimy pidsystemamy `domain:eloquence`

- **Pleybuky stratehichnoho vyboru:** `domains/eloquence/playbooks/README.md`
- **Konveyery (Workflows):** `domains/eloquence/workflows/README.md`
- **Povne normatyvne pravylo v3.5.0:** `domains/eloquence/ccm/rules_full/eloquence-governance-full.md`
- **L3 standarty v3.5.0:** `domains/eloquence/ccm/standards/README.md`

---

## Koly NE zastosovuvaty

Ne zapuskayte ranbuky lyudskoho redahuvannya dlya mashynnykh formativ (`.quipu`, `.qloom`, `.convergence_engine`, `JSON-RPC`, binarnykh damiv) abo dlya odnoryadkovykh vypravlen drukarskykh pomylok.
