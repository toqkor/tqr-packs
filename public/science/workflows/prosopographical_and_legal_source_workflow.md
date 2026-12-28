---
type: Workflow
title: "Workflow: Prosopographical & Legal Source Verification"
description: "End-to-end workflow for historical source criticism, prosopographical linkage, statutory freshness verification, and Ukrainian terminology/orthography gating."
tags: [science, workflow, prosopography, legal, freshness, orthography]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:25:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: workflows
x-tqr-version: "2027.01.03"
---

# Workflow: Prosopographical & Legal Source Verification

1. **Freshness & Gazette Gate (`ScientificEditionAndFreshnessGuard`):** Lock *tempus regit actum* date; verify statutory status on `zakon.rada.gov.ua`/`EUR-Lex` or archival fond/inventory/case/folio coordinates (`SCI-R082`, `SCI-R124..R125`).
2. **Source Criticism & Triangulation:** Apply external/internal criticism to ego-documents; corroborate across `>= 2` primary sources and convert Julian/Gregorian dates (`SCI-R081..R087`).
3. **Collision & Prosopography Resolution:** Resolve legal norm collisions (*lex superior/posterior/specialis*) and disambiguate homonyms while separating attested facts from inferences (`SCI-R121..R127`).
4. **Terminology & Orthography Gate:** Enforce `DSTU 3966`, `DSTU 8302:2015`, `ISO 24495-1`, and run `tqr orthography check --profile strict-2026` (`SCI-R131..R136`).
5. **Independent Verification (`author != verifier`):** Verifier confirms zero anachronisms, zero repealed norms cited as active, and `0` orthography diagnostics before sealing.
