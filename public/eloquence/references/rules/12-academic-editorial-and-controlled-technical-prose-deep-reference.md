---
type: Rule
title: "RB-12: Akademichne redahuvannya, dvotrekova faktolohiya i kontekstnyy ASD-STE100 (Academic Editorial Rigor, Two-Track Fidelity & Context-Gated STE-100)"
description: "12 operatsiynykh pravyl (ELQ-R133..ELQ-R144) dlya naukovoho ta tekhnichnoho pysma: rozmezhuvannya sposterezhenoho y vyvedenoho, nulova halyutsynatsiya tsytat, NPOV, kontekstnyy shlyuz ASD-STE100, Diátaxis, 4 rezhymy redahuvannya ta nedotorkannist machine-wire."
tags: [eloquence, rules, academic-editorial, asd-ste100, diataxis, two-track, npov, rb-12]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
stale_after: "2027-05-30"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# RB-12: Akademichne redahuvannya, dvotrekova faktolohiya i kontekstnyy ASD-STE100

**Spine:** Sposterezheni fakty y vyvedeni interpretatsiyi ne zmishuyutsya; kozhne tsytuvannya vidpovidaye pershodzherelu bez halyutsynatsiy; ASD-STE100 vmykayetsya lyshe dlya anhliyskykh tekhnichnykh instruktsiy (`resolve_ste100_policy()`), a mashynni formaty (`wire_boundary_gate`) nikoly ne pidlyahayut rytorychnomu perepysuvannyu.

**Pidporyadkovana navychka (`subordinate_skill`):** `eloquence-academic-editorial` (`CAT-09`, `CAT-12`)

---

## Zvedena tablytsya pravyl (ELQ-R133..ELQ-R144)

| ID | Nazva | Aksioma | Antypatern | Perevirka |
| :--- | :--- | :--- | :--- | :--- |
| `ELQ-R133` | Dvotrekovyy kontrakt: rozmezhuvannya sposterezhenoho y vyvedenoho | Never present extrapolated hypotheses as directly observed measurements. | Writing 'The benchmark proves universal superiority' from a single synthetic microtest. | `evidence_mechanism_takeaway` (`critical`) |
| `ELQ-R134` | Tochna vidpovidnist kozhnoho tverdzhennya pershodzherelu (Zero Hallucination) | Never extrapolate unprinted numbers, broaden a paper's scope, or invent citations. | Attaching a real DOI to a claim the paper never tested. | `citation_evidence_guard` (`critical`) |
| `ELQ-R135` | Kompensatsiya pafosu faktom (NPOV Hype-to-Fact) | Words like 'outstanding', 'legendary', or 'groundbreaking' violate neutral point of view unless attributed or replaced with facts. | Writing 'A groundbreaking landmark study' instead of 'A 2019 RCT (n=1,240) reporting...' | `significance_inflation` (`critical`) |
| `ELQ-R136` | Kontekstnyy shlyuz ASD-STE100: lyshe dlya anhliyskykh tekhnichnykh instruktsiy i spetsyfikatsiy | Controlled Technical English maximizes 3 a.m. runbook clarity (<=20w procedural, <=25w descriptive) but destroys burstiness in speeches, stories, and non-English prose. | Running STE-100 sentence caps on a Ukrainian essay or a keynote speech. | `ste100_context_gate` (`critical`) |
| `ELQ-R137` | ASD-STE100: odna instruktsiya na odne nakazove rechennya | Combining conditions, actions, and explanations in one 35-word procedural step causes operator errors. | Writing 'Before restarting the daemon, make sure to back up config and check port 8080 if not busy.' | `ste100_compliance` (`high`) |
| `ELQ-R138` | ASD-STE100: odne slovo — odne znachennya, zatverdzheni prosti diyeslova | Replace 'utilize', 'commence', 'terminate', 'verify/ascertain' with 'use', 'start', 'stop', 'check'. | Using 4 different verbs ('leverage', 'employ', 'utilize', 'apply') for the same action in one runbook. | `ste100_compliance` (`high`) |
| `ELQ-R139` | ASD-STE100: zaborona skupchennya > 3 imennykiv pospil | Chains like 'database connection pool timeout threshold setting' force syntactic backtracking. | Stacking 5+ technical nouns without prepositions. | `ste100_noun_cluster_check` (`medium`) |
| `ELQ-R140` | Chystota kvadranta Diátaxis (Tutorial / How-To / Reference / Explanation) | Mixing step-by-step recipes, architectural philosophy, and exhaustive API tables in one file confuses readers. | Burying quickstart commands inside a 3,000-word philosophical essay. | `diataxis_quadrant_check` (`medium`) |
| `ELQ-R141` | Rozmezhuvannya rezhymiv: write / edit / proofread / review | Proofreading fixes orthography/euphony with minimal diff; editing improves structure; reviewing diagnoses defects without hijacking voice. | Rewriting an author's entire personal voice when asked only to proofread typos. | `task_mode_discipline` (`high`) |
| `ELQ-R142` | Matrytsya pravok (Audit Diff Matrix) dlya prozoroho redahuvannya | Showing exact before/after diffs with rule citations lets authors learn and accept edits safely. | Returning a silently rewritten blob with no explanation of what changed. | `audit_diff_matrix_format` (`medium`) |
| `ELQ-R143` | Kanon pershodzherel do 2022 roku proty vtorynnoho AI-vidlunnya | Training on post-2022 AI-contaminated text causes model collapse; anchor imitation in verified pre-2022 masters. | Modeling prose cadence on generic LLM blog posts. | `pre2022_canon_check` (`medium`) |
| `ELQ-R144` | Nedotorkannist mashynno-oriyentovanykh formativ (.quipu, .qloom, .convergence_engine, JSON-RPC) | Prose cadence, metaphor, or euphony rules must exit immediately on machine wire, schemas, SQL, and raw telemetry. | Rewriting JSON keys or `.qloom` wire lines to 'sound more natural.' | `wire_boundary_guard` (`critical`) |

