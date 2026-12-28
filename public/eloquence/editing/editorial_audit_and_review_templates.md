---
type: Reference
title: "Editorial Audit Diff Matrix & Peer-Review Verdict Templates (UK & EN)"
description: "Bilingual Ukrainian and English templates for the Universal Editorial Audit Diff Matrix (proofread/edit modes) and the Peer-Review Verdict Report (review mode)."
tags: [eloquence, editing, templates, audit-diff, peer-review, bilingual, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:52:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:52:00Z" }
stale_after: "2027-05-29"
ccm_layer: domain
tqr_version: "2026.11.29"
---

# Editorial Audit Diff Matrix & Peer-Review Verdict Templates (`UK` & `EN`)

Use these standardized templates whenever delivering `proofread`, `edit`, or `review` output under [universal_editing_proofreading_and_review.md](universal_editing_proofreading_and_review.md) and [target_adaptive_editing_matrix.md](target_adaptive_editing_matrix.md).

---

## 1. Universal Editorial Audit Diff Matrix (`UK` Template)

```markdown
## Matrytsya redaktsiynoho audytu (Audit Diff Matrix)

- **Nazva / Haslo:** <Nazva tekstu>
- **Tsilovyy format (Target):** <email | slack_messengers | social_media_post | article [general/specific/scientific] | book | research | ai_chat_response | speech | presentation | website [blog/essay/landing] | github_readme | rfc_adr_memo | docs_runbook>
- **Rezhym / Kontur:** <proofread | edit (Track 1: Spot-Edit / Track 2: Structural)>
- **Dynamika obsyahu:** <N_before> -> <N_after> sliv (<M_before> -> <M_after> znakiv iz probilamy; delta: <±X%>)
- **Porih dovzhyny rechennya (Target Ceiling):** <mean> sliv (fakt pislya pravky: <actual_mean> sliv; maks.: <actual_max>)

### Diahnostyka za 6 napryamamy

| Napryam audytu | Status | Klyuchovi vypravlennya ta obgruntuvannya |
| :--- | :--- | :--- |
| **1. Struktura y kohnityvnyy potik** | <OK / Vypravleno> | <Napr.: vyneseno BLUF u pershe rechennya; vidnovleno duhu C-C-C> |
| **2. Syntaksys i stylistyka** | <OK / Vypravleno> | <Napr.: rozbyto 3 perevantazheni rechennya (>35 sliv); zamineno pasyv na aktyv> |
| **3. orthography-2019, mylozvuchnist i kalky** | <OK / Vypravleno> | <Napr.: vypravleno u/v, i/y; usuneno kalky «pryymaty uchast», «na protyazi»> |
| **4. Faktchekinh i tsytuvannya** | <OK / Potrebuye ???> | <Napr.: zberezheno vsi daty y yakori [1]–[4]; nepidtverdzhenu tsyfru poznacheno ???> |
| **5. NPOV i kompensatsiya hiperbol** | <OK / Vypravleno> | <Napr.: zamineno «unikalnyy proryv» na zafiksovane znyzhennya latentnosti na 42 %> |
| **6. Typohrafika y formatuvannya** | <OK / Vypravleno> | <Napr.: normalizovano « », —/–, &nbsp; pered initsialamy y odynytsyamy> |

### Klyuchovi zminy (Before -> After)

| Lokatsiya | Bulo (Before) | Stalo (After) | Prychyna |
| :--- | :--- | :--- | :--- |
| <Rozd. 1, abz. 2> | <Tochna tsytata frahmenta do pravky> | <Tochna tsytata pislya pravky> | <Kalka / perevantazhene rechennya / Hype-to-Fact> |

### Vidkryti pytannya do avtora (`???`)

1. <Lokatsiya>: <Shcho same potrebuye pidtverdzhennya pershodzherelom abo utochnennya faktu>
```

---

## 2. Universal Editorial Audit Diff Matrix (`EN` Template)

```markdown
## Editorial Audit Diff Matrix

- **Document Title:** <Title>
- **Target:** <email | slack_messengers | social_media_post | article [general/specific/scientific] | book | research | ai_chat_response | speech | presentation | website [blog/essay/landing] | github_readme | rfc_adr_memo | docs_runbook>
- **Mode / Track:** <proofread | edit (Track 1: Spot-Edit / Track 2: Structural)>
- **Volume Delta:** <N_before> -> <N_after> words (<delta%>)
- **Sentence Ceiling:** Target mean <target_mean>, hard max <target_max> (post-edit mean: <actual_mean>, max: <actual_max>)

### Six-Dimension Audit Summary

| Audit Dimension | Status | Summary of Changes & Rationale |
| :--- | :--- | :--- |
| **1. Structure & Cognitive Flow** | <OK / Revised> | <e.g., Moved BLUF ask to sentence 1; aligned Topic->Action->Stress flow> |
| **2. Syntax & Sentence Cadence** | <OK / Revised> | <e.g., Split 4 bloated sentences; reduced subject-verb gap to <= 6 words> |
| **3. Grammar, Mechanics & Slop Removal** | <OK / Revised> | <e.g., Stripped LLM filler ("delve into", "robust") and pleonasms> |
| **4. Fact & Citation Integrity** | <OK / Needs ???> | <e.g., Preserved all empirical metrics and anchors; flagged unverified claim with ???> |
| **5. NPOV & Hype-to-Fact Compensation** | <OK / Revised> | <e.g., Replaced "blazingly fast" with measured p99 latency of 38 ms> |
| **6. Typography & Scannability** | <OK / Revised> | <e.g., Normalized curly quotes, en-dashes for ranges, and list parallelism> |

### Key Diffs (Before -> After)

| Location | Before | After | Rationale |
| :--- | :--- | :--- | :--- |
| <Sec. 2, Para 1> | <Original excerpt> | <Edited excerpt> | <Clutter cut / Active voice / Hype-to-Fact> |

### Open Author Questions (`???`)

1. <Location>: <Specific empirical detail, source, or owner requiring confirmation>
```

---

## 3. Peer-Review Verdict Report (`UK` Template)

Grounded in *Naukovi pratsi NBUV* and *Humanities Studies* publication ethics:

```markdown
## Ekspertnyy vysnovok retsenzenta (Peer-Review Verdict Report)

- **Rukopys:** <Nazva rukopysu>
- **Tsilove vydannya / Format:** <Zhurnal / Konferentsiya / RFC / Analitychnyy zvit>
- **Typ retsenzuvannya:** <Double-blind | Single-blind | Open | Transparent>
- **Deklaratsiya konfliktu interesiv (COI):** <Konflikt interesiv vidsutniy / Zayavleno: ...>

### Otsinka za 6 kryteriyamy

| Kryteriy | Otsinka (`1–5` abo `Zadovilno/Nezadovilno`) | Komentar retsenzenta |
| :--- | :--- | :--- |
| **1. Aktualnist i naukova novyzna** | <Otsinka> | <Obgruntuvannya vnesku ta zapovnenoyi prohalyny> |
| **2. Metodolohiya y vidtvoryuvanist** | <Otsinka> | <Adekvatnist metodiv, kontroliv, parametriv> |
| **3. Dokazova baza y korektnist tsytuvannya** | <Otsinka> | <Vidpovidnist vysnovkiv danym; pershodzherela> |
| **4. Struktura, lohika y movna yakist** | <Otsinka> | <Vidpovidnist nazvy/anotatsiyi zmistu; yasnist vykladu> |
| **5. Etyka publikatsiy i oryhinalnist** | <Otsinka> | <Vidsutnist oznak plahiatu (>= 80 %), korektna atrybutsiya> |
| **6. Vidpovidnist profilyu vydannya / formatu** | <Otsinka> | <Zbih tematyky ta obsyahu z vymohamy redaktsiyi> |

### Zauvazhennya, shcho potrebuyut obov'yazkovoho doopratsyuvannya (Major Revisions)

1. **[<Rozdil / Ryadky>]** <Opys metodolohichnoyi, lohichnoyi abo dokazovoyi prohalyny ta konkretnyy sposib yiyi usunennya.>

### Rekomendatsiyni ta tekhnichni zauvazhennya (Minor Revisions)

1. **[<Rozdil / Ryadky>]** <Utochnennya formulyuvan, posylan, tablyts chy typohrafiky.>

### Pidsumkove rishennya (Verdict)

- **Verdykt:** <Rekomendovano do publikatsiyi (Accept) | Doopratsyuvannya z neznachnymy pravkamy (Minor Revision) | Suttyeve doopratsyuvannya z povtornym retsenzuvannyam (Major Revision) | Vidkhyleno (Reject)>
- **Obgruntuvannya:** <2–4 rechennya neytralnoho, arhumentovanoho pidsumku bez personalnoyi krytyky avtora.>
```

---

## 4. Peer-Review Verdict Report (`EN` Template)

```markdown
## Peer-Review Verdict Report

- **Manuscript:** <Title>
- **Target Venue / Format:** <Journal / Conference / RFC / Research Report>
- **Review Model:** <Double-blind | Single-blind | Open | Transparent>
- **Conflict of Interest (COI) Declaration:** <None / Disclosed: ...>

### Six-Criterion Evaluation Rubric

| Criterion | Rating (`1–5` or `Pass/Needs Work`) | Reviewer Assessment |
| :--- | :--- | :--- |
| **1. Relevance & Novelty** | <Rating> | <Assessment of contribution and gap addressed> |
| **2. Methodology & Reproducibility** | <Rating> | <Adequacy of design, controls, and parameters> |
| **3. Evidence & Citation Integrity** | <Rating> | <Alignment between claims and data; primary-source rigor> |
| **4. Structural & Linguistic Clarity** | <Rating> | <Title/abstract alignment; C-C-C coherence; prose clarity> |
| **5. Publication Ethics & Originality** | <Rating> | <Originality check (>= 80%), proper attribution, zero COI> |
| **6. Venue / Target Scope Fit** | <Rating> | <Alignment with venue scope and length constraints> |

### Major Revisions (Blocking)

1. **[<Section / Lines>]** <Description of methodological, empirical, or logical flaw and required fix.>

### Minor Revisions (Non-Blocking)

1. **[<Section / Lines>]** <Clarifications, citation formatting, figure labels, or copyediting notes.>

### Formal Verdict

- **Verdict:** <Accept | Minor Revision | Major Revision | Reject>
- **Summary Rationale:** <2–4 sentences of objective, evidence-based synthesis with zero ad hominem remarks.>
```

---

## References

- Universal Editing Standard: [universal_editing_proofreading_and_review.md](universal_editing_proofreading_and_review.md)
- 13-Target Adaptive Matrix: [target_adaptive_editing_matrix.md](target_adaptive_editing_matrix.md)
- *Protses retsenzuvannya* — Naukovi pratsi NBUV (`archive/PROTsES RETsENZUVANNYa _ Naukovi pratsi Natsionalnoyi biblioteky Ukrayiny imeni V. I. Vernadskoho.md`)
- *Etyka publikatsiy* — *Humanities Studies* (`archive/Etyka publikatsiy _ Humanities Studies.md`)
