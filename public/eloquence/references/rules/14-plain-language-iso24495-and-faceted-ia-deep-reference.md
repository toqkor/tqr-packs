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

## Detalni spetsyfikatsiyi pravyl

### ELQ-R157 — ISO 24495-1 Pryntsyp 1: Relevantnist i holovnyy vysnovok na pershomu ekrani
**English Title:** ISO 24495-1 Principle 1: Put Reader-Relevant Answer and Impact First  
**Slug:** `iso24495_relevance_first` | **Severity:** `critical` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `executive_brief`, `legal_forensic_brief`, `email`, `website`, `docs_runbook`  
**Intents:** `inform_explain`, `instruct_guide`, `persuade_decide`  
**Deterministychna perevirka:** `bluf_opening`

- **Aksioma:** Readers get what they need: place core obligation, answer, or impact above the fold before institutional background.
- **Pershodzherela:** ISO 24495-1:2023 (*Plain language — Part 1: Governing principles and guidelines*); Digital.gov Plain Language Guidelines.
- **Antypatern:** Burying a filing deadline or critical warning inside paragraph 7 after agency history.
- **Praktychne zastosuvannya:** Draft the 1–2 sentence core takeaway/action first and place institutional context underneath.
- **Koly NE zastosovuvaty:** Narrative suspense stories (`speech`, literary essays).

### ELQ-R158 — ISO 24495-1 Pryntsyp 2: Informatyvni zaholovky-oriyentyry dlya shvydkoho poshuku
**English Title:** ISO 24495-1 Principle 2: Use Informative Task- or Issue-Oriented Headings  
**Slug:** `iso24495_findable_task_headings` | **Severity:** `high` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `legal_forensic_brief`, `executive_brief`, `docs_runbook`, `website`, `rfc_adr_memo`  
**Intents:** `inform_explain`, `instruct_guide`, `persuade_decide`  
**Deterministychna perevirka:** `informative_headings_check`

- **Aksioma:** Readers find what they need quickly through descriptive, task- or issue-oriented headings and scannable layout.
- **Pershodzherela:** ISO 24495-1:2023 Principle 2 (Findable); OASIS DITA 2.0.
- **Antypatern:** Labeling sections 'General Provisions', 'Miscellaneous', and 'Additional Information'.
- **Praktychne zastosuvannya:** Rewrite every heading as a concrete question, issue, or action so the table of contents reads like an executive summary.
- **Koly NE zastosovuvaty:** Fixed canonical encyclopedia headings mandated by house style.

### ELQ-R159 — ISO 24495-1 Pryntsyp 3: Zrozumila mova i poyasnennya terminiv pry pershomu vzhyvanni
**English Title:** ISO 24495-1 Principle 3: Define Mandatory Technical or Legal Terms on First Use  
**Slug:** `iso24495_understandable_plain_terms` | **Severity:** `high` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `legal_forensic_brief`, `executive_brief`, `website`, `article`, `docs_runbook`  
**Intents:** `inform_explain`, `instruct_guide`  
**Deterministychna perevirka:** `plain_language_clarity_check`

- **Aksioma:** Readers understand on first reading when active verbs replace nominalizations and mandatory technical or legal terms are glossed immediately.
- **Pershodzherela:** ISO 24495-1:2023 Principle 3 (Understandable); Joseph Williams *Style*.
- **Antypatern:** Dropping undefined acronyms or statutory jargon into a client or public notice.
- **Praktychne zastosuvannya:** Keep required terms of art verbatim, add a 5–12 word parenthetical gloss on first use, and convert nominalizations to active verbs.
- **Koly NE zastosovuvaty:** Internal shorthand between peers who share an explicit glossary (`slack_messengers`).

### ELQ-R160 — ISO 24495-1 Pryntsyp 4: Prydatnist do diyi — khto, shcho, do koly i kudy
**English Title:** ISO 24495-1 Principle 4: Specify Actor, Required Action, Deadline, and Channel  
**Slug:** `iso24495_usable_action_deadline` | **Severity:** `high` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `legal_forensic_brief`, `executive_brief`, `email`, `docs_runbook`  
**Intents:** `instruct_guide`, `persuade_decide`, `negotiate_align`  
**Deterministychna perevirka:** `actionable_usability_check`