---

## Detalni spetsyfikatsiyi pravyl

### ELQ-R133 — Dvotrekovyy kontrakt: rozmezhuvannya sposterezhenoho y vyvedenoho
**English Title:** Separate Observed Facts from Inferred Interpretations Explicitly  
**Slug:** `two_track_observed_vs_inferred` | **Severity:** `critical` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `research`, `rfc_adr_memo`, `article`, `ai_chat_response`  
**Intents:** `synthesise_research`, `inform_explain`, `review_critique`  
**Deterministychna perevirka:** `evidence_mechanism_takeaway`

- **Aksioma:** Never present extrapolated hypotheses as directly observed measurements.
- **Pershodzherela:** Domain Eloquence Editing Standard; `AIScientists/academic-humanizer` (AI-SKILLS).
- **Antypatern:** Writing 'The benchmark proves universal superiority' from a single synthetic microtest.
- **Praktychne zastosuvannya:** Label scope, sample size, and explicit inferences separately from raw observations.
- **Koly NE zastosovuvaty:** Fictional storytelling.

### ELQ-R134 — Tochna vidpovidnist kozhnoho tverdzhennya pershodzherelu (Zero Hallucination)
**English Title:** Verify Every Citation Supports the Exact Claim Attached to It  
**Slug:** `citation_claim_strict_alignment` | **Severity:** `critical` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `research`, `article`, `legal_forensic_brief`  
**Intents:** `synthesise_research`, `defend_rebut`  
**Deterministychna perevirka:** `citation_evidence_guard`

- **Aksioma:** Never extrapolate unprinted numbers, broaden a paper's scope, or invent citations.
- **Pershodzherela:** `neuromechanist/opencite` (AI-SKILLS); Domain Eloquence Editing.
- **Antypatern:** Attaching a real DOI to a claim the paper never tested.
- **Praktychne zastosuvannya:** Check exact scope and conditions of every cited source before publication.
- **Koly NE zastosovuvaty:** Unfootnoted personal reflections.

