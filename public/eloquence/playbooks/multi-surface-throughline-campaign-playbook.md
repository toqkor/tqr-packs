---
type: Playbook
title: "Multi-Surface Throughline Campaign Playbook"
description: "Playbook for transcoding a single verified throughline (<= 15 words) across research, speeches, articles, social micro-stories, GitHub READMEs, and executive briefs without voice drift, duplication, or register collapse."
tags: [eloquence, playbook, throughline, multi-surface, campaign, voice-dna, repurposing, okf]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.03"
---

# Pleybuk bahatopoverkhnevoyi kampaniyi navkolo odniyeyi naskriznoyi nytky

**Stryzhen:** Odna perevirena ideya (`Throughline <= 15` sliv) ne kopiyuyetsya «Ctrl+C / Ctrl+V» mizh kanalamy, a **perekodovuyetsya** pid binarnyy kod audytoriyi, byudzhet uvahy y zhanrovyy kontrakt kozhnoyi poverkhni.

Tsey pleybuk rozshyryuye 3-poverkhnevu vkhidnu voronku (`domains/eloquence/workflows/inbound_executive_storytelling_funnel.md`) na povnyy spektr poverkhon `domain:eloquence v3.5.0` zi zberezhennyam avtorskoho holosu (`personas/contributor`).

---

## 1. Arkhitektura «Yadro Istyny $\rightarrow$ 6 Poverkhon»

Kozhna kampaniya startuye z odnoho **Kanonichnoho paketa istyny** (fakty, vymiry, pershodzherela, 1 naskrizna teza), shchob unyknuty dreyfu tsyfr i superechnostey mizh kanalamy:

```mermaid
flowchart LR
    CORE["Canonical Truth Packet (Throughline <= 15 words + Verified Metrics + Primary Sources)"]
    CORE --> S1["1. research / rfc_adr_memo (Full proof & architecture)"]
    CORE --> S2["2. github_readme (Executable Quickstart & benchmark)"]
    CORE --> S3["3. speech + presentation (18-min Sparkline + Assertion-Evidence)"]
    CORE --> S4["4. article / website (Longform narrative & mechanism)"]
    CORE --> S5["5. social_media_post (3-5 micro-stories, 600-1150 chars)"]
    CORE --> S6["6. executive_brief / email (1-page BLUF decision ask)"]
```

---

## 2. Matrytsya perekoduvannya rehistriv (bez kolapsu zhanru)

Perenesennya tekstu na novu poverkhnyu vymahaye zminy **trokh parametriv**: binarnoho kodu adresata (za Lumanom), struktury dovedennya ta rytmu rechen (`stddev`):

| Poverkhnya | Tsilovyy rehistr (`personas/contributor`) | Byudzhet dovzhyny | Dominantna struktura | Rytm (`stddev`) | Holovnyy zaboronenyy pryyom |
| :--- | :--- | :--- | :--- | :---: | :--- |
| `research` / `rfc_adr_memo` | `scientific_research` | `800–6,000` sliv | IMRaD abo Nygard ADR / Amazon 6-pager | `>= 2.5–3.0` | Reklamni epitety, emotsiyni hachky zamist metodu |
| `github_readme` | `popular` / inzhenernyy | `300–1,800` sliv | Problema $\rightarrow$ 3-komandnyy Quickstart $\rightarrow$ Benchmark $\rightarrow$ Arkhitektura | `>= 1.5` | Dovhyy filosofskyy vstup do vstanovlennya |
| `speech` + `presentation` | `popular` / oratorskyy | `1,500–2,600` sliv + `10–18` slaydiv | Duarte Sparkline + Assertion-Evidence (`<= 12` sliv/zaholovok) | `>= 3.0` | Chytannya tekstovykh slaydiv iz ekrana |
| `article` / `website` | `pop_science` | `1,200–3,500` sliv | Paradoks $\rightarrow$ Rozryv ochikuvannya $\rightarrow$ Mekhanizm $\rightarrow$ Vysnovok | `>= 2.5–3.0` | Stiny tekstu `> 95` sliv bez pidzaholovkiv i skhem |
| `social_media_post` | `blog_social` | `85–220` sliv (`600–1,150` symvoliv) | Diks 5-Second Moment + 1 praktychnyy vysnovok + m'yake posylannya | `>= 2.5` | Khvastoshchi, klikbeytni spysky, AI-shablony |
| `executive_brief` | `popular` / dilovyy | `200–600` sliv | Minto BLUF: Rishennya $\rightarrow$ Ryzyk/ROI $\rightarrow$ Nastupnyy krok | `>= 1.8` | Poyasnennya tekhnichnykh detaley do oholoshennya suti rishennya |

