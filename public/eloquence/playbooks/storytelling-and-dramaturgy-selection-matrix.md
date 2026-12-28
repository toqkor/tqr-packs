---
type: Playbook
title: "Storytelling & Dramaturgy Selection Matrix Playbook"
description: "Decision playbook for selecting the right narrative or argument structure (Dicks 5-Second Moment, Duarte Sparkline, McKee Value-Charge, Snyder 15-Beat, Minto SCQA, Chubbuck Objective, Aristotle Poetics) by surface, time budget, and audience resistance."
tags: [eloquence, playbook, storytelling, dramaturgy, selection-matrix, sparkline, scqa, mckee, dicks, okf]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.03"
---

# Pleybuk vyboru modeli storitelinhu y dramaturhiyi

**Stryzhen:** Nevidpovidnist dramaturhichnoyi modeli byudzhetu uvahy ruynuye sylnu ideyu: 15-bitna skhema zadushyt dopys na 180 sliv, a 5-sekundnyy anekdot ne vtrymaye 40-khvylynnu dopovid chy knyhu.

---

## 1. Holovna matrytsya vyboru za byudzhetom, poverkhneyu y oporom audytoriyi

| Byudzhet sliv / chasu | Poverkhnya (`Axis 4`) | Stan audytoriyi | Optymalna model | Choho NE braty |
| :--- | :--- | :--- | :--- | :--- |
| `85–220` sliv (`30–60 s` chytannya) | `social_media_post`, `email` | Kholodna strichka, vysokyy skrol-porih | **Metyu Diks (*5-Second Moment*)**: kontrast Pochatku y Kintsya + 1 stsena z fizychnoyu detallyu | Povnu peredistoriyu proyektu, tryaktni vstupy |
| `200–600` sliv (`2–4 khv`) | `executive_brief`, `rfc_adr_memo` | Defitsyt chasu, skeptychnyy kerivnyk | **Barbara Minto (SCQA + Piramida BLUF)**: rishennya v pershykh 2 ryadkakh, dali `Evidence -> Mechanism` | «Zahadku» z vidkladenym vysnovkom u kintsi |
| `700–2,600` sliv (`5–18 khv`) | `speech` (TED / konferentsiya), `presentation` | Zatsikavlena zala, zmishanyy dosvid | **Nensi Duarte (*Sparkline*) + Robert Makki (*Value-Charge Turn*)**: ostsylyatsiya *Shcho ye* $\leftrightarrow$ *Shcho mozhe buty* + 2–3 povoroty zaryadu | Sukhu khronolohiyu reliziv bez napruhy |
| `1,500–4,500` sliv (`7–20 khv` chytannya) | `article`, `website` (lonhrid) | Fakhivets abo vdumlyvyy chytach | **Aristotel (*Peripeteia + Anagnorisis*) + Makki (*The Gap*)**: paradoks $\rightarrow$ khybna hipoteza $\rightarrow$ rozryv ochikuvannya $\rightarrow$ vidkryttya mekhanizmu | Marketynhovyy pitch abo perelik bulitiv bez prychynnosti |
| `3,000–25,000` sliv / hlava | `book`, seriya eseyiv | Vysoka investytsiya uvahy, dovhyy horyzont | **Bleyk Snayder (15 bitiv, adaptovani pid non-fikshn) + Makki (Scene Value Turn)**: arka knyhy + lokalnyy povorot u kozhniy hlavi | Monotonni «ohlyadovi» rozdily bez konfliktu idey |
| Zhyva vzayemodiya (`1:1`, panel, perehovory) | `dialogue`, `negotiation`, `debate_qa` | Aktyvnyy opir abo vysoki emotsiyni stavky | **Ivana Chabbak (*Scene Objective + Obstacles*) + Rodzhers / Bom**: yasna meta stseny + aktyvne slukhannya + *Steelman* | Zazdalehid zavchenyy monoloh bez zvorotnoho zv'yazku |

---

## 2. Derevo shvydkoyi marshrutyzatsiyi (4 pytannya za 30 sekund)

