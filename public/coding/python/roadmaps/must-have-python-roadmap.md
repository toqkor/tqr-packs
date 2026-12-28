---
type: Reference
title: Mastering Python & Software Engineering — Master Index
description: Read tiers in priority order on the first pass.
tags:
- tqr
- coding
- python
- roadmaps
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L3
tqr_version: 2026.11.13
---

# Mastering Python & Software Engineering — Master Index

> A 7-tier curriculum for a Senior Python Developer (conda packaging / build-infra focus), from **Fundamentals that never rot** to **AI-era literacy**. Study-science-first: every concept is encoded for retrieval, spaced for retention, anchored with a mnemonic. Stdlib-first runnable examples, misconception ↔ correct pairs, and flashcard decks throughout.

## How to use this curriculum
Read tiers in **priority order** on the first pass:
- **P0** durable base, never rots · **P1** your moat · **P2** high-value · **P3** literacy.

Every concept has a runnable example — run it, then break it. The rule that makes this work: **you haven't "learned" a concept until you can retrieve it cold and explain it in your own words.** Recognition is not knowledge.

## The Learning Engine (behind every tier)
Six strategies (Weinstein & Sumeracki, *Understanding How We Learn*):

| Pillar | Strategy | Here it means |
|---|---|---|
| Study | Retrieval | Close the file; answer flashcards from memory. |
| | Spacing | Leitner intervals 1→3→7→14→30 days; never cram. |
| | Interleaving | Mix tiers per session; don't block one topic for hours. |
| Encode | Elaboration | Ask "why?" / "how does this link to X?" for every fact. |
| | Concrete examples | Anchor each abstraction to a tiny snippet you vary. |
| | Dual coding | Pair words with a diagram/mental image. |

Multipliers: **Feynman** (explain to a duck), **deliberate practice** (edge of ability + feedback), **desirable difficulties** (struggle strengthens memory), **Bloom's ladder** (Remember→Create).
Mnemonic **"RSI-ECD"** — *"Repeat So It Endures, Clearly Drawn."*

## Tier map
| # | File | Tier | Pri | Mnemonic | Time |
|---|------|------|-----|----------|------|
| 0 | `01-tier0-fundamentals.md` | Fundamentals that never rot | P0 | *My Old Compiler Never Drops Chunks* | ~40h |
| 1 | `02-tier1-deep-python.md` | Deep Python | P0/P1 | *CPython Devs Tackle Async, Packaging, Perf* | ~35h |
| 2 | `03-tier2-moat-builds-rust.md` | Builds, packaging, Rust | P1 | *Crabs Rebuild ABI, Rust Powers Bash* | ~40h |
| 3 | `04-tier3-verification-debugging.md` | Verification & debugging | P0 | *Prove, Scan, Diagnose, Contract, Observe* | ~20h |
| 4 | `05-tier4-security-supply-chain.md` | Security & supply chain | P1 | *Sign, Audit, Contain* | ~16h |
| 5 | `06-tier5-systems-design-data.md` | Systems design & data | P2 | *I Cache Queues, Distribute Databases* | ~18h |
| 6 | `07-tier6-ai-literacy.md` | AI literacy | P3 | *LLMs Earn Approval If Signed* | ~10h |

## Prerequisites graph
```
Tier 0 ──► Tier 1 ──► Tier 2 ──► Tier 4 ┐
   └─────► Tier 3 ──────────────► Tier 5 ┴─► Tier 6
```
Tier 3 (verification) runs in parallel with Tier 1.

## Each tier file's structure
Header · Why it matters · Memory map · Core concepts (*Idea·Mechanism·Example·Hook·Misconception↔Correct·Try-it*) · Deliberate-practice lab · Flashcard deck (`Q; A`) · Self-check quiz · References · Connections · Lesson/For future/Automate it/Watch out for/Post-mortem · Docs.

## Canonical sources
Learning: *Understanding How We Learn*, *Make It Stick*, *Ultralearning*, *Peak*.
T0: CS:APP · OSTEP (free) · *Crafting Interpreters* (free) · Kurose & Ross.
T1: *Fluent Python* 2e · *CPython Internals* · *Robust Python* · *High Performance Python*.
T2: *The Rust Programming Language* (free) · *Rust for Rustaceans* · PyO3/maturin · packaging.python.org · conda-build/rattler-build · reproducible-builds.org · Drepper.
T3: Hypothesis docs · *The Debugging Book* · Beck, *TDD*.
T4: OWASP Top 10 · syft/grype/sigstore/SLSA · your Security-Guide.
T5: *Designing Data-Intensive Applications* · *Database Internals*.
T6: 3Blue1Brown · Karpathy *Let's build GPT* · Simon Willison · Anthropic docs.

## Cadence — 70/20/10
70% do (labs → one artifact/tier) · 20% retrieve (daily 10-min cards, weekly teach-back) · 10% read (one chapter/week). Interleave tiers every review. Quarterly skill-audit: teach 3 random concepts from a blank page.

**Leitner boxes** (Anki or index cards): a correct answer graduates a card to the next interval (1→3→7→14→30 d); a miss drops it to box 1. Interleave tiers in every review session — mixed decks beat blocked ones.

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →
- **Lesson →** a topic list isn't a curriculum; retrieval + spacing + mnemonics convert reading into skill. Answer each file, don't read it.
- **For future →** Jira epic `LEARN-PY` / `okf/decisions/` note, one sub-ticket per tier linked to its `.md` and its required artifact.
- **Automate it →** `just study` surfaces due Leitner cards + one drill; `just teach-back` prints a random concept to explain aloud.
- **Watch out for →** the fluency illusion — no struggle, no strengthening.
- **Post-mortem →** months 3/6/12: which tiers shipped artifacts? decks with >20% lapse (re-encode)? tier stalled 8+ weeks (split it)?

**Docs →** `conda-helpers/docs/learning/python-swe/00-master-index.md`. Cross-link from `learning-syllabus.md`.
