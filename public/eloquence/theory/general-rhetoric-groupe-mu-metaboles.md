---
type: Reference
title: "General Rhetoric (Groupe mu): Four Metabole Classes & Deviation Matrix"
description: "Formal taxonomy of Groupe mu's General Rhetoric (Dubois et al.): zero degree vs deviation (ecart), four metabole classes (metaplasms, metataxes, metasememes, metalogisms) crossed with four logical operations."
tags: [eloquence, theory, groupe-mu, general-rhetoric, metaboles, tropes, elocutio, okf]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.03"
---

# Zahalna rytoryka Hrupy μ: systema metabol i matrytsya vidkhylen

**Stryzhen:** Kozhna rytorychna fihura ye vymiryuvanym vidkhylennyam (*écart*) vid «nulovoho stupenya» movlennya, shcho vynykaye na peretyni 4 rivniv movy y 4 elementarnykh lohichnykh operatsiy.

Lyezka hrupa μ (Zhak Dyubua, Fransis Edelin, Zhan-Mari Klinkenberh, Filip Minhe, Fransua Pir, Adelyino Trinon) u pratsi *Rhétorique générale* (Larousse, 1970; anhl. *A General Rhetoric*, 1981) zaminyla rozrizneni antychni spysky soten fihur yedynoyu alhebrayichnoyu tablytseyu **metabol**.

---

## 1. Nulovyy stupin (*Degré zéro*) y mekhanizm *Écart*

- **Nulovyy stupin** — neytralne, bukvalno odnoznachne, nemarkovane formulyuvannya v mezhakh konkretnoho zhanrovoho kodu (u tekhnichniy dokumentatsiyi nulovyy stupin — tse normatyv `ASD-STE100` abo `ISO 24495-1`).
- **Metabola** — navmysna transformatsiya (vidkhylennya *écart*) vid nulovoho stupenya, yaku adresat zdaten rozpiznaty y **vidnovyty (redukuvaty)** zavdyaky kontekstualnomu invariantu.
- **Kryteriy yakosty:** Yakshcho vidkhylennya ne redukuyetsya chytachem abo ne dodaye kohnityvnoho/emotsiynoho efektu (*ethos/pathos/logos*), tse ne fihura, a **shum** (stylistychna pomylka chy AI-klishe).

---

## 2. Matrytsya 4 klasiv metabol × 4 lohichni operatsiyi

Hrupa μ podilyaye metaboly na dva plany — **vyrazhennya** (fonetyka/morfolohiya ta syntaksys) i **zmistu** (semantyka slova ta lohika sudzhennya) — i skhreshchuye yikh iz chotyrma operatsiyamy:

| Klas metaboly | Riven movy | 1. Usichennya (*Suppression*) | 2. Dodavannya (*Adjonction*) | 3. Usichennya-Dodavannya (*Substitution*) | 4. Perestanovka (*Permutation*) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Metaplazmy** (*Métaplasmes*) | Morfolohiya, zvuk, hrafika | Afereza, synkopa, apokopa («tre» zamist «treba») | Proteza, epenteza, aliteratsiya, ryma | Arkhayizm, neolohizm, kalambur (*paronomaziya*) | Anahrama, metateza, palindrom |
| **Metataksy** (*Métataxes*) | Syntaksys rechennya | Elipsys, asyndeton (bezspoluchnykovist), zevhma | Polisyndeton, parenteza (vstavka), anafora, paralelizm | Sylepsys, anakoluf, rytorychnyy perekhid chasovoyi formy | Inversiya, hiperbaton, khiazm |
| **Metasememy** (*Métasémèmes*) | Leksychna semantyka (semy slova) | Synekdokha uzahalnyuvalna (rid zamist vydu), antonomaziya | Synekdokha zvuzhuvalna (chastyna zamist tsiloho) | Metafora (peretyn sem), metonimiya (sumizhnist), oksymoron | — *(semy vseredyni slova ne liniyni)* |
| **Metalohizmy** (*Métalogismes*) | Lohika sudzhennya y referent | Litota (navmysne prymenshennya), zamovchuvannya (*reticentia*) | Hiperbola, pleonazm, antyteza | Ironiya, alehoriya, evfemizm, paradoks | Lohichna inversiya, khronolohichnyy zsuv (*hysteron proteron*) |

