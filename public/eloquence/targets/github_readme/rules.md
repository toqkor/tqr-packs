---
type: Rule
title: "GitHub README — Writing Rules & Pre-AI Craft Canon"
description: "Target-specific rules for scannable, copy-paste-ready GitHub READMEs grounded in pre-2022 open-source documentation standards."
tags: [eloquence, targets, github_readme, pragprog, oss, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# GitHub README — Writing Rules & Pre-AI Craft Canon

## Friction-First Purpose

A `README.md` exists to take a first-time visitor from **zero context to a verified local run in under 5 minutes**. It is a front door, not an encyclopedia: if a developer cannot tell what the project does, who it is for, and how to install and run it within 30 seconds of scanning, the README has failed.

## Diátaxis Quadrant & House Profile

- **Primary Diátaxis Quadrant:** *Tutorial* (Quickstart) + *Reference* (CLI flags, configuration, license).
- **House Profile:** `pragprog` (Pragmatic Programmers) + `kr` (Kernighan & Ritchie) — concrete runnable examples, explicit prerequisites, zero marketing hyperbole.

## Structural Anatomy

1. **Title & One-Sentence Value Proposition:** Name + what it does + for whom, in <= 20 words.
2. **Badges (Optional, <= 4):** Build status, license, package version — only real, working badges.
3. **Prerequisites & Installation:** Exact runtime versions, OS constraints, and copy-pasteable install command.
4. **Minimal Working Example (Quickstart):** One self-contained command or code snippet that runs and shows expected output.
5. **Usage / Configuration Table:** Key commands, environment variables, or flags in a compact Markdown table.
6. **Contributing & Testing:** Exact test command and link to `CONTRIBUTING.md` (if present).
7. **License:** Explicit SPDX identifier or link to `LICENSE`.

## Quantitative Metrics Table

| Metric | Target Range | Hard Ceiling | Rationale |
| :--- | :--- | :--- | :--- |
| **Above-the-fold pitch** | 1–2 sentences | 35 words | Visitor decides in 10 seconds |
| **Time to first run** | <= 3 commands | 5 commands | Reduce onboarding friction |
| **Total README length** | 80–250 lines | 400 lines | Offload deep docs to `docs/` |
| **Copy-pasteable blocks** | >= 2 | — | Every install/run step must be runnable |
| **Marketing superlatives** | 0 | 0 | Ban "blazingly fast", "revolutionary", "seamless" |

## Pre-AI Craft Laws (`EN` & `UK`)

1. **EN — Lead with What It Does, Not Why You Built It:** State the concrete capability before philosophy or roadmap (Karl Fogel, *Producing Open Source Software*).
   **UK — Spochatku shcho robyt proyekt, potim filosofiya:** Poyasnit praktychne pryznachennya u pershomu rechenni, a motyvatsiyu y istoriyu vynesit nyzhche.
2. **EN — Show Expected Output:** Every quickstart command should show what success looks like so users can verify their setup.
   **UK — Pokazuyte ochikuvanyy rezultat:** Kozhna komanda shvydkoho startu maye mistyty pryklad uspishnoho vyvodu dlya samoperevirky.
3. **EN — State Prerequisites Explicitly:** Never assume the reader has your compiler, Python version, or system libraries installed.
   **UK — Yavno vkazuyte peredumovy:** Nazyvayte tochni versiyi interpretatoriv, systemnykh bibliotek i zminnykh seredovyshcha.
4. **EN — Keep Code Snippets Self-Contained:** Avoid ellipsis (`...`) in quickstart examples; users copy-paste verbatim.
   **UK — Samodostatni pryklady kodu:** Unykayte trykrapok (`...`) u shvydkomu starti — korystuvachi kopiyuyut komandy doslivno.
5. **EN — Link Out for Deep Reference:** A README that duplicates the entire API manual becomes unmaintainable; link to `docs/` instead (Andrew Etter, *Modern Technical Writing*).
   **UK — Vynoste detali v `docs/`:** Dublyuvannya povnoho dovidnyka API u README robyt yoho zastarilym; zalyshayte posylannya na okremu dokumentatsiyu.
6. **EN — Document the Exact Test Command:** Contributors trust a repo when they can run the test suite on line one of `Development` (GNU Coding Standards).
   **UK — Vkazuyte tochnu komandu testiv:** Kontryb'yutory doviryayut repozytoriyu, yakshcho mozhut zapustyty testy odniyeyu komandoyu.

## Anti-Patterns & Banned AI Slop

- **Hype Adjectives:** "Blazingly fast", "next-generation", "effortlessly", "game-changing", "pidnimit rozrobku na novyy riven".
- **Emoji Salad:** Decorating every heading and bullet with rockets, sparkles, and fire emojis.
- **Phantom Architecture Diagrams & Placeholder Links:** Linking to `docs/roadmap.md` or `CONTRIBUTING.md` that do not exist in the repo.
- **Wall-of-Text Installation:** Explaining installation in prose instead of a fenced `bash` block.

## When NOT to Use

- Do **not** use `github_readme` rules for multi-page operational runbooks or incident response procedures (use `docs_runbook`).
- Do **not** use this surface for architectural trade-off proposals or design sign-offs (use `rfc_adr_memo`).
- Do **not** use this surface for conversational debugging answers (use `ai_chat_response`).

## Pre-Send Quality Checklist

- [ ] First sentence states what the project does in <= 20 words without hype.
- [ ] Prerequisites, install command, and minimal working example are copy-pasteable.
- [ ] Expected output or verification command is shown.
- [ ] All relative links (`docs/`, `LICENSE`, `CONTRIBUTING.md`) resolve to real files.
- [ ] Zero marketing superlatives and zero placeholder badges.
