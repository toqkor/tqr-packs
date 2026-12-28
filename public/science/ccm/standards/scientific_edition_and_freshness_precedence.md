---
type: Standard
title: Scientific Edition, Freshness Precedence, and Formal Nomenclatures Standard
description: Normative rules for superseding editions, retraction/erratum screening, and canonical international nomenclatures (IUPAC, ICZN, ICN, HGNC).
tags: [science, nomenclature, iupac, iczn, icn, hgnc, freshness, retractions]
status: draft
generated: { by: "antigravity:sci-deep-research", at: "2026-12-15T14:00:00Z" }
verified: []
stale_after: "2027-06-15"
tqr_version: "2027.01.03"
---

# Scientific Edition, Freshness Precedence & Nomenclatures

## 1. Principle
Scientific truth is versioned and self-correcting. Agents MUST enforce **superseding-edition precedence**, screen for **retractions and errata**, and defer to **international formal nomenclatures** for canonical symbols, taxa, and chemical names.

## 2. Freshness & Superseding-Edition Precedence
1. **Living & Consolidated Standards Win:** When a living guideline, updated meta-analysis, or revised standard edition exists (e.g., PRISMA 2020 over PRISMA 2009; DSTU 3966:2009 over DSTU 3966-2000), the superseding edition is authoritative.
2. **Preprint vs. Peer-Reviewed Record:** Preprints (arXiv, bioRxiv, medRxiv) are admissible for rapid discovery but MUST be labeled `[PREPRINT]` and superseded once the peer-reviewed Version of Record (VoR) is published.
3. **Retraction & Erratum Gate:** Before citing any empirical claim, verify that the source DOI has not been retracted, withdrawn, or materially corrected (via Crossref/OpenAlex/Retraction Watch metadata). Retracted papers MUST NOT be cited as supporting evidence.
4. **Living Data Snapshots:** Cite exact version numbers and access/snapshot dates for dynamic knowledge graphs (OpenAlex, HGNC, GenBank, UniProt).

## 3. Canonical International Nomenclatures
- **Chemistry (`IUPAC Gold Book`, `https://goldbook.iupac.org/terms`):** Use IUPAC systematic names, standard symbols, and Gold Book definitions for chemical entities, reactions, and physical-chemical quantities.
- **Zoology (`ICZN`, `https://www.iczn.org/the-code`):** Follow the *International Code of Zoological Nomenclature* for animal binomials, authorship, and priority rules (genus capitalized, species lowercase, italicized).
- **Algae, Fungi, and Plants (`ICN`, `https://www.iapt-taxon.org/nomen`):** Follow the *International Code of Nomenclature for algae, fungi, and plants* (Shenzhen/Madrid Code) for botanical/mycological taxa.
- **Human Genetics (`HUGO HGNC`, `https://www.genenames.org/about/guidelines`):** Use HGNC-approved gene symbols (uppercase italicized for human genes, e.g., *TP53*, *BRCA1*; non-italicized for proteins) and HGNC IDs rather than legacy aliases.

## 4. Verification Gate
- Reject drafts that mix deprecated gene/taxon aliases without cross-referencing the current HGNC/ICZN/ICN accepted name.
- Block publication if a cited DOI carries an active retraction notice.
- Require explicit edition/version tags on all dynamic datasets, ontologies, and normative codes.

## 5. Edition & Nomenclature Quick Rules
1. **Chemical Entities:** Prefer IUPAC systematic names and Gold Book definitions; include CAS/InChIKey when disambiguating isomers.
2. **Biological Taxa:** Italicize genus and species binomials (`Homo sapiens`); capitalize only the genus; preserve ICZN/ICN authority citations on first taxonomic mention where required.
3. **Human Genes vs. Proteins:** Italicize uppercase gene symbols (*TP53*); keep protein symbols upright (`TP53`).
4. **Errata & Corrections:** When an erratum/corrigendum alters numerical results or conclusions, cite the corrected values and note the corrigendum DOI.
5. **Superseded Standards:** Never cite withdrawn editions (e.g., PRISMA 2009, DSTU 3966-2000) as active normative authority; reference them only for historical context.
6. **Preprint Labeling:** Always tag unrefereed preprints as `[PREPRINT]` and re-check for peer-reviewed Version of Record (VoR) publication before final release.
7. **Database Version Pinning:** Record exact release dates or semantic versions for dynamic registries (`OpenAlex`, `HGNC`, `UniProt`, `GenBank`) to ensure reproducible entity resolution.

## 6. Escalation Rules
- If a primary claim depends on a retracted or disputed study, halt synthesis and escalate to human domain review rather than silently substituting an unverified source.
