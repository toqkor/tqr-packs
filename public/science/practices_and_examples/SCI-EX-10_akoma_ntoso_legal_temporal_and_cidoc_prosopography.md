---
type: Reference
title: "SCI-EX-10: Akoma Ntoso Legal Temporal Versioning & CIDOC-CRM Factoid Prosopography"
description: "Worked end-to-end case study modeling a 19th-20th century Ukrainian archival biography in IIIF 3.0 + TEI P5 + Factoid Prosopography + CIDOC-CRM (ISO 21127:2023) and auditing statutory norms via Akoma Ntoso and EU AI Act Art. 2(6)."
tags: [science, practices, example, akoma-ntoso, cidoc-crm, tei-p5, iiif, prosopography, eu-ai-act]
status: draft
generated: { by: "agent:sci-sota-webgap", at: "2026-12-15T16:10:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: practices_and_examples
x-tqr-version: "2027.01.03"
---

# SCI-EX-10: Akoma Ntoso Legal Temporal & CIDOC-CRM Prosopography

## 1. Traceability Header
- `SDD check ->` 4-Layer SDD triggered: cross-border archival prosopography + legal temporal versioning + EU AI Act compliance boundary.
- `Diagnose ->` Biographical dossier conflated secondary encyclopedia summaries with primary parish registers and cited an amended statutory clause without point-in-time versioning.
- `Why ->` Secondary summaries collapse conflicting source assertions and omit Julian/Gregorian shifts; unversioned statutory quotes violate *tempus regit actum*.
- `Hypothesis ->` Separating source-bound factoids (`TEI P5` + `IIIF 3.0` -> `CIDOC-CRM`) and encoding statutory provisions in `Akoma Ntoso` eliminates anachronism and preserves full provenance.
- `Verify ->` `ISO 21127:2023` event graph validated; `zakon.rada.gov.ua` + `Akoma Ntoso` FRBR Expression URI locked; `GRAC`/`ULIF` lexical check passed.
- `Lesson ->` `SCI-R155..R159`: separate source observation from historical assertion and bind legal text to point-in-time temporal URIs.

## 2. Worked Pipeline
1. **IIIF 3.0 & TEI P5 Anchoring:** Linked digitized archival folio (`iiif.io/api/presentation/3.0/` canvas + W3C Web Annotation coordinates) to `TEI P5` XML transcription, preserving Julian date `1898-03-04` alongside converted Gregorian `1898-03-16` (`+12` days).
2. **Factoid Prosopography -> CIDOC-CRM (`ISO 21127:2023`):** Encoded each archival statement as a `CRMinf` belief/observation linked to `E21_Person`, `E7_Activity`, and `E52_Time-Span` rather than overwriting conflicting dates.
3. **Akoma Ntoso & EU AI Act Screening:** Modeled comparative statutory provisions in OASIS LegalDocML (`Akoma Ntoso`) with `FRBRWork` / `FRExpression` temporal URIs; verified that an automated prosopographical entity-extraction model falls under **EU AI Act Art. 2(6)** scientific R&D exemption only while kept strictly non-commercial and outside **Annex III** high-risk deployment.
4. **Ukrainian Corpus Verification:** Checked historical lexical forms in `HRAK` (`uacorpus.org`) and modern normalized terms in `ULIF NASU` (`lcorp.ulif.org.ua`).
