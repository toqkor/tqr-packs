---
type: Rule
trigger: "On any prosopographical, legal-normative, or Ukrainian/scientific terminology task"
description: "SRB-07: 20 rules (SCI-R121..SCI-R140) governing prosopography, statutory freshness, conflict of laws, DSTU 3966, ISO 24495-1, and orthography 2026."
tags: [science, rules, prosopography, legal, terminology, dstu3966, orthography]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:15:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: rules
x-tqr-version: "2027.01.03"
---

# SRB-07: Prosopography, Legal & Terminology Hygiene (`SCI-R121..SCI-R140`)

- `SCI-R121`: Disambiguate homonyms in prosopography using patronymics, dates, offices, and kin ties.
- `SCI-R122`: Normalize variant surname spellings while preserving attested source forms in brackets.
- `SCI-R123`: Separate confirmed biographical events from probabilistic prosopographical linkage.
- `SCI-R124`: Verify legal norm promulgation, effective date, and repeal status via official gazettes (`zakon.rada.gov.ua`, `EUR-Lex`).
- `SCI-R125`: Apply *tempus regit actum*: evaluate past acts under the law in force at the time of the act.
- `SCI-R126`: Resolve norm collisions explicitly via *lex superior*, *lex posterior*, and *lex specialis*.
- `SCI-R127`: Distinguish binding *ratio decidendi* from non-binding *obiter dicta* in court judgments.
- `SCI-R128`: Never cite repealed or suspended statutory clauses as currently binding law.
- `SCI-R129`: Flag jurisdictional boundaries (`UA`, `EU`, `US`, `ECHR`) before analogizing legal doctrines.
- `SCI-R130`: Distinguish binding legal norms from soft-law guidelines, explanatory notes, and doctrine.
- `SCI-R131`: Enforce `DSTU 3966:2009` in Ukrainian scientific prose (active deverbal nouns, process vs. result).
- `SCI-R132`: Enforce `DSTU 8302:2015` for Ukrainian bibliographic descriptions.
- `SCI-R133`: Enforce `ISO 24495-1:2023` plain-language principles (findable, understandable, usable) for public summaries.
- `SCI-R134`: Pass Ukrainian scientific and router texts through `tqr orthography check --profile strict-2026` (`0` diagnostics).
- `SCI-R135`: Use ONLY typographic apostrophe `’` (`U+2019`) in Ukrainian words; ban ASCII `'`.
- `SCI-R136`: Backtick hyphenated foreign/standard codes (`` `DSM-5-TR` ``, `` `ICD-11` ``, `` `ISO 24495-1` ``) in Ukrainian markdown.
- `SCI-R137`: Verify `ScientificEditionAndFreshnessGuard` on all standards, classifications, and statutes before sealing.
- `SCI-R138`: Preserve exact legal and scientific term definitions; never substitute colloquial synonyms.
- `SCI-R139`: Route verified facts to `domain:eloquence` for human prose polish without altering numbers or legal citations.
- `SCI-R140`: Abstain from binding legal advice; present normative analysis with explicit statutory anchors.