---

## 3. Operatsiyne zastosuvannya v `domain:eloquence`

### Metasememy: yak vidriznyty tochnu metaforu vid porozhnoyi
Za Hrupoyu μ metafora pratsyuye yak **podviyna synekdokha**: vona vidkydaye nerelevantni semy dvokh ponyat i lyshaye spilnyy strukturnyy peretyn.
- **Slabka AI-metafora:** «Arkhitektura — tse zhyvyy hobelen mikroservisiv» (peretyn sem porozhniy; chytach ne bachyt mekhanizmu).
- **Tochna metafora (podviyna synekdokha):** «Cherha retrayiv bez bekpresheru — tse vuzka hreblya bez vodoskydu» (spilna sema: *nakopychennya tysku do raptovoho ruynuvannya*).

### Metataksy: keruvannya rytmom i naholosom (Axis 7 × Provost)
- **Elipsys ta asyndeton** pryskoryuyut temp u kulminatsiyi (`speech`, `social_media_post`): *«Pryyshov. Pobachyv. Zlamav prod.»*
- **Khiazm** (perestanovka `A-B / B-A`) fiksuye zapam'yatovuvanu tezu dlya *Memoria*: *«Ne pysaty, shchob zapovnyty storinku, a zapovnyuvaty storinku lyshe tym, shcho zminyuye rishennya»*.
- **Parenteza** dodaye avtorsku refleksiyu, ale ponad 2 vstavky na abzats ruynuyut liniynist chytannya.

### Metalohizmy: zakhyst vid epistemichnoyi shkody
- **Litota y ironiya** efektyvni v eseyistytsi (`article`, `speech`), ale **zaboroneni** v `docs_runbook`, `legal_forensic_brief` ta `encyclopedic_article`, de ironichna inversiya porushuye pryntsyp odnoznachnosti (maksyma Yakosti Hraysa).
- **Antyteza** — naysylnishyy strukturnyy metalohizm dlya prezentatsiynykh zaholovkiv (*Assertion-Evidence*) i pidsumkiv ADR.

---

## 4. Cheklist redaktora za Hrupoyu μ

1. Vyznachte **nulovyy stupin** tsilovoyi poverkhni (`docs_runbook` $\approx 0$ vidkhylen; `speech` / `article` — kontrolovani metataksy y metasememy).
2. Dlya kozhnoyi metafory perevirte **semantychnyy peretyn**: chy poyasnyuye vona mekhanizm, chy lyshe prykrashaye abzats?
3. Usunte **nekontrolovani metalohizmy** (vypadkovi hiperboly na kshtalt «revolyutsiynyy», «bezpretsedentnyy», «idealnyy»).
4. Perevirte **syntaksychnyy balans**: cherhuyte pryamyy poryadok sliv iz tochkovymy inversiyamy chy elipsysamy dlya variatyvnosti dovzhyny rechen (`stddev >= 2.5`).

---

## Dzherela

- Groupe μ (Dubois, J., Edeline, F., Klinkenberg, J.-M., Minguet, P., Pire, F., Trinon, H.). *A General Rhetoric* (Johns Hopkins University Press, 1981) — [Johns Hopkins University Press](https://www.press.jhu.edu/books/title/2984/general-rhetoric).
- Klinkenberg, Jean-Marie. *Précis de sémiotique générale* (De Boeck, 1996) — [Groupe μ bibliography (Université de Liège)](https://orbi.uliege.be/handle/2268/97015).
- Stanford Encyclopedia of Philosophy — [Aristotle's Rhetoric (Style & Metaphor)](https://plato.stanford.edu/entries/aristotle-rhetoric/).
