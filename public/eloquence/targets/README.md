---
type: Reference
title: "Eloquence Output Target Rules & Pre-AI Canon (17 Canonical Surfaces + Aliases)"
description: "L1/L2 progressive-disclosure router for all 17 canonical eloquence surfaces (14 core PDF-bundled target directories + 3 extended canonical target directories) plus book and tqr catalog slug aliases."
tags: [eloquence, targets, ccm, okf, pre-ai, publishing-craft, iso-24495]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: L1
x-tqr-version: "2027.01.03"
---

# Eloquence Output Target Rules & Pre-AI Canon (`domain:eloquence/targets/`)

**Spine:** Route every communication task to its exact output medium first. Load only that target's `rules.md` (or extended `README.md`), `examples.md`, and `guides_and_books.md`—never blend Slack pings with IMRaD papers, or legal briefs with social micro-stories.

Every target folder enforces **pre-AI (`<= 2022`) editorial craft** (zero RLHF throat-clearing, zero AI clichés, concrete actors, Williams Old→New flow, Provost rhythm). The 14 core target folders ship with **verified starter batches of open-access PDFs** in `resources/`, while surfaces `#15–#17` materialize the extended canonical contracts aligned 1:1 with `eloquence-engine` and `tqr eloquence catalog`.

---

## 🎯 Target Routing Matrix (17 Canonical Surfaces)

| # | Target Slug | Tier | Surface & Sub-Variants | Diátaxis / House | Length & Rhythm Contract | Rules / Examples / Books & PDFs | PDFs |
| ---: | :--- | :---: | :--- | :--- | :--- | :--- | :---: |
| 1 | `email` | Core | Executive BLUF, cold/inbound outreach, editorial, decision request, post-incident | `how-to` / `pragprog` | `25–350` words, `stddev >= 1.8`, subject `<= 60` chars | [rules](email/rules.md) · [examples](email/examples.md) · [books & PDFs](email/guides_and_books.md) | 3 |
| 2 | `slack_messengers` | Core | Channel proposal, `nohello` DM, async standup, war-room update, PR ping | `how-to` / `pragprog` | `12–220` words, `stddev >= 1.5`, single-message ask | [rules](slack_messengers/rules.md) · [examples](slack_messengers/examples.md) · [books & PDFs](slack_messengers/guides_and_books.md) | 3 |
| 3 | `social_media_post` | Core | LinkedIn TED micro-story, technical thread, interactive demo reveal | `explanation` / `oreilly` | `85–220` words (`600–1150` chars), hook `<= 220` chars, `stddev >= 2.5` | [rules](social_media_post/rules.md) · [examples](social_media_post/examples.md) · [books & PDFs](social_media_post/guides_and_books.md) | 2 |
| 4 | `article` | Core | **General** essay/feature, **Specific** technical deep-dive, **Scientific** IMRaD paper | `explanation` / `oreilly` | `150–4500` words, `stddev >= 3.0` | [rules](article/rules.md) · [examples](article/examples.md) · [books & PDFs](article/guides_and_books.md) | 3 |
| 5 | `book` | Core | Systems/programming monograph, non-fiction trade book, hands-on textbook | `explanation` / `nostarch` | `250–25000` words/ch, `stddev >= 3.5` | [rules](book/rules.md) · [examples](book/examples.md) · [books & PDFs](book/guides_and_books.md) | 2 |
| 6 | `research` | Core | Empirical report, technical whitepaper, literature synthesis, thesis proposal | `explanation` / `editorial_corpus` | `200–12000` words, `stddev >= 3.0`, Two-Track fidelity | [rules](research/rules.md) · [examples](research/examples.md) · [books & PDFs](research/guides_and_books.md) | 2 |
| 7 | `encyclopedic_article` | Core | Biographical personalia, country/thematic reference entry (`entsyklopedychna stattya`) | `reference` / `editorial_corpus` | `40–2500` words, `stddev >= 2.0`, `Genus+Differentia` lead, NPOV | [rules](encyclopedic_article/rules.md) · [examples](encyclopedic_article/examples.md) · [books & PDFs](encyclopedic_article/guides_and_books.md) | 2 |
| 8 | `ai_chat_response` | Core | Root-cause diagnosis, concept explanation, code review, 2-sentence lookup | `how-to` / `pragprog` | `20–1200` words, `stddev >= 1.8`, `When NOT to Use` | [rules](ai_chat_response/rules.md) · [examples](ai_chat_response/examples.md) · [books & PDFs](ai_chat_response/guides_and_books.md) | 2 |
| 9 | `speech` | Core | 18-min TED/keynote talk, 5-min lightning talk, leadership address | `explanation` / `oreilly` | `120–3000` words, `stddev >= 3.0`, 1 throughline `<= 15` words | [rules](speech/rules.md) · [examples](speech/examples.md) · [books & PDFs](speech/guides_and_books.md) | 2 |
| 10 | `presentation` | Core | Assertion-Evidence conference deck, architecture slides, 10-slide pitch | `reference` / `kr` | `15–600` words/deck, `<= 12` words/slide headline | [rules](presentation/rules.md) · [examples](presentation/examples.md) · [books & PDFs](presentation/guides_and_books.md) | 3 |
| 11 | `website` | Core | **Engineering Blog Post**, **Thought-Leadership Web Essay**, **Landing Microcopy** | `explanation` / `oreilly` | `40–2500` words, `stddev >= 2.5`, F-pattern scannable | [rules](website/rules.md) · [examples](website/examples.md) · [books & PDFs](website/guides_and_books.md) | 2 |
| 12 | `github_readme` | Core | OSS library/CLI `README.md`, monorepo `README.md`, ML reproducibility `README.md` | `how-to` / `pragprog` | `30–2500` words, `stddev >= 1.5`, mandatory Quickstart | [rules](github_readme/rules.md) · [examples](github_readme/examples.md) · [books & PDFs](github_readme/guides_and_books.md) | 2 |
| 13 | `rfc_adr_memo` | Core | Nygard 1-page ADR, Engineering Design Doc / RFC, Bezos 6-page narrative memo | `explanation` / `oreilly` | `80–4000` words, `stddev >= 2.5`, Pyramid Principle | [rules](rfc_adr_memo/rules.md) · [examples](rfc_adr_memo/examples.md) · [books & PDFs](rfc_adr_memo/guides_and_books.md) | 2 |
| 14 | `docs_runbook` | Core | Diátaxis tutorial, how-to recipe, austere reference, SRE incident runbook | `how-to` / `pragprog` | `40–3000` words, `stddev >= 1.8`, `When NOT to Use` | [rules](docs_runbook/rules.md) · [examples](docs_runbook/examples.md) · [books & PDFs](docs_runbook/guides_and_books.md) | 3 |
| 15 | `personal_note` | Extended | 1:1 mentorship feedback, close-trust letter, gratitude note, peer coaching | `explanation` / `oreilly` | `25–600` words, `stddev >= 2.0`, concrete warmth, zero ceremony | [README](personal_note/README.md) | — |
| 16 | `executive_brief` | Extended | Board update, C-suite decision brief, KPI/risk summary, investment 1-pager | `explanation` / `oreilly` | `80–1200` words, BLUF `<= 75` words, `stddev >= 2.2`, Pyramid SCQA | [README](executive_brief/README.md) | — |
| 17 | `legal_forensic_brief` | Extended | Forensic defense/rebuttal, appellate filing, compliance brief, ISO 24495-2 legal plain text | `reference` / `editorial_corpus` | `150–6000` words, `stddev >= 2.2`, *Status Causae* + ISO 24495-2:2025 | [README](legal_forensic_brief/README.md) | — |

