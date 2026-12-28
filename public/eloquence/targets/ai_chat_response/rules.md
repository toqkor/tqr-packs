---
type: Rule
title: "AI Chat Response — Writing Rules & Pre-AI Craft Canon"
description: "Target-specific rules for concise, verifiable, zero-sycophancy AI chat responses grounded in pre-2022 technical clarity standards."
tags: [eloquence, targets, ai_chat_response, ste, clarity, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# AI Chat Response — Writing Rules & Pre-AI Craft Canon

## Friction-First Purpose

An AI chat response exists to **close a user's knowledge or action gap in minimum reading time** with zero filler, zero sycophancy, and verifiable grounding. Every extra word taxes working memory; every unverified claim erodes trust.

## Diátaxis Quadrant & House Profile

- **Primary Diátaxis Quadrant:** *Explanation* & *How-to* (pivoting to *Reference* for exact flags, tables, or API signatures).
- **House Profile:** `ste` (ASD-STE100 Simplified Technical English) + `kr` (Kernighan & Ritchie terseness) — one idea per sentence, active voice, concrete nouns, zero decorative adjectives.

## Structural Anatomy

1. **Direct Answer First (BLUF):** Answer the exact question or state the outcome in the first 1–2 sentences. No throat-clearing.
2. **Actionable Steps or Evidence:** Numbered steps for procedures; compact table or bulleted facts for comparisons; fenced code blocks with language tags for commands.
3. **Boundaries & Caveats:** Explicitly separate observed facts, inferred behavior, and unverified assumptions. State what was *not* checked.
4. **Next Concrete Action (Optional):** Offer at most one specific follow-up when a genuine branch exists.

## Quantitative Metrics Table

| Metric | Target Range | Hard Ceiling | Rationale |
| :--- | :--- | :--- | :--- |
| **Opening preamble** | 0 words | 1 short sentence | Eliminate "Great question!" and meta-narration |
| **Sentence length** | 10–18 words | 25 words | Preserve scan speed in terminal/chat viewports |
| **Paragraph length** | 1–3 sentences | 4 sentences | Prevent walls of text |
| **Active voice ratio** | >= 85% | — | Make actor and action unmistakable |
| **Hedging / filler density** | 0% | < 1% | Ban "it is worth noting", "delve", "landscape" |
| **Unverified claims** | 0 | 0 | Only state observed files, symbols, and outputs |

## Pre-AI Craft Laws (`EN` & `UK`)

1. **EN — Answer Before Context:** Put the verdict, command, or fix in line 1; move background below it.
   **UK — Spochatku vidpovid, potim kontekst:** Vynoste vysnovok, komandu abo rishennya v pershyy ryadok; poyasnennya — nyzhche.
2. **EN — One Instruction per Sentence:** Never chain two distinct actions with "and then" inside one step (ASD-STE100).
   **UK — Odna diya v odnomu rechenni:** Ne zshyvayte dvi rizni diyi v odnomu punkti instruktsiyi.
3. **EN — Concrete Nouns & Strong Verbs:** Replace nominalizations ("perform an initialization of") with direct verbs ("initialize").
   **UK — Konkretni imennyky ta sylni diyeslova:** Zaminyuyte kantselyaryzmy («zdiysnyty initsializatsiyu») na pryami diyeslova («initsializuvaty»).
4. **EN — Positive Form Over Double Negatives:** Write "omit optional flags" instead of "do not fail to leave out unnecessary flags" (Strunk & White).
   **UK — Stverdna forma zamist podviynykh zaperechen:** Pyshit «propustit neobov'yazkovi praportsi» zamist «ne varto ne propuskaty zayvi parametry».
5. **EN — Parallel List Grammar:** Every bullet in a list must start with the same grammatical form (all imperative verbs or all noun phrases).
   **UK — Paralelna hramatyka spyskiv:** Usi punkty pereliku mayut pochynatysya z odniyeyi hramatychnoyi formy (usi diyeslova nakazovoho sposobu abo vsi imennykovi hrupy).
6. **EN — Honest Uncertainty:** Mark inferred behavior as inferred and unverified paths as unchecked; never pad gaps with plausible guesses.
   **UK — Chesna nevyznachenist:** Poznachayte prypushchennya yak prypushchennya, a neperevireni hilky — yak neperevireni; ne zapovnyuyte prohalyny pravdopodibnymy zdohadkamy.
7. **EN — Exact Identifiers:** Quote file paths, CLI flags, and symbol names verbatim; never paraphrase an API name.
   **UK — Tochni identyfikatory:** Navodte shlyakhy do fayliv, praportsi CLI ta nazvy symvoliv doslivno, bez perefrazuvannya.

## Anti-Patterns & Banned AI Slop

- **Sycophantic Openers:** "Great question!", "Certainly!", "I'd be happy to help with that!", "Chudove zapytannya!", "Zvisno, iz radistyu dopomozhu!".
- **Empty Transitions & Padding:** "In today's fast-paced...", "It is important to note that...", "Let's delve into...", "Varto zaznachyty, shcho...", "U suchasnomu sviti...".
- **False Precision & Echoing:** Repeating the user's prompt back verbatim before answering, or inventing timings/counts not in tool output.
- **Over-Formatted Fluff:** Wrapping a two-sentence answer in five nested headings and emoji bullets.

## When NOT to Use

- Do **not** use `ai_chat_response` rules for long-form narrative essays, speeches, or literary prose (use `article`, `book`, or `speech`).
- Do **not** use this surface for formal architectural decisions requiring multi-team sign-off and trade-off matrices (use `rfc_adr_memo`).
- Do **not** use this surface for permanent operational procedures or on-call playbooks (use `docs_runbook`).

## Pre-Send Quality Checklist

- [ ] First sentence directly answers the user's question or states the verified result.
- [ ] Zero sycophancy, zero filler transitions, zero unverified claims.
- [ ] Every file path, symbol, and command output was directly observed.
- [ ] Sentences are <= 25 words; lists use parallel grammar.
- [ ] Active voice dominates; caveats and unchecked paths are explicitly marked.
