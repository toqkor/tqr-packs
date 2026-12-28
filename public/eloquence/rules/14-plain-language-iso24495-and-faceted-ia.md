---
type: Rule
title: "RB-14: Yasna mova (ISO 24495-1/2), kohnityvna dostupnist i fasetna informatsiyna arkhitektura (Plain Language ISO 24495 & Faceted IA)"
description: "12 operatsiynykh pravyl (ELQ-R157..ELQ-R168) dlya suchasnoyi yasnoyi komunikatsiyi ta informatsiynoyi arkhitektury: 4 pryntsypy ISO 24495-1:2023, yurydychna yasnist ISO 24495-2:2025, kohnityvna dostupnist WCAG 2.2, modulna typizatsiya DITA 2.0 x Diataxis, 7-fasetni metadani ta EditionAndFreshnessGuard."
tags: [eloquence, rules, iso-24495, plain-language, legal-clarity, wcag-2-2, dita, faceted-ia, rb-14]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-15T10:55:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: rules
x-tqr-version: "2027.01.03"
---

# RB-14: Yasna mova (ISO 24495-1/2), kohnityvna dostupnist i fasetna informatsiyna arkhitektura

**Spine:** Chytach maye znayty potribne za sekundy, zrozumity z pershoho prochytannya y bezpomylkovo vykonaty diyu (ISO 24495-1:2023 i ISO 24495-2:2025), a kozhen dokument u korpusi maye buty modulno typizovanym (Diátaxis × DITA 2.0), rozmichenym za 7 fasetamy ta zakhyshchenym pravylom priorytetu chynnykh redaktsiy (`EditionAndFreshnessGuard`).

**Pidporyadkovana navychka (`subordinate_skill`):** `eloquence-academic-editorial` (`CAT-09`, `CAT-15`)

---

## Zvedena tablytsya pravyl (ELQ-R157..ELQ-R168)

| ID | Nazva | Aksioma | Antypatern | Perevirka |
| :--- | :--- | :--- | :--- | :--- |
| `ELQ-R157` | ISO 24495-1 Pryntsyp 1: Relevantnist i holovnyy vysnovok na pershomu ekrani | Readers get what they need: place core obligation, answer, or impact above the fold before institutional background. | Burying a filing deadline or critical warning inside paragraph 7 after agency history. | `bluf_opening` (`critical`) |
| `ELQ-R158` | ISO 24495-1 Pryntsyp 2: Informatyvni zaholovky-oriyentyry dlya shvydkoho poshuku | Readers find what they need quickly through descriptive, task- or issue-oriented headings and scannable layout. | Labeling sections 'General Provisions', 'Miscellaneous', and 'Additional Information'. | `informative_headings_check` (`high`) |
| `ELQ-R159` | ISO 24495-1 Pryntsyp 3: Zrozumila mova i poyasnennya terminiv pry pershomu vzhyvanni | Readers understand on first reading when active verbs replace nominalizations and mandatory technical or legal terms are glossed immediately. | Dropping undefined acronyms or statutory jargon into a client or public notice. | `plain_language_clarity_check` (`high`) |
| `ELQ-R160` | ISO 24495-1 Pryntsyp 4: Prydatnist do diyi — khto, shcho, do koly i kudy | Readers can act without guesswork only when actor, required step, exact deadline, and submission channel are stated explicitly. | Writing 'Appropriate documentation must be submitted timely' with no owner, date, or address. | `actionable_usability_check` (`high`) |
| `ELQ-R161` | ISO 24495-2:2025: Yurydychna yasnist bez vtraty normatyvnoyi tochnosti | Plain legal communication preserves binding rights, duties, thresholds, and statutory terms of art verbatim while removing syntactic fog. | Paraphrasing a statutory definition casually so that legal scope or liability shifts silently. | `semantic_preservation_check` (`critical`) |
| `ELQ-R162` | ISO 24495-2:2025: Dekompozytsiya skladnykh umov («yakshcho / za vynyatkom») u spysky | Multi-condition clauses ('if A and B, unless C, except D') must be broken into visually indented condition lists to prevent misreading. | Packing four nested exceptions into a single 70-word legal sentence. | `conditional_clause_decomp` (`high`) |
| `ELQ-R163` | ISO 24495-2:2025: Usunennya arkhayichnykh pleonastychnykh dubletiv i kantselyaryzmiv | Archaic doublets ('null and void', 'cease and desist', 'maye mistse fakt porushennya') inflate cognitive load without adding legal force. | Keeping 'heretofore, aforementioned, hereby undertakes the execution of' in modern notices. | `legalese_doublet_guard` (`medium`) |
| `ELQ-R164` | WCAG 2.2 Kohnityvna dostupnist: rytm abzatsiv, spysky i tablytsi | Cognitive accessibility requires short focused paragraphs (<=4 lines on screen), clear visual hierarchy, and explicit table headers. | Publishing unbroken 25-line walls of prose for operational or public-facing guidance. | `cognitive_scan_layout_check` (`medium`) |
| `ELQ-R165` | Modulna typizatsiya DITA 2.0 × Diátaxis (`concept` / `task` / `reference` / `troubleshooting`) | Each standalone knowledge unit serves one modular topic type so humans and retrieval pipelines reuse it without quadrant bleed. | Mixing troubleshooting error codes, concept history, and install steps in one untyped blob. | `diataxis_quadrant_check` (`high`) |
| `ELQ-R166` | Mikrorytorychnyy `<shortdesc>` (1–2 rechennya dlya lyudyny y RAG) | Every modular document opens with a crisp 1–2 sentence spine/shortdesc stating scope and value for rapid triage and RAG snippet accuracy. | Starting a reference doc with a vague heading and jumping straight into unframed bullet lists. | `shortdesc_spine_check` (`medium`) |
| `ELQ-R167` | 7-fasetna poliiyerarkhichna klasyfikatsiya korpusu ta metadanykh OKF | Tagging corpus documents across 7 orthogonal facets (collection, category, domain, canon, surface, freshness, language) beats brittle single-folder trees. | Dumping hundreds of books into a flat directory with no domain, canon, or freshness tags. | `faceted_metadata_check` (`medium`) |
| `ELQ-R168` | Priorytet chynnykh redaktsiy (`EditionAndFreshnessGuard`: orthography 2026, ISO 24495) | Active normative standards (Ukrainian orthography 2026, ISO 24495-1/2, ASD-STE100 Issue 9) always supersede pre-2019/withdrawn guides, which must be tagged `historical_reference`. | Citing 1993 Ukrainian spelling rules or withdrawn pre-ISO guides as current binding norms. | `edition_freshness_guard` (`critical`) |

---

---

## Deep Reference

See the unabridged specification in [14-plain-language-iso24495-and-faceted-ia-deep-reference.md](../references/rules/14-plain-language-iso24495-and-faceted-ia-deep-reference.md).
