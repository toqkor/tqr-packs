---
type: Reference
title: "CCM — Naukovi doslidzhennya ta epistemichna strohist (`domain:science` `v1.1.0`)"
description: "L1 marshrutyzator Cascade Context Mapping dlya `domain:science`: falsyfikatsiya Poppera, kauzalnist Perla, `PRISMA 2020`, `CONSORT 2025`, `RO-Crate 1.2`, `FAIR4RS`, psykhometriya `COSMIN`, prosopohrafiya, pravova svizhist ta 160 pravyl `SCI-R001..SCI-R160`."
tags: [tqr, ccm, domain, science, epistemology, causality, prisma, psychometrics, legal, orthography]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:05:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.07"
---

# Router naukovoho domenu (`domain:science` v1.0.0)

**Stryzhen:** Falsyfikovani hipotezy + pershodzherelna dokazovist + kauzalna identyfikatsiya (`do(X)`) + kontrol svizhosti vydan i norm (`ScientificEditionAndFreshnessGuard`) + rozdilennya `author != verifier`.

> **Misiya domenu:** Zabezpechyty vidtvoryuvanu epistemichnu strohist u empirychnykh, formalnykh, kohnityvnykh, istorychnykh i pravnychykh doslidzhennyakh TQR. Domen okhoplyuye systematychni ohlyady (`PRISMA 2020`), eksperymentalnyy dyzayn i kauzalne modelyuvannya, psykhometrychnu validnist (`COSMIN`, `DSM-5-TR`, `ICD-11`), arkhivnu prosopohrafiyu, analiz chynnosti pravovykh aktiv i terminolohichnu hihiyenu (`DSTU 3966`, `ISO 24495-1`, orthography 2026).

---

## 🧭 Matrytsya JIT-marshrutyzatsiyi (`Zadacha ↔ Fayl`)

