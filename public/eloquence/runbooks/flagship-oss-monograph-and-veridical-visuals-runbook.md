---
type: Runbook
title: "Ranbuk stvorennya odnotemnykh Flagship-monohrafiy OSS ta dostovirnykh ilyustratsiy"
description: "Pokrokova protsedura pidhotovky, audytu (eloquence-rs, rostra, orthography) ta SVG->JPEG vizualizatsiyi dlya flagship-statey Medium (1750–2600 sliv, 4–5 riznotypnykh skhem) i standartnykh ese (1200–1850 sliv, 3+ skhem)."
tags: [eloquence, runbook, medium, flagship, oss, pymupdf, svg, eloquence-rs, orthography, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-21T15:56:00Z" }
verified: []
stale_after: "2027-06-21"
ccm_layer: domain
tqr_version: "2027.01.07"
---

# Ranbuk pidhotovky Flagship-monohrafiy OSS ta dostovirnykh ilyustratsiy

**Meta:** Harantuvaty povtoryuvanu yakist `100.0/100` dlya tekhnichnykh statey Medium: odna tema na flahman, zhyvyy teplyy ton iz vidtvoryuvanymy dokazamy z kodu, zhodnoyi halyutsynatsiyi na skhemakh i korektnyy render cherez `PyMuPDF + Pillow`.

---

## 1. Kontrakt typiv statey

| Parametr | Standartna stattya Medium | Flagship-monohrafiya (`flagship: true`) |
| :--- | :--- | :--- |
| **Kilkist tem (`repositories:`)** | `1` abo kompaktnyy klaster | Stroho **odna** (`len(repositories) == 1`) |
| **Obsyah (`WORD_RE` bez YAML)** | `1,200–1,850` sliv | **`1,750–2,500` sliv** (stelya payplaynu `2,600`) |
| **Kilkist zobrazhen (`1600×900`)** | Shchonaymenshe **`3`** (`1` obkladynka + `>= 2` skhemy) | **`4–5`** riznotypnykh (Typy **A–E**) |
| **Obov'yazkovi elementy** | `>= 1` tablytsya, `>= 1` kod/CLI, `When NOT to Use`, `Series Trail` | Te same + zhyva istoriya, testy/metryky z repo, `verified: []` |

---

## 2. Shist tochnykh zakoniv skanera `eloquence-rs` i podviynoho pidrakhunku sliv

1. **Tochnyy vyklyk CLI:** peredavayte fayl praportsem `--file` i yavno vkazuyte poverkhnyu `--target article` (bez `--target article` skaner vmykaye 900-slivnyy rezhym `ai_chat_response`, a pozytsiynyy shlyakh ihnoruyetsya):
   ```bash
   ${HOME}/.local/bin/tqr eloquence audit --language en --target article --json --file <article.md>
   ```
2. **Zakon `conclusion_framing_ok: true`:** `analyze_prose_fast` skanuye tekst **vid nulovoho bayta do znyattya YAML-shapky** (`first_sentence_words <= 30` i `ai_slop_hits == 0`). Stavte ryadok `image: ../social_media/assets/<cover>.jpg` u **pershi 5 ryadkiv YAML**, a `# Zaholovok` i `*Pidzaholovok.*` trymayte v mezhakh `<= 30` sliv.
3. **Zakon `wall_of_text_paragraph`:** bud-yakyy blok mizh `\n\n`, **razom iz Markdown-tablytsyamy**, ne povynen perevyshchuvaty **`85` sliv** (porih spratsyuvannya skanera — `95`).
4. **Zakon `euphony_clash`:** skaner lovyt **bud-yaki dva susidni odnakovi tokeny** (`len > 1`, `pair[0] == pair[1]`), zokrema chyselnyk/znamennyk (`200/200` pyshit yak `200 out of 200`) abo povtory mizh shapkoyu, zaholovkom i tablytseyu.
5. **Riznytsya pidrakhunku sliv (`WORD_RE` proty `target_linter.py`):** `ready_publish_pipeline.validate_medium_article()` rakhuye slova **pislya** vidrizannya YAML-shapky, a `target_linter.py` vrakhovuye y YAML (pryblyzno na `110–130` sliv bilshe). Dlya flagship zavzhdy pereviryayte same ochyshchenyy `WORD_RE >= 1,750`.
6. **Ukrayinski pryklady vseredyni anhliyskykh statey (`medium-06`, `35`, `36`):** pereviryayte komandoyu `${HOME}/.local/bin/tqr orthography chain --profile academic` (profil `editorial_corpus-manuscript` ne isnuye v CLI); svidomi pryklady pravopysnykh variantiv (*katedra/kafedra*, *eter/efir*) ochikuvano dayut porady `VAR001`.

> **Vazhlyvo pro boolean-praporets:** u `ready_publish_pipeline.py` pereviryayte `str(meta.get("flagship", "")).strip().lower() == "true"`, shchob ryadok `"false"` ne traktuvavsya yak istynnyy.

---

## 3. Kontrakt 5 zhanriv ilyustratsiy ta renderynhu `PyMuPDF + Pillow`

Kozhen flagship poyednuye **4–5 riznykh vizualnykh typiv** (usi fayly v `additional_images:` YAML i vbudovani v tekst iz povnym alt-tekstom):

- **Typ A — Zero-text obkladynka:** dyptykh abo chysta denna predmetna stsena bez zhodnoho `<text>` v SVG.
- **Typ B — Arkhitekturnyy konveyer / FSM / DAG:** realni stany, shary ta napryamky strilok iz kodu.
- **Typ C — Kilkisnyy hrafik / matrytsya:** tilky realni vymiry, parametry abo katehoriyi z repozytoriyu.
- **Typ D — Kartka «Do proty Pislya»:** zhyvyy pryklad vidmovy, pomylky abo dyffu poruch iz vypravlenym rezultatom.
- **Typ E — Topolohiya / protokol / khromosoma:** struktura ploshchyn (`QLOOM/2.0`), stek vyklykiv, atlas roley abo matrytsya invariantiv.

### Tekhnichni invarianty renderu
1. **Zaboroneno ImageMagick `/usr/bin/convert`:** bez `rsvg-convert` vnutrishniy MSVG-renderer hubyt `fill="none"` i peretvoryuye hrafiku na chorni pryamokutnyky. Vykorystovuyte vyklyuchno **`PyMuPDF` (`import fitz`) + `Pillow`** (`RGB JPEG`, `quality=94`, `1600×900` Medium / `1200×900` LinkedIn).
2. **Zaboroneno SVG `<linearGradient>` / `<radialGradient>` (`url(#...)`):** `fitz` zalyvaye taki fihury chornym. Zaminyayte yikh sharovanymy sutsilnymy hex-koloramy y kontsentrychnymy oreolamy prozorosti.
3. **Strilky ta punktyry:** zadavayte `stroke-dasharray="14,12"` cherez komu y malyuyte nakonechnyky yavnymy `<polygon>`. Kozhen vyklyk khelpera `txt(...)` obov'yazkovo dodavayte v `parts`.
4. **Perevirka pikseliv i faktiv:** pereviryayte rozmir (`1600×900`), pokryttya (`non_bg_pct >= 4.0%`, dlya svitlykh minimalistychnykh obkladynok dopuskayetsya ruchne pidtverdzhennya cherez `read_file`), vidsutnist peretynu korydoriv/pidpysiv i **100% zbih kozhnoyi tsyfry, nazvy paketa y sharu** z `README.md` / `src/` repozytoriyu.
5. **Perekhresna OPSEC-hihiyena:** nikoly ne perenoste vnutrishni nazvy z robochykh dokiv u publichnu prozu chy SVG (napryklad, dlya `tool-chaining` pyshit *sliding-window execution telemetry*, a dlya `QUIPU/2.1` vykorystovuyte publichnyy URI `https://quipu-format.org/schemas/quipu/2.1`).

---

## 4. Vorota zavershennya (`author != verifier`)

```bash
# 1. Audyt prozy (tsil: 100.0, issues: [], conclusion_framing_ok: true):
${HOME}/.local/bin/tqr eloquence audit --language en --target article --json --file <article.md>

# 2. Nezalezhna komandna retsenziya rostra:
rostra review-team --mode run --json

# 3. Perevirka vsoho 67-pozytsiynoho payplaynu ta plomby QUIPU:
python3 ~/.local/share/tqr/skills/eloquence-social-publisher/scripts/ready_publish_pipeline.py verify
tqr quipu verify --file ${TQR_PACKS_ROOT}/leadership/linkedin_autoposter/data/publication_ledger_40.quipu --json
```
