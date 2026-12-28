---
type: Reference
title: "Methodology — Forensic Rhetoric, Legal Plain Language & Art of Dispute"
description: "Operational methodology combining Attic/Roman forensic Status Causae, S. Povarnin's Art of Dispute, A. Koni's judicial ethics, Reiser/Baranov textual forensics, and ISO 24495-2:2025 plain legal communication."
tags: [eloquence, methodology, forensic, dispute, status-causae, povarnin, koni, iso-24495-2, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-15T10:50:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: methodology
x-tqr-version: "2027.01.03"
---

# Metodolohiya sudovoyi rytoryky, mystetstva sporu ta yurydychnoyi yasnosti

**Spine:** Sudovyy chy arbitrazhnyy tekst peremahaye ne emotsiynym tyskom, a zaliznoyu poslidovnistyu: **fiksatsiya *Status Causae* -> perevirenyy faktazh (*Narratio*) -> sylohistychne dovedennya (*Confirmatio*) -> chesne sprostuvannya (*Refutatio*) + zakhyst vid sofizmiv Povarnina -> yasnyy vyklad za ISO 24495-2:2025**.

---

## 1. Arkhitektura dokazovoho sporu (6-krokovyy protokol)

1. **Diahnostyka typu sporu (S. Povarnin):** Vyznachte rezhym oponenta (poshuk istyny, perekonannya tretoyi storony chy erystychna borotba) do pershoyi repliky ([`../logic/povarnin-art-of-dispute-and-eristics.md`](../logic/povarnin-art-of-dispute-and-eristics.md)).
2. **Blokuvannya *Status Causae* (Kvintilian / A. Koni):** Chitko vidokremte pytannya faktu (*Coniectura*), pravovoyi kvalifikatsiyi (*Finitio*), vypravdannya/proportsiynosti (*Qualitas*) i protsedury/pidsudnosti (*Translatio*).
3. **Rozpodil tyaharya dovedennya (*Onus Probandi*):** Zafiksuyte, yaki fakty vzhe bezspirni, a yaki maye dovesty storona-initsiator.
4. **Tekstolohichna y ekspertna perevirka dzherel (S. Reyser × A. Baranov):**
   - Perevirte avtentychnist i povnotu tsytovanykh dokumentiv (vidsutnist vyrvanykh iz kontekstu frahmentiv);
   - Rozmezhuyte veryfikovani **tverdzhennya pro fakty** y **otsinni sudzhennya**;
   - Vyyavit prykhovani presupozytsiyi v tezakh oponenta ([`../editing/textology-paleography-and-forensic-attribution.md`](../editing/textology-paleography-and-forensic-attribution.md)).
5. **Pobudova *Confirmatio* i *Refutatio*:**
   - Spochatku podayte nezalezhni dokazovi liniyi, pryv'yazani do pronumerovanykh dodatkiv (`[Dodatok A, s. 3]`);
   - U *Refutatio* zrobit stratehichnu postupku za nesuttyevymy obstavynamy (pryyom A. Koni dlya posylennya *ethos*), a todi rozbyyte vyrishalnu posylku oponenta;
   - Dlya perekhresnoho dopytu dotrymuytesya 10 zapovidey I. Yanhera ta F. Vellmana (lyshe navidni zapytannya, vidpovid na yaki vidoma napered; zhodnoho «odnoho zayvoho zapytannya» — `ELQ-R016..R019`).
6. **Oformlennya za ISO 24495-2:2025:** Perekonaytesya, shcho rishennya/vymoha vyneseni na pochatok, zaholovky vidobrazhayut sut sporu, umovni vymohy podani strukturovanymy spyskamy, a stroky y diyi — odnoznachni.

---

## 2. Matrytsya intehratsiyi v ekosystemu TQR

| Zadacha | Tsilova poverkhnya / Instrument | Obov'yazkovi pravyla |
| :--- | :--- | :--- |
| Sudova zayava, arbitrazhne zaperechennya, komplayens-memo | [`../targets/legal_forensic_brief/README.md`](../targets/legal_forensic_brief/README.md) | `ELQ-R002`, `ELQ-R013..R036`, `ELQ-R134`, `ELQ-R157..R164` |
| Perekhresni debaty ahentiv | `rostra`, `parliamentary-debate` | *Dissoi logoi* (Protahor), nezminnist tezy (Povarnin) |
| Audyt konfliktnoho tekstu pered publikatsiyeyu | `eloquence-engine audit`, `target_linter.py --target legal_forensic_brief` | Fakt vs. otsinka (Baranov), `ELQ-R133`, `ELQ-R135` |

## When NOT to Use

Ne perenoste zmahalnu sudovu rytoryku u druzhni notatky (`personal_note`), vnutrishni retrospektyvy psykholohichnoyi bezpeky abo epideyktychni promovy vdyachnosti.

## References

- [`../targets/legal_forensic_brief/README.md`](../targets/legal_forensic_brief/README.md)
- [`../logic/povarnin-art-of-dispute-and-eristics.md`](../logic/povarnin-art-of-dispute-and-eristics.md)
- [`../editing/textology-paleography-and-forensic-attribution.md`](../editing/textology-paleography-and-forensic-attribution.md)
- [`../rhetoric_canons/attic-forensic-hispanic-and-kyivan-traditions.md`](../rhetoric_canons/attic-forensic-hispanic-and-kyivan-traditions.md)
- [`../practices_and_examples/EX-09-forensic-defense-koni-status-causae.md`](../practices_and_examples/EX-09-forensic-defense-koni-status-causae.md)
- [`../practices_and_examples/EX-11-iso24495-plain-legal-rewrite.md`](../practices_and_examples/EX-11-iso24495-plain-legal-rewrite.md)
