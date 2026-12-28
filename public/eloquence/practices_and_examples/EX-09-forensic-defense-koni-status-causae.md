---
type: Reference
title: "EX-09: Forensic Defense & Status Causae Transformation (A. Koni × Quintilian)"
description: "Worked Before -> Diagnosis -> After transformation of an emotional legal rebuttal into a disciplined forensic defense anchored on Status Causae (Coniectura + Finitio), verified exhibits, and Koni's ethical ethos."
tags: [eloquence, examples, forensic, status-causae, koni, legal_forensic_brief, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-15T10:45:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: L2
x-tqr-version: "2027.01.03"
---

# EX-09: Sudovyy zakhyst i fiksatsiya *Status Causae* (A. Koni × Kvintilian)

**Surface:** `legal_forensic_brief` · **Genus:** *Iudiciale* · **Canons:** *Inventio* (*Status Causae*), *Dispositio*, *Vir Bonus* · **Rules:** `ELQ-R002`, `ELQ-R013..R024`, `ELQ-R134`.

---

## 1. Do pravky (Before — emotsiyne zaperechennya bez fiksatsiyi stryzhnya sporu)

> «Obvynuvachennya absolyutno bezpidstavne y nespravedlyve! Nash inzhener rokamy sumlinno pratsyuvav na pidpryyemstvi, usi kolehy yoho povazhayut, i ochevydno, shcho vin nikoly b ne dopustyv navmysnoho vytoku danykh. Oponent namahayetsya zrobyty z noho tsapa-vidbuvayla, shchob prykhovaty vlasni upravlinski provaly. Prosymo nehayno vidkhylyty tsi absurdni vymohy.»

### Diahnostyka khyb

1. **Plutanyna *Status Causae*:** Zamist perevirky faktu (*Coniectura*) i pravovoyi kvalifikatsiyi (*Finitio*) tekst odrazu tikaye v moralnu kharakterystyku (*Qualitas*) i ataku na motyvy oponenta («chytannya v sertsyakh» za Povarninym).
2. **Nul pryv'yazky do dokaziv:** Zhodnoyi daty, zhurnalu dostupu, normy dohovoru chy indeksu dodatka (`ELQ-R134`).
3. **Pafosni prykmetnyky zamist faktiv:** *«absolyutno bezpidstavne»*, *«ochevydno»*, *«absurdni»* pidryvayut sudovyy *ethos* (A. Koni: strymanist perekonuye sud sylnishe za kryk).

---

## 2. Pislya pravky (After — *Status Causae* + dvotrekovyy faktazh + *Refutatio*)

> **Stryzhen sporu (*Status Causae*):**
> 1. **Fakt (*Coniectura*):** Chy zdiysnyuvav vidpovidach vyvantazhennya bazy kliyentiv 14.03.2026 o 22:14 UTC?
> 2. **Kvalifikatsiya (*Finitio*):** Chy pidpadaye avtomatychna synkhronizatsiya rezervnoyi kopiyi pid «neavtoryzovanu peredachu tretim osobam» za p. 7.2 Uhody pro konfidentsiynist?
>
> **Vstanovleni fakty (*Narratio*):**
> - 14.03.2026 o 22:14 UTC oblikovyy zapys `svc-backup` initsiyuvav planove shyfrovane kopiyuvannya do vnutrishnoho skhovyshcha `s3://corp-vault-eu` (`[Dodatok B, zhurnal SIEM, s. 4]`).
> - Osobystyy oblikovyy zapys vidpovidacha ne mav aktyvnoyi sesiyi VPN u promizhku 19:05–08:10 UTC (`[Dodatok V, vytyah VPN-shlyuzu, s. 1]`).
>
> **Sprostuvannya arhumentu zayavnyka (*Refutatio*):**
> Zayavnyk slushno vkazuye, shcho skrypt rezervnoho kopiyuvannya buv zadeployenyy vidpovidachem 02.02.2026 (fakt ne zaperechuyetsya). Prote: (a) zapusk skryptu zatverdzheno tiketom `CHG-412` kerivnykom bezpeky (`[Dodatok H]`), i (b) trafik ne zalyshav perymetr korporatyvnoyi merezhi (`[Dodatok B, s. 5]`). Otzhe, vidsutni obydvi obov'yazkovi oznaky porushennya p. 7.2 — neavtoryzovanist diyi ta peredacha tretiy storoni.
>
> **Vysnovok (*Peroratio*):** Za vidsutnistyu skladu porushennya za p. 7.2 Uhody proshu vidmovyty v zadovolenni vymohy pro dystsyplinarne styahnennya.

---

## 3. Chomu transformatsiya pratsyuye

- **Vyhrash na postuptsi (pryyom A. Koni):** Vyznannya bezspirnoho faktu (avtorstvo skryptu) myttyevo pidvyshchuye doviru do zakhystu y vidrizaye oponentu prostir dlya zaperechen.
- **Sylohistychna chitkist:** Obydva elementy normy p. 7.2 sprostovano pervynnymy zhurnalamy bez zhodnoho otsinnoho epiteta.

## References

- [`../targets/legal_forensic_brief/README.md`](../targets/legal_forensic_brief/README.md)
- [`../logic/povarnin-art-of-dispute-and-eristics.md`](../logic/povarnin-art-of-dispute-and-eristics.md)
- [`../methodologies/forensic-rhetoric-and-dispute-art.md`](../methodologies/forensic-rhetoric-and-dispute-art.md)
