---
type: Reference
title: "Methodology — Discourse Analysis, Semiotics & Meaning-Text Paraphrasing"
description: "Operational methodology uniting Niklas Luhmann's systems theory of communication, semiotics and discourse analysis (Losev, Phillips & Jorgensen), Groupe mu general rhetoric, and Igor Mel'cuk's Meaning-Text Theory."
tags: [eloquence, methodology, discourse, semiotics, luhmann, melchuk, groupe-mu, meaning-text, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-15T10:50:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: methodology
x-tqr-version: "2027.01.03"
---

# Metodolohiya dyskurs-analizu, semiotyky ta teoriyi «Zmist ↔ Tekst»

**Spine:** Komunikatsiya vidbuvayetsya lyshe todi, koly adresat syntezuye **informatsiyu, povidomlennya y rozuminnya** (N. Luman). Poyednuyuchy dyskurs-analiz, zahalnu rytoryku Hrupy μ ta leksychni funktsiyi I. Melchuka, redaktor keruye znachennyam, freyminhom i tropamy bez vtraty faktolohichnoyi tochnosti.

---

## 1. Chotyry analitychni shary

1. **Systemnyy shar (Niklas Luman — teoriya sotsialnykh system):**
   - Komunikatsiya — ne «peresylannya paketa danykh», a tryyednist selektsiy: *informatsiya* (shcho obrano z mozhlyvoho) + *povidomlennya* (yak i navishcho skazano) + *rozuminnya* (yak adresat rozriznyv pershe vid druhoho).
   - Kozhna funktsionalna pidsystema (nauka, pravo, biznes, media) pratsyuye na vlasnomu binarnomu kodi (*istyna/khyba*, *pravo/nepravo*, *prybutok/zbytok*, *nove/stare*). Pomylka rehistru v `domain:eloquence` chasto ye zitknennyam nesovmisnykh systemnykh kodiv.
2. **Semiotyko-dyskursyvnyy shar (O. Losyev; L. Fillips i M. Yorhensen):**
   - Analizuyte ne lyshe slovnykove znachennya slova (*denotat*), a y symvolichne navantazhennya, prykhovani presupozytsiyi, nominalizatsiyi, shcho khovayut diyacha (*«rishennya bulo ukhvaleno»*), ta mezhi dyskursu (shcho podayetsya yak «pryrodna norma»).
3. **Rytoryko-metabolichnyy shar (Hrupa μ / *Rhétorique générale*):**
   - Kozhna fihura movy ye kontrolovanym vidkhylennyam (metaboloyu) u 4 ploshchynakh: *metaplazmy* (fonetyka/hrafika), *metataksemy* (syntaksys), *metasememy* (semantyka: metafora, metonimiya, synekdokha), *metalohizmy* (lohika vyslovlyuvannya: ironiya, hiperbola, litota).
   - Pereviryayte kozhen trop: chy pidsylyuye vin mekhanizm poyasnennya, chy prosto maskuye porozhnechu?
4. **Leksyko-syntaksychnyy shar (I. Melchuk — Meaning-Text Theory × I. Aleksyeyeva):**
   - Rozdilyayte invariantnu propozytsiyu (zmist) i poverkhnevi leksychni funktsiyi (`Oper1`, `Magn`, `Func0`, `Real1`, `Conv21`), shchob perepysuvaty teksty chystoyu ukrayinskoyu chy anhliyskoyu movoyu bez kalok i bez vtraty faktiv.

---

## 2. Operatsiynyy tsykl redahuvannya ta perekladu (5 krokiv)

1. **Identyfikuyte systemnyy kod audytoriyi (Luman):** Yakyy kryteriy pryymannya diye dlya chytacha (`research` -> falsyfikovanist; `legal_forensic_brief` -> norma y dokaz; `executive_brief` -> ryzyk i ROI)?
2. **Audyt dyskursyvnykh prypushchen:** Vytyahnit na poverkhnyu prykhovani ahenty (khto same vykonav diyu?) i prykhovani otsinky, zamaskovani pid fakty.
3. **Zafiksuyte semantychnyy invariant (`protect_terms`):** Skladit spysok terminiv, chysel, dat, zaperechen i umovnykh obmezhuvachiv, yaki zaboroneno zminyuvaty.
4. **Perekoduyte poverkhnevu formu cherez MTT (`Oper1`/`Magn`/`Conv21`):** Usunte kantselyaryzmy, pasyvni rozshchepleni prysudky y perekladatski kalky ([`../linguistics/translation-training-and-lexical-functions.md`](../linguistics/translation-training-and-lexical-functions.md)).
5. **Veryfikuyte invariantnist i movnu chystotu:** Zapustit `tqr eloquence preserve`, `tqr orthography check --profile strict-2026` ta `eloquence-engine audit`.

---

## When NOT to Use

Ne zastosovuyte metalohizmy (ironiyu, litotu, hiperbolu) chy metaforychni metasememy u formalnykh instruktsiyakh (`docs_runbook`), kontrolnykh yurydychnykh formulyuvannyakh (`ISO 24495-2`) ta entsyklopedychnykh definitsiyakh editorial_corpus (`encyclopedic_article`).

## References

- [`../linguistics/translation-training-and-lexical-functions.md`](../linguistics/translation-training-and-lexical-functions.md) — Treninh Aleksyeyevoyi ta tablytsya leksychnykh funktsiy Melchuka.
- [`../practices_and_examples/EX-12-melchuk-lexical-functions-paraphrase.md`](../practices_and_examples/EX-12-melchuk-lexical-functions-paraphrase.md) — Pratsyuyuchyy pryklad MTT-perefrazuvannya.
- [`agent_instructions_eloquence.md`](agent_instructions_eloquence.md) — Holovna metodolohiya domenu.
