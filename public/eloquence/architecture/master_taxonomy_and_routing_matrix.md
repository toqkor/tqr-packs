---
type: Reference
title: "Eloquence v3.0.0 — Master 7-Axis Taxonomy & Routing Matrix"
description: "Complete specification of Axes 1–6 (8 domains, 8 audiences, 8 intents, 16 surfaces + 4 live + 4 task modes, 8 rhetorical canons, 4 grounding pillars) and the agy routing algorithm."
tags: [eloquence, architecture, taxonomy, routing, ccm, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T22:57:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T22:57:00Z" }
stale_after: "2027-05-29"
ccm_layer: domain
tqr_version: "2026.11.29"
---

# Master Taxonomy & Routing Matrix (`eloquence v3.0.0`)

**Spine:** Resolve every human-facing task into a 7-tuple `(Domain, Audience, Intent, Surface/Mode, Canon, Pillar, Framing)` before drafting a single sentence.

---

## Axis 1: 8 Usage Domains

| # | Domain Slug | Scope & Context | Dominant Register | Primary Failure Mode |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `engineering_it` | Architecture, RFCs, PRs, incident reviews, CLI/API docs | Crisp technical, Diataxis-aligned | Ambiguous ownership, buried root cause |
| 2 | `science_encyclopedia` | Empirical papers, editorial_corpus encyclopedia entries, literature syntheses | NPOV, IMRaD, verifiable citation | Unsourced claims, hype adjectives |
| 3 | `executive_enterprise_ops` | Board updates, strategy memos, KPI reviews, investment cases | BLUF, Pyramid Principle | Buried decision ask, padded preamble |
| 4 | `negotiation_conflict` | Contract terms, scope disputes, salary/vendor alignment | Principled, calibrated empathy | Defensive escalation, vague concessions |
| 5 | `legal_forensic` | Compliance briefs, evidentiary analysis, policy defense | Forensic *status causae*, exact definitions | Equivocation, unsupported inference |
| 6 | `public_media` | LinkedIn stories, web essays, keynotes, podcasts | Living speech, concrete imagery | AI clichés, lecture-hall abstractions |
| 7 | `personal_mentorship` | 1:1 feedback, coaching notes, sensitive peer guidance | Warm, direct, psychologically safe | Vague praise or blunt verdict without path |
| 8 | `pedagogy_training` | Tutorials, workshops, textbooks, onboarding guides | Scaffolded, worked examples | Expert blind spot, skipped prerequisites |

---

## Axis 2: 8 Audience & Relationship Archetypes

| # | Archetype Slug | Relationship & Trust Baseline | Jargon Budget | Opening Contract |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `close_friend` | High trust, informal, shared context | Shared shorthand only | Direct human hook, zero ceremony |
| 2 | `peer_colleague` | Equal expertise, collaborative | Domain-standard terms | Context + problem + concrete ask |
| 3 | `executive_board` | Low time budget, outcome-focused | enterprise/risk terms only | BLUF decision & impact in first 2 lines |
| 4 | `client_stakeholder` | External trust, value-focused | Minimal; translate internals | Shared goal + status + next milestone |
| 5 | `scientific_reviewer` | Skeptical, rigor-first | Exact formal terminology | Hypothesis, method, falsifiable evidence |
| 6 | `general_web_reader` | Zero obligation to stay, high scan | Plain language; define terms | Concrete tension or story in <= 220 chars |
| 7 | `conference_audience` | Live attention, auditory processing | Visual/concrete analogies | Single throughline <= 15 words |
| 8 | `self_notes` | Future-self retrieval | Personal tags & links | Timestamp, decision, and open question |

---

## Axis 3: 8 Intents & Goals

| # | Intent Slug | Core Rhetorical Objective | Proof Pattern | Expected Human Action |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `inform_explain` | Transfer accurate mental model | Definition -> Mechanism -> Example | Understand without misapplying |
| 2 | `persuade_decide` | Secure commitment to a choice | Options -> Trade-offs -> Recommendation | Approve, reject, or select option |
| 3 | `negotiate_align` | Bridge divergent interests | Shared criteria -> Concessions -> Terms | Agree on mutually viable terms |
| 4 | `defend_rebut` | Counter objection or false premise | Concession -> Evidence -> Refutation | Withdraw objection or update stance |
| 5 | `inspire_storytell` | Shift perspective via lived tension | Scene -> Turn -> Throughline | Remember and retell core idea |
| 6 | `instruct_guide` | Enable error-free execution | Preconditions -> Ordered steps -> Check | Complete procedure reliably |
| 7 | `review_critique` | Improve artifact quality | Defect -> Impact -> Concrete fix | Remediate gaps cleanly |
| 8 | `synthesise_research` | Distill multi-source findings | Corpus -> Consensus/Gaps -> Synthesis | Act on verified state of knowledge |

---

## Axis 4: 17 Target Surfaces + 4 Live Interpersonal Modes + 4 Task Modes

### 17 Target Surfaces (Aligned 1:1 with `eloquence-engine v2.3.0`)

Surfaces `1–14` map directly to implemented directories in [`../targets/README.md`](../targets/README.md). Surfaces `15–17` (`personal_note`, `executive_brief`, `legal_forensic_brief`) are extended canonical surface contracts aligned 1:1 with `eloquence-engine v2.3.0` (`taxonomy.py`).

| # | Surface Slug | Status | Canonical Reference |
| :---: | :--- | :--- | :--- |
| 1 | `email` | Implemented | [`../targets/email/rules.md`](../targets/email/rules.md) |
| 2 | `slack_messengers` | Implemented | [`../targets/slack_messengers/rules.md`](../targets/slack_messengers/rules.md) |
| 3 | `social_media_post` | Implemented | [`../targets/social_media_post/rules.md`](../targets/social_media_post/rules.md) |
| 4 | `article` | Implemented | [`../targets/article/rules.md`](../targets/article/rules.md) |
| 5 | `book` | Implemented | [`../targets/book/rules.md`](../targets/book/rules.md) |
| 6 | `research` | Implemented | [`../targets/research/rules.md`](../targets/research/rules.md) |
| 7 | `encyclopedic_article` | Implemented | [`../targets/encyclopedic_article/rules.md`](../targets/encyclopedic_article/rules.md) |
| 8 | `ai_chat_response` | Implemented | [`../targets/ai_chat_response/rules.md`](../targets/ai_chat_response/rules.md) |
| 9 | `speech` | Implemented | [`../targets/speech/rules.md`](../targets/speech/rules.md) |
| 10 | `presentation` | Implemented | [`../targets/presentation/rules.md`](../targets/presentation/rules.md) |
| 11 | `website` | Implemented | [`../targets/website/rules.md`](../targets/website/rules.md) |
| 12 | `github_readme` | Implemented | [`../targets/github_readme/rules.md`](../targets/github_readme/rules.md) |
| 13 | `rfc_adr_memo` | Implemented | [`../targets/rfc_adr_memo/rules.md`](../targets/rfc_adr_memo/rules.md) |
| 14 | `docs_runbook` | Implemented | [`../targets/docs_runbook/rules.md`](../targets/docs_runbook/rules.md) |
| 15 | `personal_note` | Extended Canonical | 1:1 mentorship, coaching, and close-trust notes; pairs with [`../delivery/README.md`](../delivery/README.md) |
| 16 | `executive_brief` | Extended Canonical | BLUF board/decision memo; pairs with [`../logic/README.md`](../logic/README.md) + Axis 7 framing |
| 17 | `legal_forensic_brief` | Extended Canonical | Formal forensic brief/rebuttal; pairs with [`../logic/README.md`](../logic/README.md) + [`../rhetoric_canons/README.md`](../rhetoric_canons/README.md) |

### 4 Live Interpersonal Modes

| Mode Slug | Context | Dominant Canons | Key Operational Rule |
| :--- | :--- | :--- | :--- |
| `dialogue` | 1:1 conversation, discovery, mentorship | *Kairos*, *Elocutio*, *Vir Bonus* | Listen first, mirror core tension, keep turns <= 45 seconds |
| `negotiation` | Deal terms, scope, conflict resolution | *Inventio*, *Kairos*, *Pronuntiatio* | Anchor on objective criteria, label emotions, trade low-cost/high-value |
| `debate_qa` | Hostile Q&A, technical defense, panel | *Dispositio*, *Memoria*, *Pronuntiatio* | Steelman question, state thesis in 1 sentence, cite 1 verified fact |
| `facilitation` | Group workshops, retros, design reviews | *Dispositio*, *Kairos*, *Vir Bonus* | Frame decision question, enforce turn equity, synthesize consensus |

### 4 Task Modes

| Task Mode | Trigger | Output Contract | Grounding Anchor |
| :--- | :--- | :--- | :--- |
| `write` | New draft from prompt or brief | Target-compliant original prose | [`../targets/README.md`](../targets/README.md) |
| `edit` | Improve structure, clarity, rhythm | Revised text + Audit Diff Matrix | [`../editing/README.md`](../editing/README.md) |
| `proofread` | Fix orthography, punctuation, euphony | Minimal-diff correction, zero voice drift | [`../editing/README.md`](../editing/README.md) |
| `review` | Critique logic, evidence, and craft | Peer-review verdict + actionable defects | [`../logic/README.md`](../logic/README.md) |

---

## Axis 5: 8 Rhetorical Canons

| # | Canon | Role in `eloquence v3.0.0` | Canonical Reference |
| :---: | :--- | :--- | :--- |
| 1 | *Inventio* | Discovery of verified arguments, *status causae*, and concrete evidence | [`../rhetoric_canons/README.md`](../rhetoric_canons/README.md) |
| 2 | *Dispositio* | Structural ordering (Exordium, Narratio, Confirmatio, Refutatio, Peroratio) | [`../rhetoric_canons/README.md`](../rhetoric_canons/README.md) |
| 3 | *Elocutio* | Style, *Latinitas*, register calibration, figures, Williams flow | [`../rhetoric_canons/README.md`](../rhetoric_canons/README.md) |
| 4 | *Memoria* | Method of Loci, *imagines agentes*, MemPalace anchoring | [`../memory/README.md`](../memory/README.md) |
| 5 | *Pronuntiatio* | Vocal prosody, deliberate pauses, *chironomia*, stage/camera kinesics | [`../delivery/README.md`](../delivery/README.md) |
| 6 | *Kairos* | Situational timing, cultural moment, and audience readiness | [`../rhetoric_canons/README.md`](../rhetoric_canons/README.md) |
| 7 | *Imitatio* | Pre-AI (`<= 2022`) editorial craft modeling and *facilitas* | [`../rhetoric_canons/README.md`](../rhetoric_canons/README.md) |
| 8 | *Vir Bonus* | Ethical credibility, zero-fabrication, and reader respect | [`../rhetoric_canons/README.md`](../rhetoric_canons/README.md) |

---

## Axis 6: 4 Grounding & Verification Pillars

| Pillar | Corpus / Standard | Verified Scale | Primary Reference |
| :--- | :--- | :--- | :--- |
| **Worldview & Fact Grounding** | `editorial_corpus_corpus_xml` + `SLOVNYK editorial_corpus` + `26` TRH | `165,033` deduplicated FTS5 entries | [`../worldview/README.md`](../worldview/README.md) |
| **Formal Logic & Argumentation** | Classical & modern logic, MECE, 20 fallacies | `20` archived textbooks | [`../logic/README.md`](../logic/README.md) |
| **Universal Editing & Review** | Orthography-2019, typography, Audit Diff Matrix | `31` editorial manuals | [`../editing/README.md`](../editing/README.md) |
| **Ukrainian Linguistics & Euphony** | *Latinitas*, `u/v`, `i/y/ta`, Potebnia inner form | `47` Izbornyk works | [`../linguistics/README.md`](../linguistics/README.md) |

---

## `agy` 7-Axis Routing Algorithm

1. **Boundary Check:** Confirm output is human-facing. If machine-wire, exit `eloquence` immediately.
2. **Classify Axes 1–3:** Bind `Domain`, `Audience`, and `Intent` from the user request.
3. **Select Axis 4:** Pick one of the 16 `Target Surfaces`, optional `Live Interpersonal Mode`, and `Task Mode` (`write` / `edit` / `proofread` / `review`).
4. **Load Axis 5 & 6 JIT:** Read only the target's `rules.md`, relevant canons, and required grounding pillar (`worldview` for facts, `logic` for proofs, `editing`/`linguistics` for Ukrainian prose).
5. **Apply Axis 7 Laws:** Format and frame via [`human_presentation_and_formatting_laws.md`](human_presentation_and_formatting_laws.md) and verify with `tqr_publishing_craft` + `tqr_gate0_inspect`.

---

## When NOT to Use

Never invoke this routing matrix for machine-to-machine wire formats or raw telemetry: `.quipu`, `.qloom`, `.convergence_engine`, `JSON-RPC`, binary payloads, or raw CLI telemetry.

---

## References

- [`README.md`](README.md) — L1 architecture entry point.
- [`human_presentation_and_formatting_laws.md`](human_presentation_and_formatting_laws.md) — Axis 7 operational rules.
- [`final_dual_role_review_and_ideation_core_decisions.md`](final_dual_role_review_and_ideation_core_decisions.md) — Dual-role review, ideation_core v46.0 arbitration, and 16-slug parity decision.
- [`../targets/README.md`](../targets/README.md) — Target surface contracts.