### ELQ-R135 — Kompensatsiya pafosu faktom (NPOV Hype-to-Fact)
**English Title:** Replace Evaluative Adjectives in Encyclopedia/Research Prose with Verified Facts  
**Slug:** `npov_hype_to_fact_compensation` | **Severity:** `critical` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `research`, `article`  
**Intents:** `synthesise_research`, `inform_explain`  
**Deterministychna perevirka:** `significance_inflation`

- **Aksioma:** Words like 'outstanding', 'legendary', or 'groundbreaking' violate neutral point of view unless attributed or replaced with facts.
- **Pershodzherela:** Wikipedia NPOV / editorial_corpus Editorial Guidelines (`editing/`); `duducoco/humanizer-academic-en`.
- **Antypatern:** Writing 'A groundbreaking landmark study' instead of 'A 2019 RCT (n=1,240) reporting...'
- **Praktychne zastosuvannya:** Delete evaluative adjectives and supply dates, counts, or awards.
- **Koly NE zastosovuvaty:** Personal celebratory tributes.

### ELQ-R136 — Kontekstnyy shlyuz ASD-STE100: lyshe dlya anhliyskykh tekhnichnykh instruktsiy i spetsyfikatsiy
**English Title:** Activate ASD-STE100 Strictly on English Technical/Operational Surfaces  
**Slug:** `ste100_context_gate_english_specs` | **Severity:** `critical` | **Languages:** `en`  
**Target Surfaces:** `docs_runbook`, `rfc_adr_memo`, `github_readme`  
**Intents:** `instruct_guide`, `inform_explain`  
**Deterministychna perevirka:** `ste100_context_gate`

- **Aksioma:** Controlled Technical English maximizes 3 a.m. runbook clarity (<=20w procedural, <=25w descriptive) but destroys burstiness in speeches, stories, and non-English prose.
- **Pershodzherela:** ASD-STE100 Issue 9; Domain Eloquence v3.2 Context Gate.
- **Antypatern:** Running STE-100 sentence caps on a Ukrainian essay or a keynote speech.
- **Praktychne zastosuvannya:** Let `resolve_ste100_policy()` activate STE-100 only on English technical runbooks/specs.
- **Koly NE zastosovuvaty:** Ukrainian/non-EN texts, speeches, books, stories, and warm personal notes.

### ELQ-R137 — ASD-STE100: odna instruktsiya na odne nakazove rechennya
**English Title:** Put Exactly One Actionable Instruction per Procedural Sentence (<= 20 Words)  
**Slug:** `ste100_one_instruction_per_sentence` | **Severity:** `high` | **Languages:** `en`  
**Target Surfaces:** `docs_runbook`, `github_readme`  
**Intents:** `instruct_guide`  
**Deterministychna perevirka:** `ste100_compliance`

- **Aksioma:** Combining conditions, actions, and explanations in one 35-word procedural step causes operator errors.
- **Pershodzherela:** ASD-STE100 Issue 9 Rule 5.1; M-11.
- **Antypatern:** Writing 'Before restarting the daemon, make sure to back up config and check port 8080 if not busy.'
- **Praktychne zastosuvannya:** Split into numbered imperative steps: '1. Back up config. 2. Check port 8080. 3. Restart the daemon.'
- **Koly NE zastosovuvaty:** Narrative essays and speeches.

### ELQ-R138 — ASD-STE100: odne slovo — odne znachennya, zatverdzheni prosti diyeslova
**English Title:** Use Approved Simple Verbs (Use, Start, Stop, Check) Over Ambiguous Synonyms  
**Slug:** `ste100_one_word_one_meaning` | **Severity:** `high` | **Languages:** `en`  
**Target Surfaces:** `docs_runbook`, `rfc_adr_memo`, `github_readme`  
**Intents:** `instruct_guide`, `inform_explain`  
**Deterministychna perevirka:** `ste100_compliance`

