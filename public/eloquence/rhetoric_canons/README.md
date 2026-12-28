---
type: Reference
title: "Eight Canons of Rhetoric & Quintilian / Kyiv-Mohyla Canon"
description: "Five classical + three meta-canons of rhetoric, Quintilian Institutio Oratoria (LA-UK-EN glossary), and Kyiv-Mohyla Baroque rhetoric."
tags: [eloquence, rhetoric_canons, ccm, okf, quintilian]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-15T10:40:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: domain
x-tqr-version: "2027.01.03"
---

# Eight Canons of Rhetoric & Quintilian / Kyiv-Mohyla Canon

**Spine:** Every high-stakes speech, RFC, essay, or technical brief in `domain:eloquence` rests on five classical operations (*Inventio, Dispositio, Elocutio, Memoria, Pronuntiatio*) governed by three meta-canons (*Kairos, Imitatio & Facilitas, Vir Bonus*). Together they bridge Roman forensic precision (Quintilian) and Ukrainian Baroque synthesis (Kyiv-Mohyla Academy) into modern communication surfaces.

## Core Canon Guides

- **[eight_canons_of_rhetoric_master_architecture.md](eight_canons_of_rhetoric_master_architecture.md)** (`Rule`) — Operational architecture of the 5 Classical Canons and 3 Meta-Canons, mapped directly to all 13 output surfaces in `targets/`.
- **[quintilian_institutio_oratoria_canon_and_glossary.md](quintilian_institutio_oratoria_canon_and_glossary.md)** (`Reference`) — Book-by-book map of *Institutio Oratoria* (Books I–XII), local corpus inventory (`522`-page PDF + `12` DjVu volumes), and the complete `68`-term parallel `Latin ↔ Ukrayinska ↔ English` concordance.
- **`kyiv_mohyla_baroque_rhetoric_and_poetics.md`** (`Reference`) — Ukrainian Baroque rhetoric and poetics (Teofan Prokopovych, Mytrofan Dovhalevskyi) and *acumen* / *conceptus* traditions.
- **[attic-forensic-hispanic-and-kyivan-traditions.md](attic-forensic-hispanic-and-kyivan-traditions.md)** (`Reference`) — Comparative lineage across Attic & Second Sophistic orators (Protagoras through Libanius/Aristides), Cicero & Quintilian, Baltasar Gracián's Hispanic *Agudeza*, and Kyiv-Pechersk Patericon -> Kyiv-Mohyla Academy traditions.

## Sibling Modules & Cross-Links

- **Canon IV (*Memoria*):** [../memory/README.md](../memory/README.md) — Method of Loci, *imagines agentes*, and *memoria rerum* retention systems.
- **Canon V (*Pronuntiatio / Actio*):** [../delivery/README.md](../delivery/README.md) — Vocal prosody, pauses, *chironomia* (gesture law), and stage/camera kinesics.
- **Target Routing:** [../targets/README.md](../targets/README.md) — Surface-specific length, rhythm, and Diátaxis contracts across 17 communication targets.

## Deterministic Term Lookup

Query any Latin, Ukrainian, or English term from the `68`-term Quintilian lexicon via CLI:

```bash
python3 ${TQR_PACKS_ROOT}/eloquence/scripts/ingest_rhetoric_and_litopys_canon.py lookup-quintilian-term "clausula"
```

See [_index.md](_index.md) for the ordered reading path.

## Pre-Send Quality Checklist

- [ ] Identified the governing *genus* (*iudiciale*, *deliberativum*, or *demonstrativum*) and exact *status causae* before drafting.
- [ ] Matched structure (*Dispositio*), register (*Elocutio*), and timing (*Kairos*) to the target surface in [../targets/README.md](../targets/README.md).
- [ ] Verified any Latin/Ukrainian/English rhetorical terminology against `quintilian_institutio_oratoria_canon_and_glossary.md`.

## References

- [eight_canons_of_rhetoric_master_architecture.md](eight_canons_of_rhetoric_master_architecture.md)
- [quintilian_institutio_oratoria_canon_and_glossary.md](quintilian_institutio_oratoria_canon_and_glossary.md)
- `kyiv_mohyla_baroque_rhetoric_and_poetics.md`
- [attic-forensic-hispanic-and-kyivan-traditions.md](attic-forensic-hispanic-and-kyivan-traditions.md)
- [../delivery/README.md](../delivery/README.md)
- [../memory/README.md](../memory/README.md)
- `archive/manifest.json`
