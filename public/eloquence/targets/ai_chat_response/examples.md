---
type: Reference
title: "AI Chat Response — Pre-2022 Gold-Standard Exemplars & Rewrite Lab"
description: "Pre-AI clarity exemplars and bilingual EN/UK before/after rewrite exercises for concise technical chat responses."
tags: [eloquence, targets, ai_chat_response, examples, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: domain
tqr_version: "2026.11.29"
---

# AI Chat Response — Pre-2022 Gold-Standard Exemplars & Rewrite Lab

## Pre-2022 Gold-Standard Exemplars

### Exemplar 1: Kernighan & Ritchie — *The C Programming Language* (1978 / 1988)

> "The only way to learn a new programming language is by writing programs in it. The first program to write is the same for all languages: Print the words `hello, world`."

**Why it works:** Zero preamble, concrete imperative, immediate verifiable action, 32 words total across two sentences.

### Exemplar 2: PLAIN — *Federal Plain Language Guidelines* (2011)

> "Write for your reader, not yourself. Put the most important information first. Use active voice and short sentences. Omit unnecessary words."

**Why it works:** Each sentence is a standalone rule in active imperative mood, 24 words total, zero hedging.

### Exemplar 3: NASA SP-7084 — *Grammar, Punctuation, and Capitalization* (Mary K. McCaskill, 1990)

> "Technical writing must be clear, concise, and unambiguous. A modifier should stand as close as possible to the word it modifies so the reader cannot misread the relationship."

**Why it works:** States the principle, gives the exact mechanical rule, and explains the failure mode in 29 words.

---

## Before / After Rewrite Lab

### English (`EN`)

**Before (AI Slop — 76 words):**
> Great question! It is definitely worth noting that when you are working with Python's `subprocess` module, invoking a subshell via a string command can introduce significant security vulnerabilities, such as command injection. Let's delve into how you can safely execute external commands! Simply pass a list of string arguments directly to `subprocess.run()` without enabling the shell. I hope this helps you build a more secure application!

**After (Pre-AI Craft — 29 words):**
> Pass a `list[str]` directly to `subprocess.run()` with shell mode disabled (the default). Enabling a subshell invokes `/bin/sh` and exposes the call to command injection (CWE-78):
>
> ```python
> subprocess.run(["git", "status", "--short"], check=True)
> ```

### Ukrainian (`UK`)

**Before (AI Slop — 68 sliv):**
> Chudove zapytannya! U suchasnomu sviti rozrobky prohramnoho zabezpechennya nadzvychayno vazhlyvo zaznachyty, shcho vykorystannya vbudovanoho odnoryadkovoho vyklyku interpretatora dlya skladnykh bahatoryadkovykh skryptiv mozhe stvoryuvaty zayvi problemy z ekranuvannyam lapok i chytabelnistyu. Davayte rozhlyanemo, yak krashche tse zrobyty! Prosto zberezhit vash kod u okremyy fayl i zapustit yoho cherez interpretator. Spodivayusya, tse stane vam u pryhodi!

**After (Pre-AI Craft — 26 sliv):**
> Zapyshit lohiku u fayl u `scratch/` i zapustit yoho bezposeredno cherez interpretator:
>
> ```bash
> python3 scratch/check.py
> ```
>
> Tse usuvaye pomylky ekranuvannya lapok i robyt zapusk vidtvoryuvanym.
