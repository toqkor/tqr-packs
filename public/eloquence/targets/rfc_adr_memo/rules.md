---
type: Rule
title: "RFC, ADR & Decision Memo — Writing Rules & Pre-AI Craft Canon"
description: "Target-specific rules for architectural decision records, technical RFCs, and executive decision memos grounded in pre-2022 engineering standards."
tags: [eloquence, targets, rfc_adr_memo, architecture, adr, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# RFC, ADR & Decision Memo — Writing Rules & Pre-AI Craft Canon

## Friction-First Purpose

An RFC, ADR, or decision memo exists to **force an explicit architectural or strategic decision with visible trade-offs, rejected alternatives, and an accountable owner**. It prevents silent drift and "mystery-novel" meetings where stakeholders discover the real recommendation only at the end.

## Diátaxis Quadrant & House Profile

- **Primary Diátaxis Quadrant:** *Explanation* (rationale, forces, trade-offs) + *Reference* (normative requirements, status, ownership).
- **House Profile:** `oreilly` + `pragprog` + IETF normative discipline (RFC 2119 / RFC 7322) + Minto Pyramid Principle (SCQA + BLUF).

## Structural Anatomy

1. **Metadata Header:** Status (`Proposed` / `Accepted` / `Deprecated` / `Superseded`), Date, Author(s), Decision Owner / Approver.
2. **Executive Summary / BLUF (1–3 sentences):** What decision is needed, what is recommended, and why now.
3. **Context & Forces (SCQA):** Situation, Complication, Question — constraints, SLAs, cost, and compatibility bounds.
4. **Options Considered (Minimum 2–3):** Include the status-quo ("do nothing") baseline plus concrete alternatives with a comparison matrix.
5. **Decision & Trade-Offs:** Explicit choice, what is gained, and what negative consequences or risks are accepted.
6. **Normative Specification & Rollout Plan:** RFC 2119 keywords (`MUST`, `SHOULD`, `MAY`) where binding, plus rollback and verification criteria.

## Quantitative Metrics Table

| Metric | Target Range | Hard Ceiling | Rationale |
| :--- | :--- | :--- | :--- |
| **BLUF summary length** | 40–90 words | 120 words | Executive or reviewer grasps thesis in 60 seconds |
| **Options evaluated** | 2–4 options | 5 options | Single-option memos are rubber stamps |
| **ADR total length** | 1–2 pages | 3 pages | ADRs capture decisions, not full user manuals |
| **RFC total length** | 3–8 pages | 15 pages | Keep reviewable in one async pass |
| **Unquantified adjectives** | 0 | 0 | Replace "faster/cheaper" with latency/cost deltas |

## Pre-AI Craft Laws (`EN` & `UK`)

1. **EN — Lead with the Recommendation (BLUF / Pyramid Principle):** State the answer at the top, then group supporting arguments underneath (Barbara Minto).
   **UK — Spochatku rishennya (BLUF / Pryntsyp piramidy):** Formulyuyte rekomendatsiyu na pochatku, a arhumenty hrupuyte nyzhche.
2. **EN — Always Document Rejected Alternatives:** A decision record without rejected options hides the forces that shaped it (Michael Nygard, 2011).
   **UK — Fiksuyte vidkhyleni alternatyvy:** ADR bez pereliku vidkynutykh variantiv prykhovuye obmezhennya, shcho vyznachyly vybir.
3. **EN — Make Trade-Offs Symmetric:** State both the benefits and the accepted downsides of the chosen option.
   **UK — Symetrychnyy analiz kompromisiv:** Opysuyte ne lyshe perevahy obranoho variantu, a y pryynyati ryzyky ta vytraty.
4. **EN — Use RFC 2119 Keywords Sparingly and Precisely:** Reserve `MUST`, `SHOULD`, and `MAY` for binding interoperability or safety invariants (RFC 2119).
   **UK — Tochne vzhyvannya normatyvnykh sliv (RFC 2119):** Vykorystovuyte `MUST`, `SHOULD`, `MAY` lyshe dlya obov'yazkovykh invariantiv, a ne dlya stylistychnoho pidsylennya.
5. **EN — Separate Facts from Forecasts:** Label measured benchmarks separately from projected load or cost estimates.
   **UK — Vidokremlyuyte fakty vid prohnoziv:** Chitko rozmezhovuyte vymiryani pokaznyky ta prohnozni otsinky navantazhennya chy vartosti.
6. **EN — Define Reversibility & Rollback:** State what would trigger revisiting the decision and how to undo it safely.
   **UK — Vyznachayte oborotnist i vidkat:** Opyshit tryhery perehlyadu rishennya ta mekhanizm bezpechnoho povernennya do poperednoho stanu.

## Anti-Patterns & Banned AI Slop

- **Single-Option "Strawman" Memos:** Listing one real option and two absurdly broken ones to manufacture consensus.
- **Mystery-Novel Structure:** Burying the recommendation in paragraph 14 after four pages of historical background.
- **Hand-Waved Non-Functional Requirements:** Claiming "high availability and scalability" without numbers (e.g., `99.9%` SLO, `p99 < 150 ms`).
- **AI Boilerplate Conclusions:** "In conclusion, by carefully balancing these factors, the team can move forward with confidence."

## When NOT to Use

- Do **not** use `rfc_adr_memo` rules for step-by-step incident response or on-call procedures (use `docs_runbook`).
- Do **not** use this surface for repository quickstarts or installation instructions (use `github_readme`).
- Do **not** use this surface for quick conversational answers (use `ai_chat_response`).

## Pre-Send Quality Checklist

- [ ] Status, date, author, and decision owner are explicitly listed.
- [ ] Recommendation appears in the opening BLUF paragraph.
- [ ] At least two real alternatives (including status quo) are compared on explicit criteria.
- [ ] Accepted downsides/risks and rollback triggers are documented.
- [ ] Claims use concrete metrics rather than vague adjectives.
