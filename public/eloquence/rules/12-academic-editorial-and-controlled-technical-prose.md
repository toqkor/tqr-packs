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

---

## Deep Reference

See the unabridged specification in [12-academic-editorial-and-controlled-technical-prose-deep-reference.md](../references/rules/12-academic-editorial-and-controlled-technical-prose-deep-reference.md).
