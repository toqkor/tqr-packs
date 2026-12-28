---
type: Playbook
title: "Orthography Edition Arbitration (1808 to 2026)"
description: "Decision playbook for arbitrating historical Ukrainian orthographies (Maksymovychivka, Kulishivka, Drahomanivka, Zhelekhivka, Kharkiv 1928, Soviet 1933–1993, and State Standard 2019/2026) in editions and corpora."
tags: [linguistics, playbook, orthography, orthography, maksymovychivka, kulishivka, zhelekhivka, kharkiv-1928, sdm-2026]
status: stable
generated: { by: "agent:sci-philology-elq", at: "2026-12-15T16:15:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: playbook
---

# Orthography Edition Arbitration (`1808` to `2026`)

**Scope:** Resolve conflicts between historical Ukrainian spelling systems and the active State Language Standard (*Ukrayinskyy orthography*, 2019 edition; enforced as `SDM-2026` §§ 1–168 from 28.03.2026) when ingesting archival texts, preparing editorial_corpus articles, or building corpora.

## 1. Historical Orthography Matrix (`1808–2026`)

| Era / System | Key Markers | Typical Texts | Arbitration Policy |
| :--- | :--- | :--- | :--- |
| **Pre-modern / *Yaryzhka* & *Maksymovychivka* (`1808–1850s`)** | Etymological `ô`, `ê`, `û`, `` at word end, `y`, `ye` | Maksymovych (1827), *Rusalka Dnistrovaya* (1837, partial phonetic), early Shevchenko prints | Preserve in diplomatic witness; transcribe to `SDM-2026` in reading editions with apparatus note. |
| ***Kulishivka* (`1856–1870s`)** | Phonetic `i` for `ye`, `ye`, `g`, `’` / `` separation, `o` | P. Kulish *Zapysky o Yuzhnoy Rusy*, *Osnova* (1861–1862) | Keep phonetic stems; map `` apostrophe-role -> typographic `’` (`U+2019`) in normalized layer. |
| ***Drahomanivka* (`1870s–1880s`)** | Radical phonetic `j` (*joho*, *svitja*), no `yi`/`ye`/`yu`/`ya` | M. Drahomanov Geneva prints, early Franko/Pavlyk | Retain in historical/textological citations; convert `j`+vowel to `ya/yu/ye/yi` in modernized editions. |
| ***Zhelekhivka* (`1886–1922`)** | Separate `yi` vs `i`, `g`, `-sya` detached (*robyt sya*), `` before `s` | *Ruska hramatyka* (Smal-Stotskyi & Gartner, 1893), Galician press, NTSH | Merge detached `-sya` -> `-sya` verb suffix and normalize soft `s` in `SDM-2026` reading layer. |
| **Kharkiv (*Skrypnykivka*, `1928`)** | `g` in loanwords, `l` -> `l` (*klyasa*, *lyampa*), `th` -> `t` (*eter*, *katedra*), `-y` genitive (*radosty*) | 1928–1932 academic editions, *VUAN* dictionaries | Preserve authentic `1928` prints in facsimile/diplomatic layer; note optional `SDM-2026` variants (*eter/efir*, *kafedra/katedra*, *-y/-i*). |
| **Soviet (`1933 / 1946 / 1960 / 1990 / 1993`)** | Removal of `g` (1933–1990), mandatory `f` for `th`, `proekt` | `SUM-11`, Soviet textbooks and press | Reintroduce `g` where etymologically required; apply `SDM-2026` (`proyekt`, `piv-` separate, `top-` / `mini-` prefix rules). |
| **State Standard (`2019 / SDM-2026`)** | Active standard (§§ 1–168, effective 28.03.2026): `proyekt`, `piv` separate, feminine nouns, variant `t/f`, `au/av` | All new TQR, editorial_corpus, and Eloquence deliverables | **Canonical target** for all newly authored and modernized text (`tqr orthography check --profile strict-2026`). |

## 2. Arbitration Decision Tree

1. **Is the text a primary historical witness (`oryhinal`, archival scan, diplomatic edition)?**
   - **Yes:** Freeze the witness as `read-only`. Do NOT apply `tqr orthography --fix`. Store only metadata and glosses in `SDM-2026`.
   - **No:** Proceed to Step 2.
2. **Is it a direct quotation inside a modern analytical or editorial_corpus article?**
   - **Yes:** Keep diagnostic historical forms (*radosty*, *lyampa*, *robyt sya*) intact inside quotation marks if they carry philological or stylistic weight; otherwise modernize punctuation (`’` U+2019, `—`) and note the edition basis.
   - **No (modern editorial prose or modernized reading edition):** Normalize deterministically to `SDM-2026`.
3. **Are `SDM-2026` dual-variant forms present (*audytoriya/avdytoriya*, *efir/eter*, *radosti/radosty*)?**
   - Pick **one** variant per document/corpus (`L_cyc = 1` rule — never mix both variants in the same file). Default to the primary standard form unless the style profile (`academic` / `historical`) explicitly locks the alternate variant.

## 3. Verification Commands
```bash
tqr orthography check --file <path> --profile strict-2026 --json
tqr orthography fsm --text "<sample>" --json
```

## References
- [`old_ukrainian_and_baroque_textology.md`](../ccm/standards/old_ukrainian_and_baroque_textology.md)
- [`ukrainian_historical_lexicography_and_phraseology.md`](../ccm/standards/ukrainian_historical_lexicography_and_phraseology.md)
- [`agent_instructions_linguistics.md`](../methodologies/agent_instructions_linguistics.md)
