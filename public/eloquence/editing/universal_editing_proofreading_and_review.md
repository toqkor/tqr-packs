---
type: Rule
title: "Universal Editing, Proofreading & Peer-Review Standard"
description: "Target-adaptive standard governing proofread, edit, and review modes, Two-Track Spot-Editing vs Structural Reconstruction, Ukrainian Orthography-2019, euphony, typography, NPOV Hype-to-Fact compensation, and contrast with editorial_corpus-editor."
tags: [eloquence, editing, proofreading, peer-review, orthography-2019, typography, npov, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:52:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:52:00Z" }
stale_after: "2027-05-29"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# Universal Editing, Proofreading & Peer-Review Standard

This rule defines the universal editorial contract for `domain:eloquence` across all 13 communication targets (`email`, `slack_messengers`, `social_media_post`, `article`, `book`, `research`, `ai_chat_response`, `speech`, `presentation`, `website`, `github_readme`, `rfc_adr_memo`, `docs_runbook`). It synthesizes Ukrainian proofreading, literary editing, typography, and peer-review manuals (Kraynikova, Trishchuk, Rebriy, Zavhorodnya, Vlasyuk & Belzetskyy, Polkovenko, Simovych, Ukrayinskyy orthography 2019, DSTU 3582:2013, Pam'yatka redaktora editorial_corpus, NBUV, *Humanities Studies*) with target-adaptive craft.

---

## 1. Three Operational Modes (`proofread`, `edit`, `review`)

Select the mode explicitly before touching a draft. Never silently escalate `proofread` into `edit` without stating the Track escalation.

| Mode | Ukrainian Term | Primary Objective | Permitted Changes | Forbidden Actions |
| :--- | :--- | :--- | :--- | :--- |
| **`proofread`** | Korektura | Eliminate surface defects without altering voice, structure, or meaning. | Orthography-2019, punctuation, typos, euphony (`u/v`, `i/y`, `z/iz/zi`), typography (`« »`, `—`/`–`, `&nbsp;`), abbreviation norms (`DSTU 3582:2013`). | Rewriting sentences for style, reordering paragraphs, deleting authorial claims, altering citations. |
| **`edit`** | Redahuvannya | Maximize clarity, cognitive flow, target fit, and factual precision. | Track 1 spot-editing or Track 2 structural reconstruction, syntax compression, calque/pleonasm removal, active voice, NPOV Hype-to-Fact compensation. | Inventing facts/dates/metrics, deleting empirical data, breaking citation anchors `[1]` or URLs, imposing `editorial_corpus-editor` encyclopedic rules on non-editorial_corpus targets. |
| **`review`** | Retsenzuvannya | Deliver an objective, evidence-based verdict and actionable revision list without rewriting the manuscript. | Methodological critique, thesis-to-evidence audit, source/citation verification, ethical & COI checks, structured verdict (`Accept` / `Minor Revision` / `Major Revision` / `Reject`). | Direct silent text rewriting, ad hominem criticism, citation coercion, using unpublished manuscript data for personal research. |

---

## 2. Two-Track Contract: Spot-Editing vs. Structural Reconstruction

Every `edit` pass operates under one of two tracks, chosen by diagnosing the draft against [target_adaptive_editing_matrix.md](target_adaptive_editing_matrix.md):

1. **Track 1 — Surgical Spot-Editing (Tochkove neruynivne redahuvannya):**
   - **When to use:** The draft's macro-structure, thesis, and target register are already sound.
   - **Invariant:** Preserve `100%` of the author's empirical data (dates, measurements, proper nouns, terminology), voice, and citation anchors (`[1]`, footnotes, inline links).
   - **Scope:** Tighten bloated clauses, fix subject–verb distance, strip calques/pleonasms, normalize orthography and typography.

2. **Track 2 — Structural Reconstruction (Hlyboka strukturna rekonstruktsiya):**
   - **When to use:** Cosmetic fixes (quotes, dashes, typos) cannot rescue structural defects — e.g., buried BLUF/thesis, broken `Context -> Content -> Conclusion` (`C-C-C`) arc, syntactic pile-ups exceeding the target's sentence ceiling, heavy chancery prose (*kantselyaryt*), or pervasive LLM filler.
   - **Invariant:** Still preserve `100%` of verified empirical facts; mark missing evidence or ambiguous claims with `???` or `[verify: ...]` rather than fabricating replacements.
   - **Scope:** Reorder sections/paragraphs to match target anatomy, split overloaded sentences, convert passive evasion to active agency, and apply NPOV Hype-to-Fact compensation.

---

## 3. Ukrainian Orthography-2019 & Euphony (`u/v`, `i/y`, `z/iz/zi`)

All Ukrainian-language output must conform to the 2019 edition of *Ukrayinskyy orthography* (Postanova KMU № 437):

- **Key 2019 lexical norms:**
  - Unshifted `[j]` in loanwords: `proyekt`, `proyektsiya`, `trayektoriya`, `foye`, `pleyer`, `mayetok`.
  - Prefixes `vitse-`, `eks-`, `mini-`, `maksi-`, `kontr-`, `top-`, `veb-` written together without a hyphen (`vitseprem'yer`, `eksministr`, `miniprohrama`, `vebsayt`).
  - `piv` written separately with nouns in the genitive singular (`piv hodyny`, `piv Kyyeva`, `piv yabluka`), except lexicalized wholes (`pivostriv`, `pivkulya`, `pivnich`).
  - Standard feminitives (`profesorka`, `doslidnytsya`, `redaktorka`, `dyrektorka`) when referring to women in professional/academic roles.
  - `svyashchennyk` (with `-nn-`).
- **Euphony (Mylozvuchnist):**
  - **`u` / `v`:** Use `u` after a consonant, at the start of a sentence before a consonant, and before `v`, `f`, or consonant clusters `lv`, `khv`, `zv`, `sv`, `tv`, `dv` (`u Lvovi`, `u khvylynu`, `u fokusi`). Use `v` between vowels and after a vowel before a consonant other than `v/f/...` (`bula v Kyyevi`, `prochytaty v knyzi`).
  - **`i` / `y`:** Use `i` between consonants, after a pause, and before `y, ye, yu, ya, yi` (`knyha i yabluko`). Use `y` after a vowel before a consonant (`chytaty y pysaty`).
  - **`z` / `iz` / `zi`:** Use `z` before vowels and single non-sibilant consonants (`z avtorom`); `iz` before sibilants `z, s, ts, ch, sh, shch` or difficult clusters (`iz zapysom`); `zi` before consonant clusters beginning with a sibilant (`zi shkoly`, `zi Lvova`).

---

## 4. Zero Calques, Pleonasms & LLM Slop

Eliminate semantic noise and unnatural phrasing in both Ukrainian and English:

| Language | Banned Calque / Pleonasm / Slop | Why It Fails | Canonical Replacement |
| :--- | :--- | :--- | :--- |
| `UK` | `pryymaty uchast`, `na protyazi` (chasu), `virna vidpovid`, `sliduyuchyy`, `danyy`, `spivpadaty`, `yavlyatysya`, `miropryyemstvo` | Russian syntactic/lexical calques | `braty uchast`, `protyahom`, `pravylna vidpovid`, `nastupnyy`, `tsey`, `zbihatysya`, `buty / stanovyty`, `zakhid` |
| `UK` | `vilna vakansiya`, `pam'yatnyy suvenir`, `preyskurant tsin`, `pershyy debyut`, `spilna spivpratsya` | Pleonasm (redundant modifier) | `vakansiya`, `suvenir`, `preyskurant`, `debyut`, `spivpratsya` |
| `UK` | `slid zaznachyty, shcho`, `yak vidomo`, `na sohodnishniy den`, `zdiysnyuvaty analiz` | Chancery/metatext padding (*kantselyaryt*) | Delete preamble; use direct active verb (`analizuvaty`) |
| `EN` | `delve into`, `tapestry`, `leverage`, `synergy`, `robust`, `game-changer`, `testament to` | Generic LLM/corporate filler | `inspect`, `use`, `fit`, `reliable`, or cite concrete metric |
| `EN` | `It is important to note that`, `In today's fast-paced world` | Throat-clearing delay | Start directly with the claim or constraint |

---

## 5. Typography & Micro-Formatting (`« »`, `—`/`–`, `&nbsp;`)

- **Quotation marks:**
  - Ukrainian prose: outer guillemets `«...»`, inner `„...“` (`«orthography „Naukovoyi dumky“»`).
  - English prose: typographic curly quotes `“...”` and `‘...’`. Reserve straight `"` and `'` strictly for code blocks, CLI commands, and JSON/YAML.
- **Dashes and hyphens:**
  - **Em-dash (`—`):** Definition, apposition, or parenthetical break (`Redahuvannya — tse...`). Spaced in Ukrainian (` — `); unspaced or spaced consistently per house style in English.
  - **En-dash (`–`):** Numeric, date, page, and spatial ranges without spaces (`1914–1918`, `s. 12–18`, `Kyyiv–Lviv`).
  - **Hyphen (`-`):** Compound words and prefixes (`naukovo-populyarnyy`, `10-richnyy`).
- **Non-breaking spaces (`&nbsp;` / U+00A0):**
  - Between initials and surname (`T. S. Kraynikova`, `O. V. Rebriy`).
  - Between abbreviations and numbers/nouns (`m. Kyyiv`, `s. 45`, `tabl. 2`, `2026 r.`).
  - Between numbers and units/percent (`20 %` in Ukrainian; `15 kh`, `100 ms`).
  - Before an em-dash in Ukrainian prose to prevent an orphan dash at the start of a wrapped line.

---

## 6. NPOV & Hype-to-Fact Compensation

In analytical, technical, and scholarly targets (`article`, `research`, `book`, `rfc_adr_memo`, `docs_runbook`, `github_readme`), unsubstantiated praise destroys credibility:

1. **Strip empty superlatives:** Remove *«vydatnyy»*, *«henialnyy»*, *«unikalnyy»*, *«revolyutsiynyy»*, *«revolutionary»*, *«blazingly fast»*, *«industry-leading»*.
2. **Compensate with empirical anchors:** Every deleted evaluative adjective must be replaced by a verifiable fact — a benchmark delta (`p99 reduced from 420 ms to 38 ms`), award, citation count, institutional role, or primary-source date.
3. **Target calibration:** For `speech` and `social_media_post`, controlled rhetorical emphasis (anaphora, contrast, vivid imagery) is permitted, but fabricated statistics or unverifiable claims remain strictly banned.

---

## 7. Peer-Review Protocol (`review` Mode)

Grounded in *Naukovi pratsi NBUV*, *Humanities Studies*, *V. Pryntsypy retsenzuvannya*, and *spubl.com.ua*:

1. **Review Models:** Support `Double-blind` (author and reviewer anonymized), `Single-blind`, `Open`, and `Transparent` peer review.
2. **Six Evaluation Criteria:** (a) Relevance & novelty, (b) Methodology & reproducibility, (c) Evidence & citation integrity, (d) Structural & linguistic clarity, (e) Ethical & anti-plagiarism compliance (`>= 80%` originality; conflict-of-interest disclosure), (f) Target/journal scope fit.
3. **Actionable Separation:** Divide comments into **Major Revisions** (blocking logical, empirical, or methodological flaws) and **Minor Revisions** (clarity, citations, typography), each anchored to a section or line range.
4. **Ethical Guardrails:** Zero personal attacks on the author; zero citation coercion; strict confidentiality of unpublished findings.

---

## 8. Contrast with `editorial_corpus-editor` (Encyclopedic Specialist vs. Universal)

`domain:eloquence/editing` is **universal across 13 targets**; `editorial_corpus-editor` is a **specialized encyclopedic pipeline** for editorial_corpus / e-editorial_corpus. Never conflate the two:

| Dimension | `editorial_corpus-editor` (editorial_corpus / e-editorial_corpus Specialist) | `domain:eloquence/editing` (Universal 13-Target) |
| :--- | :--- | :--- |
| **Scope** | Exclusively editorial_corpus print & e-editorial_corpus portal articles (`Schema 2.x / 3.x`). | All 13 targets (`email`, `slack_messengers`, `speech`, `rfc_adr_memo`, `article`, `book`, `research`, etc.). |
| **Sentence Ceiling** | Optimal `<= 30` words; context range `20–50`; hard max `50` words. | Target-adaptive (`12–16` words for `slack_messengers`/`presentation` up to `24–28` mean for `research`/`book`). |
| **Structure & Headings** | Mandatory editorial_corpus rubrication if body `> 1,000` chars with spaces; `[napovnyty rubryku]` markers. | Target-specific anatomy (BLUF for `email`, `C-C-C` / IMRaD for `research`, Problem-Decision-Consequences for `rfc_adr_memo`). |
| **Sources & Citations** | Strict ban on other encyclopedias (Wikipedia, EIU, ESU, Britannica), textbooks, and conference abstracts; mandatory 3-level DSTU 8302:2015 bibliography. | Target-adaptive: primary/peer-reviewed sources for `research`/`article`, reproducible traces/links for `rfc_adr_memo`/`docs_runbook`, conversational attribution for `speech`. |
| **Personalia & Geography** | Taboo on nationality adjectives (*«anhliyskyy ekonomist»*); dual historical-modern geocoding; Ernst matrix. | Standard natural-language attribution; nationality adjectives permitted where idiomatic and accurate. |
| **Portal Markup** | MediaWiki `{{lang-*}}`, `[[Katehoriya:...]]`, italicizing only editorial_corpus headwords. | Clean Markdown, plain text, HTML, or LaTeX matched to the target medium. |

---

## When NOT to Use

- **editorial_corpus / e-editorial_corpus encyclopedia articles:** Route directly to `editorial_corpus-editor` (`Schema 2.x/3.x`, DSTU 8302:2015, MediaWiki portal rules).
- **Greenfield drafting from scratch:** Use the target's authoring rules in [../targets/_index.md](../targets/_index.md) first, then run `edit` or `proofread` as a second pass.
- **Code review or security auditing:** Use software engineering review tools; `eloquence/editing` covers prose, documentation, and scholarly manuscripts, not source code logic.

---

## Pre-Send Quality Checklist

- [ ] Was the operational mode (`proofread`, `edit`, or `review`) explicitly honored without silent scope creep?
- [ ] Were all empirical facts, dates, metrics, and citation anchors preserved (or marked `???` if unverified)?
- [ ] Do sentence length, rhetorical register, and citation rigor match the target row in [target_adaptive_editing_matrix.md](target_adaptive_editing_matrix.md)?
- [ ] For Ukrainian text: are Orthography-2019, euphony (`u/v`, `i/y`, `z/iz/zi`), zero calques/pleonasms, `« »`, `—`/`–`, and `&nbsp;` verified?
- [ ] Were all empty superlatives stripped or compensated with verifiable facts (NPOV Hype-to-Fact)?

---

## References

- Kraynikova T. S. — *Korektura* (`627027295-Kraynykova-KORREKTURA.md`)
- Trishchuk O. V. — *Redahuvannya* (`trishchuk_pidruchnyk.md`)
- Rebriy O. V. — *Osnovy teoriyi redahuvannya* (`archive/Osnovy teoriyi redahuvannya_Rebriy O.V..md`)
- Zavhorodnya L. V. — *Osnovy literaturnoho redahuvannya ta korektury* (`Zavhorodnya_L._V._Osnovy_literaturnoho_redahuvannya.md`)
- Vlasyuk A. I., Belzetskyy R. S. — *Osnovy redahuvannya, korektury ta verstky tekhnichnykh tekstiv* (`enp-osnovy-red-kor-ta-verstky-tekh-tekstiv-belzetskyi.md`)
- *Ukrayinskyy orthography* (2019) (`ukr.-orthography-2019_3.md`) & DSTU 3582:2013 (`archive/DSTU_3582_2013 Skorochennya sliv ukrayinskoyu movoyu.md`)
- *Protses retsenzuvannya* — Naukovi pratsi NBUV (`archive/PROTsES RETsENZUVANNYa _ Naukovi pratsi Natsionalnoyi biblioteky Ukrayiny imeni V. I. Vernadskoho.md`)
- *Etyka publikatsiy* — *Humanities Studies* (`archive/Etyka publikatsiy _ Humanities Studies.md`)