---

## 3. Poryadok rozhortannya kampaniyi (4 khvyli)

### Khvylya 1 — Zazemlennya dokaziv (Tyzhden 1)
1. Stvorit abo veryfikuyte bazovyy artefakt (`research`, `rfc_adr_memo` abo `github_readme` iz vidtvoryuvanym benchmarkom).
2. Zafiksuyte **Truth Packet**: tochni chysla, versiyi, posylannya na dzherela y `Throughline <= 15` sliv.

### Khvylya 2 — Hlybokyy naratyv i vystup (Tyzhden 2)
1. Na osnovi Truth Packet pidhotuyte flahmansku stattyu (`article`/`website`) abo dopovid (`speech` + `presentation`), spyrayuchys na `runbooks/keynote-and-speech-production-runbook.md`.
2. Perevirte ukrayinsku versiyu cherez `orthography` ta `eloquence-ukrainian-euphony`, anhliysku — cherez `eloquence-voice-ghostwriter` (bez zmishuvannya z `ASD-STE100` u naratyvnykh zhanrakh).

### Khvylya 3 — Atomizatsiya na mikroistoriyi (Tyzhni 3–4)
Rozbyyte flahmanskyy material na **3–5 avtonomnykh mikroistoriy** (`social_media_post`), kozhna z yakykh maye **vlasnyy** 5-sekundnyy povorot, a ne prosto «anons novoyi statti»:
- Dopys 1: **Pomylka / Paradoks** (moment, koly intuyitsiya pidvela).
- Dopys 2: **Mekhanizm / Skhema** (odna chysta vizualna diahrama z korotkym poyasnennyam).
- Dopys 3: **Chyslovyy kontrast** (Do $\rightarrow$ Pislya z chesnymy mezhamy metodu).
- Dopys 4: **Urok dlya praktyky** (1 pravylo, yake chytach mozhe zastosuvaty sohodni).

### Khvylya 4 — Synkhronizatsiya, audyt i retrospektyva
1. Prozhenit kozhen artefakt cherez profilnyy linter `target_linter.py --target <slug>` ta `tqr eloquence audit`.
2. Perevirte perekhresni posylannya (inbound-mistky vedut vid mikroistoriy do flahmanskoho artefaktu y repozytoriyu).
3. Onovit treker publikatsiy (`domains/leadership/playbooks/publication_progress_tracker.md`) ta zafiksuyte, yakyy kut podachi dav naykrashchyy yakisnyy vidhuk (dyskusiyi, zapyty, tsytuvannya).

---

## 4. Pravylo antysamopovtoru (Kontrakt kozhnoyi poverkhni)

Yakshcho lyudyna prochytala vash `social_media_post`, a potim vidkryla `article` i `github_readme`, vona **ne povynna** natraplyaty na identychno skopiyovani abzatsy:
- `social_media_post` daye **lyudskyy moment i zapytannya**;
- `article` daye **prychynnyy mekhanizm i kontrpryklady**;
- `github_readme` daye **komandy zapusku y arkhitekturnyy kontrakt**;
- `executive_brief` daye **tsinu rishennya, ryzyk i varianty vyboru**.

---

## Dzherela

- Schwartz, Eugene M. *Breakthrough Advertising* (Awareness Stages framework) — [Copyblogger archive on awareness levels](https://copyblogger.com/customer-awareness/).
- Heath, Chip & Heath, Dan. *Made to Stick* (SUCCESs model) — [Heath Brothers resources](https://heathbrothers.com/books/made-to-stick/).
- Anderson, Chris. *TED Talks: The Official TED Guide to Public Speaking* — [TED Speaker Resources](https://www.ted.com/participate/organize-a-local-tedx-event/tedx-organizer-guide/speakers-program/prepare-your-speaker).
