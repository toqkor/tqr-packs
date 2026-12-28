---
type: Runbook
title: "Diachronic Dictionary and Etymology Verification"
description: "Step-by-step verification protocol for Ukrainian historical lemmas, etymological chains, phraseological units, and corpus attestations across SUM-11, SUM-20, Hrinchenko, ESUM, GRAK, and ULIF."
tags: [linguistics, runbook, lexicography, etymology, sum-11, sum-20, esum, grak, ulif]
status: stable
generated: { by: "agent:sci-philology-elq", at: "2026-12-15T16:15:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: runbook
---

# Diachronic Dictionary and Etymology Verification

**Purpose:** Deterministic procedure for verifying historical Ukrainian lemmas, etymologies, and phrasemes before admitting them into `domain:linguistics` glossaries, `domain:editorial_corpus` encyclopedic articles, or `domain:eloquence` prose.

## 1. Pre-Checks & Read-Only Guards
1. Confirm target primary sources (`ukrainian_philology_converted_md/`, `eloquence_linguistics_converted_md/`, or archival scans) are treated as **read-only**.
2. Verify whether the term already exists in `tqr lexicon --corpus all lookup "<term>"`.
3. If querying local FTS5 indexes (`~/.local/share/tqr/indexes/science_library_fts.db`), open strictly with `?mode=ro` URI mode.

## 2. Five-Step Verification Sequence

### Step 1: Orthographic & Lemma Normalization
- Map the surface form to its canonical `SDM-2026` lemma while retaining the diplomatic/historical spelling in `attestation_form`.
- Run `tqr orthography check --file <draft> --profile strict-2026 --json` on modern commentary; never run `--fix` on historical quotations.

### Step 2: Synchrony & Recent Normative Check (`SUM-20` / `ULIF NASU`)
- Check `SUM-20` (`ULIF NASU`, `lcorp.ulif.org.ua`) for current normative meaning, grammatical tags, and stylistic qualifiers (`zast.`, `dial.`, `knyzhn.`).
- Compare against `SUM-11` (1970–1980) to detect Soviet-era semantic narrowing, omitted religious/national senses, or calqued prepositional government.

### Step 3: Classic & Vernacular Attestation (Hrinchenko & *HRAK*)
- Cross-check Hrinchenko’s *Slovar ukrayinskoyi movy* (1907–1909) for nineteenth-century vernacular attestation and regional distribution.
- Query *HRAK* (`uacorpus.org`, General Regionally Annotated Corpus of Ukrainian) across subcorpora (`1800–1933`, `1934–1990`, `1991–2026`) to verify real textual frequency and collocation stability.

### Step 4: Historical & Etymological Chain (`Tymchenko`, `SSUM`, `ESUM`)
- For `XIV–XVIII c.` attestations, locate the earliest witness in *Slovnyk staroukrayinskoyi movy XIV–XV st.* or Tymchenko’s *Istorychnyy slovnyk*.
- Trace phonetic and morphological evolution in `ESUM` (7 vols., ed. O. Melnychuk): record Proto-Slavic reconstruction (`*...`), loanword donor language, and documented intermediate reflexes. Reject folk-etymological claims lacking intermediate forms.

### Step 5: Phraseological & Valency Check (Bilonozhenko)
- If the entry is a multi-word expression, verify its canonical component set and syntactic government in Bilonozhenko’s *Slovnyk frazeolohizmiv ukrayinskoyi movy* (2003).
- Confirm that any proposed English or modern Ukrainian paraphrase preserves `SemR` truth conditions and register.

## 3. Pass/Fail Gate & Evidence Receipt
A verification passes only when the output record includes:
- `lemma_2026` + `diplomatic_attestation` (if historical);
- At least two independent dictionary/corpus witnesses (`SUM-20`/`ULIF`, `Hrinchenko`, `ESUM`, or `HRAK`);
- Explicit calque/drift status (`clean` | `soviet_calque_flagged` | `archaic_preserved`);
- `tqr orthography check --profile strict-2026` `diagnostics_count: 0` on all modern editorial prose.

## References
- [`ukrainian_historical_lexicography_and_phraseology.md`](../ccm/standards/ukrainian_historical_lexicography_and_phraseology.md)
- [`orthography_edition_arbitration_1808_to_2026.md`](../playbooks/orthography_edition_arbitration_1808_to_2026.md)
- [`UKRAINIAN_PHILOLOGY_AND_LEXICOGRAPHY_CATALOG.md`](../library/UKRAINIAN_PHILOLOGY_AND_LEXICOGRAPHY_CATALOG.md)