- **Aksioma:** Readers can act without guesswork only when actor, required step, exact deadline, and submission channel are stated explicitly.
- **Pershodzherela:** ISO 24495-1:2023 Principle 4 (Usable).
- **Antypatern:** Writing 'Appropriate documentation must be submitted timely' with no owner, date, or address.
- **Praktychne zastosuvannya:** Audit every operational or legal instruction against the 4-slot tuple `(Who, What, By When, Where)`.
- **Koly NE zastosovuvaty:** Pure historical or descriptive encyclopedia entries.

### ELQ-R161 — ISO 24495-2:2025: Yurydychna yasnist bez vtraty normatyvnoyi tochnosti
**English Title:** ISO 24495-2:2025: Plain Legal Clarity Without Diluting Statutory Precision  
**Slug:** `iso24495_2_legal_precision_parity` | **Severity:** `critical` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `legal_forensic_brief`, `executive_brief`  
**Intents:** `defend_rebut`, `inform_explain`, `negotiate_align`  
**Deterministychna perevirka:** `semantic_preservation_check`

- **Aksioma:** Plain legal communication preserves binding rights, duties, thresholds, and statutory terms of art verbatim while removing syntactic fog.
- **Pershodzherela:** ISO 24495-2:2025 (*Plain language — Part 2: Legal communication*).
- **Antypatern:** Paraphrasing a statutory definition casually so that legal scope or liability shifts silently.
- **Praktychne zastosuvannya:** Run `tqr eloquence preserve` on every plain-language legal rewrite to verify 100% retention of dates, amounts, negations, and exceptions.
- **Koly NE zastosovuvaty:** Informal personal messages (`personal_note`).

### ELQ-R162 — ISO 24495-2:2025: Dekompozytsiya skladnykh umov («yakshcho / za vynyatkom») u spysky
**English Title:** Decompose Multi-Condition Legal Clauses (If/Unless/Except) into Structured Lists  
**Slug:** `iso24495_2_conditional_list_decomp` | **Severity:** `high` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `legal_forensic_brief`, `rfc_adr_memo`, `docs_runbook`  
**Intents:** `instruct_guide`, `defend_rebut`, `inform_explain`  
**Deterministychna perevirka:** `conditional_clause_decomp`

- **Aksioma:** Multi-condition clauses ('if A and B, unless C, except D') must be broken into visually indented condition lists to prevent misreading.
- **Pershodzherela:** ISO 24495-2:2025; Federal Plain Language Guidelines.
- **Antypatern:** Packing four nested exceptions into a single 70-word legal sentence.
- **Praktychne zastosuvannya:** Extract `AND`/`OR` branches into numbered bullets and place `EXCEPT`/`UNLESS` exceptions in an explicit bolded block.
- **Koly NE zastosovuvaty:** Verbatim quoted statutory clauses inside quotation marks.

### ELQ-R163 — ISO 24495-2:2025: Usunennya arkhayichnykh pleonastychnykh dubletiv i kantselyaryzmiv
**English Title:** Replace Archaic Legal Doublets and Bureaucratic Fillers with Direct Verbs  
**Slug:** `iso24495_2_ban_archaic_doublets` | **Severity:** `medium` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `legal_forensic_brief`, `executive_brief`, `email`, `rfc_adr_memo`  
**Intents:** `inform_explain`, `defend_rebut`, `persuade_decide`  
**Deterministychna perevirka:** `legalese_doublet_guard`