- **Aksioma:** Replace 'utilize', 'commence', 'terminate', 'verify/ascertain' with 'use', 'start', 'stop', 'check'.
- **Pershodzherela:** ASD-STE100 Issue 9 Dictionary.
- **Antypatern:** Using 4 different verbs ('leverage', 'employ', 'utilize', 'apply') for the same action in one runbook.
- **Praktychne zastosuvannya:** Standardize technical verbs via `audit_ste100()` and `polish_prose(replace_jargon=True)`.
- **Koly NE zastosovuvaty:** Creative prose valuing lexical richness.

### ELQ-R139 — ASD-STE100: zaborona skupchennya > 3 imennykiv pospil
**English Title:** Break Noun Clusters Longer Than Three Consecutive Nouns  
**Slug:** `ste100_no_stacked_noun_clusters` | **Severity:** `medium` | **Languages:** `en`  
**Target Surfaces:** `docs_runbook`, `rfc_adr_memo`, `research`  
**Intents:** `instruct_guide`, `inform_explain`  
**Deterministychna perevirka:** `ste100_noun_cluster_check`

- **Aksioma:** Chains like 'database connection pool timeout threshold setting' force syntactic backtracking.
- **Pershodzherela:** ASD-STE100 Issue 9 Rule 2.1.
- **Antypatern:** Stacking 5+ technical nouns without prepositions.
- **Praktychne zastosuvannya:** Rewrite as 'timeout threshold for the database connection pool.'
- **Koly NE zastosovuvaty:** Exact hyphenated API identifier names.

### ELQ-R140 — Chystota kvadranta Diátaxis (Tutorial / How-To / Reference / Explanation)
**English Title:** Keep Each Documentation Artifact Within One Diátaxis Quadrant  
**Slug:** `diataxis_single_quadrant_purity` | **Severity:** `medium` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `docs_runbook`, `github_readme`  
**Intents:** `instruct_guide`, `inform_explain`  
**Deterministychna perevirka:** `diataxis_quadrant_check`

- **Aksioma:** Mixing step-by-step recipes, architectural philosophy, and exhaustive API tables in one file confuses readers.
- **Pershodzherela:** Diátaxis Framework; Domain Eloquence Docs Runbook Rules.
- **Antypatern:** Burying quickstart commands inside a 3,000-word philosophical essay.
- **Praktychne zastosuvannya:** Separate Tutorials, How-To Runbooks, Reference tables, and Explanation essays.
- **Koly NE zastosovuvaty:** Comprehensive monograph chapters.

### ELQ-R141 — Rozmezhuvannya rezhymiv: write / edit / proofread / review
**English Title:** Isolate Task Modes: Proofread Never Rewrites Voice; Review Never Silently Edits  
**Slug:** `four_task_modes_isolation` | **Severity:** `high` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `article`, `book`, `research`, `email`, `docs_runbook`  
**Intents:** `review_critique`, `inform_explain`  
**Deterministychna perevirka:** `task_mode_discipline`

- **Aksioma:** Proofreading fixes orthography/euphony with minimal diff; editing improves structure; reviewing diagnoses defects without hijacking voice.
- **Pershodzherela:** Domain Eloquence Editing Module (`editing/`).
- **Antypatern:** Rewriting an author's entire personal voice when asked only to proofread typos.
- **Praktychne zastosuvannya:** Confirm the active `task_mode` before touching prose.
- **Koly NE zastosovuvaty:** Greenfield drafting from scratch.

### ELQ-R142 — Matrytsya pravok (Audit Diff Matrix) dlya prozoroho redahuvannya
**English Title:** Emit an Audit Diff Matrix (Original -> Revised -> Reason) for Editorial Tasks  
**Slug:** `audit_diff_matrix_for_edits` | **Severity:** `medium` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `article`, `research`, `rfc_adr_memo`  
**Intents:** `review_critique`  
**Deterministychna perevirka:** `audit_diff_matrix_format`

