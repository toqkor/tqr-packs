---
type: Skill
name: asd-ste100
title: "Asd Ste100"
description: "Write or rewrite technical English with ASD-STE100 Issue 9 Simplified Technical English rules: one meaning per word, active voice, simple tenses, one instruction per sentence. Use for SDD specs, task descriptions, tool descriptions, error messages, system prompts, API contracts, "
status: draft
tags: [tqr, skill, linguistics]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Simplified Technical English (ASD-STE100 Issue 9)

Use this skill for any text that an AI agent, downstream compiler, translation pipeline, or human operator must understand with **zero follow-up questions** and **zero structural ambiguity**.

STE removes the two primary failure modes of technical communication:
1. **Words with multiple meanings** (e.g., confusing "close the valve" with "the valve that is close").
2. **Sentences with multiple possible grammatical structures** (e.g., complex subordinate clauses, dangling modifiers, nested noun clusters).

---

## 🎯 When to Use This Skill

* Writing or reviewing **SDD artifacts** (`spec.md`, `tasks.md`, `plan.md`).
* Authoring **agent prompts**, tool schemas, error messages, and inter-agent messages.
* Reviewing PR descriptions, architecture decision records (ADRs), or technical guides for clarity.
* Eliminating fluff, synonym rotation, and convoluted sentence grammar.

---

## ⚙️ Operating Modes

### 1. Strict Mode
* **Scope:** Machine-executed instructions, tool parameters, API error strings, SDD tasks, and CLI commands.
* **Rules:**
  * Maximum **20 words per procedural sentence**.
  * Exactly **one instruction per sentence**.
  * Mandatory **active voice and imperative mood**.
  * Strictly **one word = one meaning** (no synonym rotation).
  * No noun clusters longer than 3 nouns.

### 2. STE-Flavored Mode
* **Scope:** READMEs, architecture summaries, pull request descriptions, technical rationale.
* **Rules:**
  * Sentence length limit: maximum **25 words**.
  * Retains natural engineering vocabulary while enforcing active voice and clear syntactic boundaries.
  * Eliminates passive constructions, hollow filler phrases, and convoluted nested clauses.

---

## 🛡️ Critical Invariant: "Hedges Are Content"

* Words of uncertainty (*may*, *might*, *could*, *is likely to*, *sometimes*) express the author's **confidence level**.
* Confidence is content.
* **Never upgrade an author's hypothesis or hedge into a definitive fact during rewriting.**
* If the source says *"This configuration may cause a timeout,"* do NOT rewrite it as *"This configuration causes a timeout."* Instead write: *"This configuration can cause a timeout."*

---

## 🔄 Execution Process

1. **Select Mode:** Identify whether the context requires `Strict` or `STE-Flavored`.
2. **Parse Meaning:** Understand the complete functional requirement before modifying any sentence.
3. **Walk Sentence by Sentence:** Flag violations (sentence length, passive voice, noun stacking, synonym variation).
4. **Rewrite & Preserve Invariants:** Apply STE rules while preserving all technical facts, IDs, and hedges.
5. **Format Diff:** When requested or when reviewing existing files, output the before/after comparison table:

| Original Sentence | STE Rewrite | Rule Applied |
| :--- | :--- | :--- |
| *Original complex line* | *Clean STE line* | *e.g. Max 20 words / Active voice* |

---

## 🧰 Automated Verification

Run the bundled structural linter or the context-gated `eloquence` / `tqr` STE-100 verifier:

```bash
python3 scripts/ste_lint.py <path/to/file.md>
tqr eloquence ste100 --file <path/to/file.md> --target docs_runbook --language en
eloquence-engine ste100 --file <path/to/file.md> --target docs_runbook --enforce-context-gate --json
```

---

## 🔗 Context-Gated Bridge to Eloquence (`eloquence-architect` & `eloquence-engine`)

`asd-ste100` operates inside `eloquence-architect` as a **strictly context-gated technical sub-profile** (`resolve_ste100_policy` in `eloquence-engine v2.1.0`):
- **Activates (`Strict` <= 20 words):** `docs_runbook` or `engineering_it` + `instruct_guide` (`language="en"`).
- **Activates (`STE-Flavored` <= 25 words):** `rfc_adr_memo`, `github_readme`, or `ai_chat_response` in technical/pedagogical domains (`language="en"`).
- **Automatically Suppressed:** `speech`, `presentation`, `book`, `article`, `social_media_post`, `personal_note`, `email`, `executive_brief`, `legal_forensic_brief`, `scientific_reviewer` manuscripts (route to `eloquence-scientific-manuscript`), live `dialogue`/`negotiation`, and all non-English locales (`uk` -> `eloquence-plain-language-ia`, `de`, `ja`, etc.).

## When NOT to Use

- Do **not** apply ASD-STE100 to literary or non-English prose, speeches, keynotes, storytelling, personal notes, marketing copy, or live negotiation scripts — route those to `eloquence-architect`, `eloquence-voice-ghostwriter`, `eloquence-persuasive-copy`, and `publishing-craft`.
- Do **not** apply STE-100 to machine wire payloads (`.quipu`, `.qloom`, `.ContextCodec`, `JSON-RPC`, `SQL`).

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TQRClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run asd-ste100` / `tqr eloquence ste100`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