| Hrupa / Zadacha | Chytaty (JIT) | Shar | Klyuchovyy fokus |
| :--- | :--- | :---: | :--- |
| **Povne pravylo vryaduvannya ta 160 aksiom** | [`rules_full/science-governance-full.md`](rules_full/science-governance-full.md) | L3 | Obov’yazkovi invarianty domenu, `ScientificEditionAndFreshnessGuard`, rozdilennya roley ta mezhi utrymannya vid vysnovkiv. |
| **Kanonichna metodolohiya ahenta (8 sektsiy)** | [`../methodologies/agent_instructions_science.md`](../methodologies/agent_instructions_science.md) | L2 | Standart `OKF v0.3`, kryteriyi `EARS`, shlyuz `SDD × BSSN`, taksonomiya zboyiv ta pershodzherela. |
| **Spetsializovani metodolohiyi (4 napryamy)** | [`../methodologies/experimental_and_causal_methodology.md`](../methodologies/experimental_and_causal_methodology.md) · [`../methodologies/cognitive_and_behavioral_research.md`](../methodologies/cognitive_and_behavioral_research.md) · [`../methodologies/prosopography_historiography_and_legal_analysis.md`](../methodologies/prosopography_historiography_and_legal_analysis.md) · [`../methodologies/ai4science_agentic_discovery_and_reproducibility.md`](../methodologies/ai4science_agentic_discovery_and_reproducibility.md) | L2 | `DAG`, `DML`/`SBI`/`Multiverse`, `COSMIN`, `FAIR4RS`/`RO-Crate 1.2`, krytyka ehodokumentiv i koliziyi norm prava. |
| **Fasetna arkhitektura naukovoho znannya (`v1.0`)** | [`../architecture/README.md`](../architecture/README.md) · [`../architecture/v1_0_faceted_scientific_knowledge_architecture.md`](../architecture/v1_0_faceted_scientific_knowledge_architecture.md) | L1/L2 | 6-fasetna model naukovoho znannya, rivni dokazovosti, kontur perevirky ta mizhdomenni tuneli. |
| **L3 standarty (`ccm/standards/`)** | [`standards/README.md`](standards/README.md) · [`standards/ai4science_ro_crate_and_fair4rs.md`](standards/ai4science_ro_crate_and_fair4rs.md) · [`standards/consort2025_multiverse_and_llm_synthesis_guards.md`](standards/consort2025_multiverse_and_llm_synthesis_guards.md) | L3 | `PRISMA 2020`, `CONSORT 2025`, `PRISMA-trAIce`, `RO-Crate 1.2`, `Croissant 1.0`, `DataCite 4.6`, `DSTU 3966`. |
| **8 knyzhok pravyl (`160` aksiom `SCI-R001..R160`)** | [`../rules/README.md`](../rules/README.md) · [`../rules/science_rules_catalog.json`](../rules/science_rules_catalog.json) | L2/L3 | `SRB-01..SRB-08`: falsyfikatsiya, statystyka, syntez, kohnityvistyka, prosopohrafiya, pravo, terminolohiya, `AI4Science`. |
| **Operatsiyni ranbuky (`runbooks/`, 6 SOP)** | [`../runbooks/README.md`](../runbooks/README.md) · [`../runbooks/sop_ai4science_ro_crate_and_multiverse_audit.md`](../runbooks/sop_ai4science_ro_crate_and_multiverse_audit.md) | L2 | Pokrokovi protokoly: `PRISMA 2020`, audyt potuzhnosti, psykhometriya, ehodokumenty, zakony ta `RO-Crate`/`Multiverse`. |
| **Stratehichni pleybuky (`playbooks/`, 4 matrytsi)** | [`../playbooks/README.md`](../playbooks/README.md) · [`../playbooks/llm_assisted_research_and_hallucination_firewall_matrix.md`](../playbooks/llm_assisted_research_and_hallucination_firewall_matrix.md) | L2 | Vybir dyzaynu, rozv’yazannya superechnostey, eskalatsiya utrymannya ta fayervol halyutsynatsiy `LLM`. |
| **Doslidzhennya prohalyn 2025–2026 (`references/`)** | [`../references/firecrawl_deep_research_2026_sota_science_gaps.md`](../references/firecrawl_deep_research_2026_sota_science_gaps.md) | L3 | `AI Co-Scientist`, `FAIR4RS`, `CONSORT 2025`, `CIDOC-CRM`, `Akoma Ntoso`, `HRAK`, `ULIF`, `NRAT`. |
| **Naskrizni konveyery (`workflows/`)** | [`../workflows/README.md`](../workflows/README.md) | L2 | Orkestrovani konveyery syntezu literatury, kauzalnoho audytu y prosopohrafichno-pravnychoyi veryfikatsiyi. |

---

## 🔗 Kros-domenni zv’yazky (Semantic Tunnels)

1. **`domain:eloquence` (Finalne lyudske predstavlennya y rytoryka):** [`../../eloquence/ccm/README.md`](../../eloquence/ccm/README.md)
2. **`domain:linguistics` (Ukrayinskyy orthography 2026, terminolohiya y `DSTU 3966`):** [`../../linguistics/ccm/README.md`](../../linguistics/ccm/README.md)
3. **`domain:editorial_corpus` (Entsyklopedychnyy faktazh, `DSTU 8302:2015` i veryfikatsiya personaliy):** [`../../editorial_corpus/ccm/README.md`](../../editorial_corpus/ccm/README.md)
4. **`domain:decision_making` (Bahatokryterialnyy analiz `MCDA`, teoriya rishen i ryzyky):** [`../../decision_making/ccm/README.md`](../../decision_making/ccm/README.md)
5. **`domain:evals_governance` (Audyt benchmarkiv, kanarkovi testy y vidtvoryuvanist):** [`../../evals_governance/ccm/README.md`](../../evals_governance/ccm/README.md)
6. **`domain:coding` (Statystychni skrypty `Python`, vidtvoryuvani obchyslennya):** [`../../coding/ccm/README.md`](../../coding/ccm/README.md)
