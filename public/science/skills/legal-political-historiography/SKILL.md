---
type: Skill
name: legal-political-historiography
title: "Legal Political Historiography"
description: "Conduct source-critical historiography, factoid prosopography, archival provenance verification, calendar conversion, and statutory tempus-regit-actum / lex-posterior / lex-specialis legal analysis. Do NOT trigger when: the task is modern software engineering, clinical psychometr"
status: draft
tags: [tqr, skill, science]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Legal & Political Historiography

Operationalizes `prosopography_historiography_and_legal_analysis.md`, `SRB-05` (`SCI-R081..R100`), and `SRB-07` (`SCI-R121..R140`).

## Do NOT trigger when:

- The task is empirical clinical/psychometric study design -> `cognitive-behavioral-psychology`.
- The task is domain orthography or terminology linting only -> `domain-philology-lexicography`.
- The task is domain portal publication or MediaWiki formatting -> `domain-publish`.

## TQR Concept Contract

```yaml
routing:
  when:
    - "Archival provenance verification (fond, inventory, case, folio) and Rankean/Blochian source criticism"
    - "Factoid prosopography (CIDOC-CRM, TEI P5, IIIF 3.0) and ego-document triangulation"
    - "Julian/Gregorian calendar shift conversion (+12d 19th c., +13d 20th c.)"
    - "Statutory validity, tempus regit actum, lex posterior, lex specialis, Akoma Ntoso"
  reads:
    - ../../methodologies/prosopography_historiography_and_legal_analysis.md
    - ../../methodologies/agent_instructions_science.md
    - ../../rules/05-historiography-and-ego-documents.md
    - ../../rules/07-prosopography-law-and-terminology.md
  never_load:
    - ../../../domain/
  tools:
    - "tqr enterprise science-library --search <query>"
    - "tqr enterprise science-library --check-edition <norm>"
    - "tqr_science_library_search"
  artifact: "Archival/statutory verification ledger + calendar/collision audit + Verify -> receipt"
  eval_cases: [hist-law-gp-01, hist-law-gp-02]
```

## Workflow

1. **External & Internal Source Criticism:**
   - Record exact archival coordinates (`archive / fond / inventory / case / folio`) or official gazette URI.
   - Separate primary witness testimony from retrospective memoirs/ego-documents and secondary historiography; triangulate before asserting biographical or political facts.
2. **Calendar & Chronology Normalization:**
   - Convert Old Style (Julian) to New Style (Gregorian) dates explicitly (`+12` days for 1800-1900, `+13` days for 1900-1918) and annotate dual-dated transitions.
3. **Statutory & Collision Analysis (`tempus regit actum`):**
   - Verify promulgation, entry into force, amendment history, and repeal status for the exact event date.
   - Resolve normative collisions explicitly via *lex superior*, *lex posterior*, and *lex specialis*; quarantine repealed norms from active legal claims.
4. **Abstention & Binding-Advice Boundary:**
   - Mark unverified archival attributions `UNVERIFIED`; never fabricate folio numbers or issue binding legal counsel (`WAITING_HUMAN`).

## Output Block

```text
SDD check -> BSSN | 4-Layer SDD
Diagnose -> archival coordinate / calendar / statutory collision
Why -> provenance or temporal validity gap
Verify -> primary source coordinates + edition/gazette check
Lesson -> What & Why / How / stale_after
```
