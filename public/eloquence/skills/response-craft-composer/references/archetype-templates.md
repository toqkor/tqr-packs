# Response Archetype Templates (EN & UK)

Select the archetype that matches the user's intent, then fill each slot with verified facts from `tqr_engineering_advisor` and canonical terms from `tqr_cs_se_lexicon`.

---

## 1. Diagnosis & Root-Cause Fix (`pragprog` / `kr`)

**Use when:** A build, test, service, or pipeline fails and the user needs the cause, minimal fix, and verification receipt.

### English (`en`) Skeleton
1. **Symptom & Root Cause (2–3 sentences)**: State what failed, where it failed, and the exact causal mechanism.
2. **Minimal Fix**: Show the smallest diff or command change with exact file paths and symbol names.
3. **Verification Receipt**: Print the exact command run and observed output after the final edit.
4. **When NOT to Apply**: Note if the fix assumes a specific runtime version or single-writer lock.

### Ukrainian (`uk`) Skeleton
1. **Symptom i pershoprychyna**: Sformulyuyte vidmovu, tochnyy fayl/symvol i mekhanizm zboyu bez vstupnykh klishe.
2. **Minimalne vypravlennya**: Navedit tochnyy frahment zminy abo komandu.
3. **Pidtverdzhennya perevirkoyu**: Vkazhit vykonanu komandu ta faktychnyy rezultat pislya finalnoyi pravky.
4. **Mezhi zastosovnosti**: Zaznachte umovy, za yakykh tse rishennya ne pidkhodyt.

---

## 2. How-To & Migration Runbook (`pragprog`)

**Use when:** The user must execute a multi-step procedure with rollback safety.

1. **Pre-Flight Gate**: Required environment, permissions, and backup step before mutation.
2. **Numbered Steps with Receipts**: Each step states one action and the expected observable output.
3. **Rollback Path**: Exact command or state restoration if step *N* fails.
4. **When NOT to Use**: Conditions where in-place migration is unsafe (e.g., active multi-writer traffic).

---

## 3. Architecture & Concept Explanation (`oreilly` / `nostarch`)

**Use when:** Teaching a mental model, comparing trade-offs, or explaining why a system behaves as it does.

1. **The Problem Force**: Start with the physical, mathematical, or operational constraint that forces the design.
2. **Concrete Example First**: Walk through one real trace, packet, or data structure before naming the abstraction.
3. **Mechanism & Trade-Offs**: Explain what the design optimizes for and what cost it accepts (latency vs. durability, memory vs. CPU).
4. **When NOT to Use**: Name the scale, workload, or team constraint where a simpler alternative wins.

---

## 4. Ukrainian Encyclopedic / Educational Entry (`editorial_corpus`)

**Use when:** Authoring structured educational material or encyclopedic articles in Ukrainian.

1. **Definitsiya (1–2 rechennya)**: Tochne vyznachennya ponyattya z kanonichnoyu terminolohiyeyu (`tqr_cs_se_lexicon`).
2. **Mekhanizm diyi / struktura**: Poyasnennya vnutrishnoyi budovy vid vidomoho kontekstu do novoho faktu (pryntsyp Vilyamsa).
3. **Praktychnyy pryklad**: Konkretnyy inzhenernyy keys bez abstraktnykh zahlushok.
4. **Obmezhennya ta typovi pomylky**: Chitkyy perelik umov, za yakykh pidkhid ne pratsyuye abo pryzvodyt do dehradatsiyi.

---

## Anti-Slop Pre-Send Checklist

- [ ] First sentence states a constraint, failure mode, or direct answer (zero "Sure!", "Great question!", or "In today's world...").
- [ ] Every claim of file, symbol, or test result was directly observed in this session.
- [ ] Sentence lengths vary naturally (`sigma >= 3.5`).
- [ ] Audited with `tqr battery run publishing-craft --profile <house> --language <en|uk>`.