- **Aksioma:** Archaic doublets ('null and void', 'cease and desist', 'maye mistse fakt porushennya') inflate cognitive load without adding legal force.
- **Pershodzherela:** ISO 24495-2:2025; Olena Kurylo / Ukrainian Anti-Kantselearyt (`RB-09`).
- **Antypatern:** Keeping 'heretofore, aforementioned, hereby undertakes the execution of' in modern notices.
- **Praktychne zastosuvannya:** Replace each redundant doublet with its single precise modern verb or noun when no distinct statutory meaning exists.
- **Koly NE zastosovuvaty:** Statutory terms where both words carry separate judicially settled meanings in the governing jurisdiction.

### ELQ-R164 — WCAG 2.2 Kohnityvna dostupnist: rytm abzatsiv, spysky i tablytsi
**English Title:** Enforce WCAG 2.2 Cognitive Readability via Short Paragraphs and Scannable Structure  
**Slug:** `wcag22_cognitive_accessibility_scan` | **Severity:** `medium` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `website`, `docs_runbook`, `github_readme`, `executive_brief`, `legal_forensic_brief`  
**Intents:** `inform_explain`, `instruct_guide`  
**Deterministychna perevirka:** `cognitive_scan_layout_check`

- **Aksioma:** Cognitive accessibility requires short focused paragraphs (<=4 lines on screen), clear visual hierarchy, and explicit table headers.
- **Pershodzherela:** W3C WCAG 2.2 (https://www.w3.org/TR/WCAG22/); EN 301 549.
- **Antypatern:** Publishing unbroken 25-line walls of prose for operational or public-facing guidance.
- **Praktychne zastosuvannya:** Split long explanations into 1-idea paragraphs, convert 3+ parallel comparisons into Markdown tables, bold lead-in terms, enforce dual-theme `>= 4.5:1` / `>= 3.0:1` WCAG luminance contrast (semantic CSS variables + `color-mix()` + explicit `background-color` fallback under gradients), and provide Full-Page/Compact progressive disclosure on interactive web/OS surfaces.
- **Koly NE zastosovuvaty:** Print literary monographs (`book`) governed by editorial book typography.

### ELQ-R165 — Modulna typizatsiya DITA 2.0 × Diátaxis (`concept` / `task` / `reference` / `troubleshooting`)
**English Title:** Isolate Single-Purpose Modular Topics (Concept, Task, Reference, Troubleshooting)  
**Slug:** `dita_modular_topic_typing` | **Severity:** `high` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `docs_runbook`, `github_readme`, `rfc_adr_memo`, `website`  
**Intents:** `instruct_guide`, `inform_explain`  
**Deterministychna perevirka:** `diataxis_quadrant_check`

- **Aksioma:** Each standalone knowledge unit serves one modular topic type so humans and retrieval pipelines reuse it without quadrant bleed.
- **Pershodzherela:** OASIS DITA 2.0; Diátaxis Compass (https://diataxis.fr/compass/).
- **Antypatern:** Mixing troubleshooting error codes, concept history, and install steps in one untyped blob.
- **Praktychne zastosuvannya:** Declare the document's single topic type in OKF frontmatter (`Standard`, `Reference`, `Runbook`, `Rule`) and cross-link sibling types instead of inlining them.
- **Koly NE zastosovuvaty:** Integrated long-form essays or keynote scripts.

### ELQ-R166 — Mikrorytorychnyy `<shortdesc>` (1–2 rechennya dlya lyudyny y RAG)
**English Title:** Open Every Modular Document with a Self-Contained Micro-Rhetorical Summary  
**Slug:** `dita_micro_rhetorical_shortdesc` | **Severity:** `medium` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `docs_runbook`, `rfc_adr_memo`, `github_readme`, `research`, `executive_brief`  
**Intents:** `inform_explain`, `instruct_guide`, `synthesise_research`  
**Deterministychna perevirka:** `shortdesc_spine_check`

- **Aksioma:** Every modular document opens with a crisp 1–2 sentence spine/shortdesc stating scope and value for rapid triage and RAG snippet accuracy.
- **Pershodzherela:** OASIS DITA 2.0 `<shortdesc>` specification; TQR CCM L1/L2 spine law.
- **Antypatern:** Starting a reference doc with a vague heading and jumping straight into unframed bullet lists.
- **Praktychne zastosuvannya:** Place a `**Spine:**` sentence directly beneath the H1 heading answering what the doc governs and why it matters.
- **Koly NE zastosovuvaty:** Casual chat pings (`slack_messengers`) or personal notes.

### ELQ-R167 — 7-fasetna poliiyerarkhichna klasyfikatsiya korpusu ta metadanykh OKF
**English Title:** Tag Corpus Assets Across 7 Orthogonal Facets for Deterministic FTS5 Retrieval  
**Slug:** `seven_facet_polyhierarchical_metadata` | **Severity:** `medium` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `research`, `docs_runbook`, `encyclopedic_article`  
**Intents:** `synthesise_research`, `inform_explain`  
**Deterministychna perevirka:** `faceted_metadata_check`

- **Aksioma:** Tagging corpus documents across 7 orthogonal facets (collection, category, domain, canon, surface, freshness, language) beats brittle single-folder trees.
- **Pershodzherela:** TQR Eloquence v3.5.0 Faceted IA; Ranganathan Colon Classification lineage.
- **Antypatern:** Dumping hundreds of books into a flat directory with no domain, canon, or freshness tags.
- **Praktychne zastosuvannya:** Populate all 7 facets in `eloquence_library_fts.db` / `ELOQUENCE_LIBRARY_INDEX.json` and filter via `eloquence_knowledge_engine.py search-library`.
- **Koly NE zastosovuvaty:** Ephemeral scratch drafts not retained in the corpus.

### ELQ-R168 — Priorytet chynnykh redaktsiy (`EditionAndFreshnessGuard`: orthography 2026, ISO 24495)
**English Title:** Enforce Active-Edition Precedence and Flag Superseded Historical Rules Explicitly  
**Slug:** `edition_and_freshness_precedence_guard` | **Severity:** `critical` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `legal_forensic_brief`, `encyclopedic_article`, `research`, `docs_runbook`, `article`  
**Intents:** `inform_explain`, `review_critique`, `synthesise_research`  
**Deterministychna perevirka:** `edition_freshness_guard`

- **Aksioma:** Active normative standards (Ukrainian orthography 2026, ISO 24495-1/2, ASD-STE100 Issue 9) always supersede pre-2019/withdrawn guides, which must be tagged `historical_reference`.
- **Pershodzherela:** TQR `EditionAndFreshnessGuard`; Ukrainian Orthography 2026 (`§§ 1–168`); ISO 24495-1:2023 & ISO 24495-2:2025.
- **Antypatern:** Citing 1993 Ukrainian spelling rules or withdrawn pre-ISO guides as current binding norms.
- **Praktychne zastosuvannya:** Exclude `historical_reference` entries by default in `search-library` unless `--include-historical` is explicitly passed for diachronic study.
- **Koly NE zastosovuvaty:** Historical paleography or diplomatic text editions explicitly analyzing pre-2019 manuscripts (Reiser).

---

## When NOT to Use

Ne zastosovuyte sproshchennya ISO 24495-1/2 do doslivnykh zakonodavchykh tsytat u lapkakh, notarialnykh dodatkiv abo mashynno-oriyentovanykh wire-formativ (`.quipu`, `.qloom`, `.convergence_engine`, JSON-RPC, SQL DDL).

## References

- [`README.md`](README.md) — Reyestr 14 knyh pravyl (`ELQ-R001..R168`).
- [`../targets/legal_forensic_brief/README.md`](../targets/legal_forensic_brief/README.md) — Poverkhnya `legal_forensic_brief` iz ISO 24495-2:2025.
- [`../practices_and_examples/EX-11-iso24495-plain-legal-rewrite.md`](../practices_and_examples/EX-11-iso24495-plain-legal-rewrite.md) — Pratsyuyuchyy pryklad yurydychnoho perepysuvannya.
- ISO 24495-1:2023: https://www.iso.org/standard/78907.html
- ISO 24495-2:2025: https://www.iso.org/standard/85478.html
- W3C WCAG 2.2: https://www.w3.org/TR/WCAG22/