---

## 🔄 Reconciled Mapping: `tqr eloquence catalog` (17 Surfaces + `book`) & Slug Aliases

`tqr eloquence catalog` and `eloquence-engine` (`taxonomy.py`) expose 17 canonical surface slugs (plus `book` as a full long-form monograph surface). Three catalog sub-surface aliases resolve deterministically in `scripts/target_linter.py` (`TARGET_ALIASES`) so CLI and API callers never hit unknown-target drift:

| Catalog / API Slug | Resolved `targets/` Directory | Resolution Type | Notes |
| :--- | :--- | :---: | :--- |
| `email`, `slack_messengers`, `social_media_post`, `article`, `book`, `research`, `encyclopedic_article`, `ai_chat_response`, `speech`, `presentation`, `website`, `github_readme`, `rfc_adr_memo`, `docs_runbook` | Same slug (`1..14`) | Direct Core | Full `rules.md`, `examples.md`, `guides_and_books.md`, `resources/manifest.json` |
| `personal_note`, `executive_brief`, `legal_forensic_brief` | Same slug (`15..17`) | Direct Extended | Materialized `README.md` + native `TARGET_PROFILES` entries in `target_linter.py` |
| `blog_article` | `article` | Alias | Maps to `article` General/Specific sub-profile (`oreilly`) |
| `pop_science_article` | `article` | Alias | Maps to `article` popular-science narrative sub-profile (`oreilly`) |
| `scientific_paper` | `research` | Alias | Maps to `research` IMRaD empirical sub-profile (`editorial_corpus`) |

---

## 🛠️ Deterministic Verification & PDF Ingestion

- **Audit all 17 target folders (14 core PDF bundles + 3 extended target directories):**
  ```bash
  python3 ${TQR_PACKS_ROOT}/eloquence/scripts/target_linter.py --audit-corpus
  ```
- **Lint a single draft for any target or catalog alias (`email`, `executive_brief`, `legal_forensic_brief`, `blog_article`, etc.):**
  ```bash
  python3 ${TQR_PACKS_ROOT}/eloquence/scripts/target_linter.py --target legal_forensic_brief --file path/to/draft.md
  ```
- **Add or verify starter PDFs in a core target's `resources/` folder:**
  ```bash
  python3 ${TQR_PACKS_ROOT}/eloquence/scripts/ingest_target_resources.py --target email --verify
  ```

## When NOT to Use

Do **not** route machine-only payloads (`JSON`, `YAML`, `.quipu`, `.qloom`, `.convergence_engine`, SQL DDL, stack traces, or binary schemas) through human target profiles.

See [_index.md](_index.md) for the ordered reading catalog.
