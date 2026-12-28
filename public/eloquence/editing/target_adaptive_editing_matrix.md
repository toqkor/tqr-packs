---
type: Reference
title: "Target-Adaptive Editing Matrix (13 Communication Targets)"
description: "Complete 13-target editing, proofreading, and peer-review matrix specifying sentence ceilings, rhetorical freedom, fact/citation rigor, typography, and top editorial traps across all domain:eloquence/targets/."
tags: [eloquence, editing, targets, matrix, proofreading, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:52:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:52:00Z" }
stale_after: "2027-05-29"
ccm_layer: domain
tqr_version: "2026.11.29"
---

# Target-Adaptive Editing Matrix (13 Targets)

Use this matrix to calibrate `proofread`, `edit`, and `review` passes to the exact target in [../targets/_index.md](../targets/_index.md). Applying academic `research` ceilings to `slack_messengers` creates robotic bloat; applying `social_media_post` looseness to `rfc_adr_memo` destroys engineering rigor.

---

## 1. Master 13-Target Matrix

| # | Target (`slug`) | Sentence Ceiling (Mean / Hard Max) | Rhetorical Freedom | Fact & Citation Rigor | Typography & Formatting | Top Editorial Traps |
| ---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **`email`** | `10–16` / `24` words | Low–Medium: direct, warm, zero fluff; BLUF in sentence 1–2. | High for dates, owners, amounts; inline links or brief context; no formal bibliography. | Subject `<= 60` chars; `1–3` line paragraphs; numbered asks (`1.`, `2.`); `&nbsp;` in UK dates/initials. | Buried ask in paragraph 4; `I hope this finds you well`; vague subject (`Follow-up`). |
| 2 | **`slack_messengers`** | `8–14` / `20` words | Medium: conversational, high-signal, zero ceremonial preambles. | Operational accuracy (exact error codes, PR/ticket links, timestamps). | Single-screen `<= 6` lines; bold action/status tags; backticks for symbols/commands. | Multi-paragraph walls of text; splitting one thought into 7 pings; missing owner/ETA. |
| 3 | **`social_media_post`** | `8–15` / `22` words | High: strong hook, human voice, contrast, controlled cadence. | Real numbers/examples only; link primary source in thread/caption if citing data. | Short 1–2 sentence blocks; clean line breaks; `« »` / `—` preserved; max 2–3 hashtags if needed. | Clickbait without payoff; corporate/LLM buzzwords (`game-changer`, `synergy`); wall of text. |
| 4a | **`article` (`general` / essay)** | `14–20` / `32` words | High: vivid concrete detail, distinctive voice, narrative arc. | `>= 1` concrete anchor per `250` words; verified quotes/dates; inline attribution. | Subheadings every `300–500` words; `3–5` sentence paragraphs; `« »`, `—`/`–`, `&nbsp;`. | Throat-clearing lead (`Since the dawn of time...`); abstract nouns; `In conclusion` summary. |
| 4b | **`article` (`specific` / technical)** | `14–22` / `32` words | Low–Medium: practitioner clarity, explicit trade-offs, zero hype. | Reproducible commands, benchmarks, latency/error traces; NPOV Hype-to-Fact. | Code blocks with language tags; comparison tables; `<= 6` word subject–verb gap. | Unbacked `blazingly fast`; missing failure modes; 40-word nested passive clauses. |
| 4c | **`article` (`scientific` / IMRaD)** | `16–24` / `35` words | Low: strict academic register, `C-C-C` arc, Topic->Action->Stress. | `100%` of claims tied to data/citation; primary peer-reviewed sources; DSTU 8302 / APA / IEEE. | LaTeX `$...$` for math; `–` for ranges (`2019–2024`); `&nbsp;` before units/initials; IMRaD headings. | Confusing Results with Discussion; passive voice outside Methods; secondary/encyclopedic citations. |
| 5 | **`book`** | `15–24` / `38` words | Medium–High: sustained voice, chapter-level pacing, varied cadence. | Chapter-consistent terminology; verified historical/technical facts; footnotes/endnotes or bibliography. | Consistent house style (`« »` vs `“ ”`, `—`, `&nbsp;`); clean chapter/section hierarchy. | Voice drift across chapters; repetitive sentence openers; unverified anecdotes. |
| 6 | **`research`** | `16–25` / `38` words | Low: objective, falsifiable, explicit limitations and scope bounds. | Exhaustive primary-source provenance; reproducible methods; zero fabricated/rounded stats. | Structured tables, numbered hypotheses/findings, consistent citation style, `&nbsp;` + `–`. | Overclaiming causality from correlation; missing negative controls/limitations; citation gaps. |
| 7 | **`ai_chat_response`** | `10–18` / `26` words | Low–Medium: helpful, direct, zero sycophancy or filler. | State only verified file paths/outputs; mark assumptions explicitly. | Answer-first lead; scannable bullets/tables; clickable `file://` links where applicable. | Sycophantic openers (`Great question!`); repeating the prompt; hidden caveats at the bottom. |
| 8 | **`speech`** | `8–15` / `24` words | High: oral rhythm, anaphora, rule of three, breath-friendly clauses. | Verified anecdotes and stats (easy to pronounce, rounded only if flagged `approx.`). | Read-aloud punctuation (short clauses, `—` for dramatic pause); no dense tables/URLs. | Eye-prose that chokes the speaker (nested parentheticals, consonant pile-ups, long URLs). |
| 9 | **`presentation`** | `5–10` / `14` words (slide); `10–16` (notes) | Medium: visual-first headlines (assertion-evidence), crisp contrast. | Source + year footer on every chart/claim slide. | Assertion title (`<= 10` words); `<= 3–4` bullets/slide (`<= 8` words each); parallel grammar. | Paragraph dumps on slides; topic-label titles (`Results`) instead of takeaway titles. |
| 10a | **`website` (`blog`)** | `12–18` / `28` words | Medium–High: engaging, scannable, practitioner-oriented. | Inline hyperlinks to primary sources; real examples/screenshots. | Descriptive `H2`/`H3`; `2–4` line paragraphs; bold lead-ins for skimmers. | SEO keyword stuffing; 500-word intro before reaching the point. |
| 10b | **`website` (`essay`)** | `14–21` / `34` words | High: literary precision, intellectual tension, memorable kicker. | Accurate quotes, dates, and primary attributions. | Clean typographic hierarchy; restrained italics; `« »` / `—` / `&nbsp;`. | Wandering thesis; academic jargon where plain words work. |
| 10c | **`website` (`landing`)** | `6–14` / `18` words | Medium–High: benefit-driven clarity, concrete proof, zero vaporware. | Verifiable customer metrics, transparent pricing/constraints. | Hero headline `<= 8` words; subhead `<= 20` words; 1 clear CTA per section. | Vague slogans (`Unlock your potential`); unbacked superlatives (`#1 AI platform`). |
| 11 | **`github_readme`** | `10–16` / `24` words | Low: utilitarian, developer-first, zero marketing fluff. | Tested install/run commands; accurate version/license/badges. | Copy-pasteable fenced code blocks; quickstart in `< 60` seconds; structured tables. | Outdated CLI flags; buried installation steps; missing prerequisites/env vars. |
| 12 | **`rfc_adr_memo`** | `12–20` / `28` words | Low: neutral, trade-off-driven, decision-focused. | Concrete benchmarks, cost/latency estimates, rejected alternatives with rationale. | Standard sections (`Context`, `Options`, `Decision`, `Consequences`); status header. | Advocacy disguised as analysis; missing `Alternatives Considered`; ambiguous owner. |
| 13 | **`docs_runbook`** | `8–15` / `22` words | Zero: deterministic, imperative, unambiguous under incident stress. | Exact commands, expected outputs, rollback steps, escalation paths. | Numbered steps (`1.`, `2.`); `WARNING`/`CAUTION` callouts before destructive commands; inline code. | Passive voice (`The service should be restarted`); missing rollback; buried prerequisites. |

---

## 2. Mode × Target Routing Guide

| Target Group | Default Mode | When to Escalate to `Track 2` / `review` |
| :--- | :--- | :--- |
| `email`, `slack_messengers`, `ai_chat_response` | `proofread` or `edit` (`Track 1`) | Escalate to `Track 2` only if the core ask is buried or ambiguous. |
| `social_media_post`, `speech`, `presentation`, `website` (`landing`) | `edit` (`Track 1` or `Track 2`) | Escalate to `Track 2` when the hook/assertion is weak or slides exceed word ceilings. |
| `article` (`general`, `specific`), `book`, `website` (`blog`, `essay`), `github_readme` | `edit` (`Track 1` / `Track 2`) + `proofread` | Escalate to `review` when factual accuracy, architecture claims, or narrative coherence are disputed. |
| `article` (`scientific`), `research`, `rfc_adr_memo`, `docs_runbook` | `review` -> `edit` -> `proofread` | Always run `review` for methodology, trade-offs, or incident-safety gaps before final `proofread`. |

---

## References

- Target Rule Bundles (`13` targets): [../targets/_index.md](../targets/_index.md)
- Universal Editing Standard: [universal_editing_proofreading_and_review.md](universal_editing_proofreading_and_review.md)
- Bilingual Audit & Review Templates: [editorial_audit_and_review_templates.md](editorial_audit_and_review_templates.md)