- **Aksioma:** Showing exact before/after diffs with rule citations lets authors learn and accept edits safely.
- **Pershodzherela:** Domain Eloquence Editorial Templates (`editing/`).
- **Antypatern:** Returning a silently rewritten blob with no explanation of what changed.
- **Praktychne zastosuvannya:** Pair edited deliverables with a compact Audit Diff Matrix when requested.
- **Koly NE zastosovuvaty:** Quick greenfield drafts.

### ELQ-R143 — Kanon pershodzherel do 2022 roku proty vtorynnoho AI-vidlunnya
**English Title:** Ground Style Exemplars in Pre-2022 Human Sources  
**Slug:** `pre_2022_canon_anchoring` | **Severity:** `medium` | **Languages:** `en`, `uk`, `ru`  
**Target Surfaces:** `article`, `book`, `speech`, `research`  
**Intents:** `inspire_storytell`, `inform_explain`, `synthesise_research`  
**Deterministychna perevirka:** `pre2022_canon_check`

- **Aksioma:** Training on post-2022 AI-contaminated text causes model collapse; anchor imitation in verified pre-2022 masters.
- **Pershodzherela:** Domain Eloquence Imitatio Law; Communication Science Corpus.
- **Antypatern:** Modeling prose cadence on generic LLM blog posts.
- **Praktychne zastosuvannya:** Consult `CAT-01..CAT-12` primary works and `EX-01..08` pre-2022 exemplars.
- **Koly NE zastosovuvaty:** Real-time breaking API version numbers.

### ELQ-R144 — Nedotorkannist mashynno-oriyentovanykh formativ (.quipu, .qloom, .convergence_engine, JSON-RPC)
**English Title:** Never Apply Rhetorical Rewriting to Machine-to-Machine Wire Formats  
**Slug:** `machine_wire_boundary_invariant` | **Severity:** `critical` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `ai_chat_response`, `docs_runbook`  
**Intents:** `inform_explain`, `instruct_guide`  
**Deterministychna perevirka:** `wire_boundary_guard`

- **Aksioma:** Prose cadence, metaphor, or euphony rules must exit immediately on machine wire, schemas, SQL, and raw telemetry.
- **Pershodzherela:** OKF Human Presentation Standard; `eloquence-engine` Wire Guard.
- **Antypatern:** Rewriting JSON keys or `.qloom` wire lines to 'sound more natural.'
- **Praktychne zastosuvannya:** Enforce `wire_boundary_gate` at step 1 of every pipeline.
- **Koly NE zastosovuvaty:** Human-facing prose.

---

## When NOT to Use

- Ne vmykayte pravyla `ASD-STE100` (`ELQ-R136`–`ELQ-R139`) dlya ukrayinskykh chy inshykh neanhliyskykh tekstiv, promov, knyh, khudozhnoyi prozy ta teplykh osobystykh lystiv.
- Ne zastosovuyte rytorychni chy redaktsiyni perepysuvannya do mashynno-oriyentovanykh formativ (`.quipu`, `.qloom`, `.convergence_engine`, JSON-RPC, SQL, syra telemetriya — `ELQ-R144`).
- Ne nakladayte zhorstkyy NPOV (`ELQ-R135`) na osobysti pryvitannya/vshanuvannya i ne vymahayte `Audit Diff Matrix` (`ELQ-R142`) dlya shvydkykh chernetok z nulya.

## References

- ASD-STE100 Issue 9 (Simplified Technical English Specification, Rules 2.1, 5.1, Dictionary).
- Diátaxis Documentation Framework.
- Wikipedia NPOV & editorial_corpus Editorial Guidelines (`editing/`).
- `AIScientists/academic-humanizer`, `neuromechanist/opencite`, `duducoco/humanizer-academic-en` (AI-SKILLS).
- OKF Human Presentation Standard & `eloquence-engine` Wire Guard (`resolve_ste100_policy()`, `audit_ste100()`, `wire_boundary_gate`).
- Domain Eloquence v3.2 Context Gate, Editing Module (`editing/`), Imitatio Law & Communication Science Corpus (`CAT-01..CAT-12`, `EX-01..08`).