```mermaid
flowchart TD
    Q1{"Need an immediate decision from a busy executive?"} -- Yes --> MINTO["Minto Pyramid (BLUF + SCQA)"]
    Q1 -- No --> Q2{"Is the budget <= 250 words?"}
    Q2 -- Yes --> DICKS["Matthew Dicks (5-Second Moment + Opposite Opening)"]
    Q2 -- No --> Q3{"Is it a live speech or keynote (5-45 min)?"}
    Q3 -- Yes --> DUARTE["Duarte Sparkline + McKee Turns + Chubbuck Objectives"]
    Q3 -- No --> Q4{"Is it a book chapter or deep longform (> 1,500 words)?"}
    Q4 -- Yes --> MCKEE["Aristotle + McKee Value-Charge + Snyder Macro-Arc"]
    Q4 -- No --> GAP["McKee Gap Pattern (Expectation -> Break -> Insight)"]
```

---

## 3. Protokol perevirky «chy tse vzahali istoriya?» (Test Makki × Diksa)

Pered napysannyam chernetky dayte vidpovid na 4 binarni pytannya:

1. **Chy ye konkretnyy aktor u chasi y prostori (khronotop Bakhtina)?** Yakshcho heroy — «industriya» abo «suchasni komandy», tse teza, a ne istoriya.
2. **Chy ye rozryv mizh ochikuvannyam i realnistyu (*The Gap*)?** Yakshcho heroy planuvav A i spokiyno otrymav A — istoriyi nemaye; tse zvit pro vykonanu robotu.
3. **Chy zminyvsya tsinnisnyy zaryad (`+` $\leftrightarrow$ `-`)?** Zafiksuyte zaryad na vkhodi i zaryad na vykhodi (napryklad, *nadmirna vpevnenist* $\rightarrow$ *vtrata doviry* $\rightarrow$ *perevirena dystsyplina*).
4. **Chy pratsyuye povorot na odnu naskriznu nytku (`<= 15` sliv)?** Yakshcho povorot kumednyy, ale vede vbik vid holovnoyi ideyi — zberezhit yoho dlya inshoho tekstu.

---

## 4. Typovi pomylky y shvydka korektsiya

| Antypatern | Symptom u chernettsi | Tochkove vypravlennya |
| :--- | :--- | :--- |
| **Khronika («i potim… i potim…»)** | Abzatsy zv'yazani chasom, a ne prychynoyu | Zaminit zv'yazky mizh abzatsamy na *«ale»* ta *«tomu»* (metod Pixar / T. Parkera) |
| **Lektsiya v ekspozytsiyi** | Pershi 40% tekstu — vyznachennya y istoriya pytannya | Pochnit *in medias res* iz momentu zboyu abo paradoksu; vyznachennya vstavte lyshe todi, koly chytach pro noho «zapytaye» |
| **Heroy bez slipoyi plyamy (*Hamartia*)** | Avtor vid pochatku mav ratsiyu, a vsi navkolo pomylyalysya | Pokazhit vlasne khybne prypushchennya do povorotu; tse pidsylyuye *Ethos* ta doviru (*Vir Bonus*) |
| **Zayva moral u kintsi** | Poyasnennya ochevydnoho vysnovku na 2 abzatsy pislya kulminatsiyi | Zrizhte final do 1–2 tochnykh rechen, zalyshyvshy chytachevi prostir dlya vlasnoho vidkryttya |

---

## Dzherela

- Minto, Barbara. *The Pyramid Principle: Logic in Writing and Thinking* — [Pearson catalog](https://www.pearson.com/en-gb/subject-catalog/p/pyramid-principle-the-logic-in-writing-and-thinking/P200000003835).
- Duarte, Nancy. *Resonate* — [Duarte Sparkline overview](https://www.duarte.com/resources/books/resonate/).
- McKee, Robert. *Story* — [McKee Story reference](https://mckeestory.com/books/story/).
- Dicks, Matthew. *Storyworthy* — [New World Library](https://www.newworldlibrary.com/BookDetails/tabid/64/SKU/83948/Default.aspx).
