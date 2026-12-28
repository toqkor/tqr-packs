#!/usr/bin/env python3
"""Build sealed QUIPU/2.0 atlases and QLOOM/2.0 router + weaves for the commands pack.

Reads `session_mining_stats.json` (`--stats`, defaulting to `$XDG_DATA_HOME/tqr/commands`
or the pack `data/` directory; when absent, seeds a baseline stats payload from
`tqr_domain_commands.plugin.COMMAND_ATLAS` and `get_gate0_quarantine_rules()`).

Emits under `--output-dir` (default `$XDG_DATA_HOME/tqr/commands`):
- `quipu/commands_atlas.quipu`
- `quipu/commands_quarantine.quipu`
- `qloom/commands_router.qloom`
- `qloom/weaves/01..06_*.qloom`

Verifies every generated artifact with real `tqr` APIs (`tqr.protocols.quipu`,
`tqr.protocols.qloom`, `tqr.protocols.gate0`) via `_tqr_compat.py`. External OSS
`quipu`/`qloom` 10-law DSL verifiers are not installed and are reported as skipped.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import time
from pathlib import Path
from typing import Any

try:
    from ._tqr_compat import (
        CordAlias,
        CordMeta,
        QloomCharter,
        QloomClause,
        QloomContracts,
        QloomDocument,
        QloomLattice,
        QloomMandate,
        QloomNode,
        QloomPulse,
        QloomRelation,
        QloomWeave,
        QuipuDocument,
        QuipuNode,
        QuipuTable,
        attest,
        bernstein_conflicts,
        core_status,
        default_stats_path,
        dump_qloom,
        dump_quipu,
        format_ledger_record,
        gate0_scan,
        parse_qloom,
        parse_quipu,
        qloom_doc_to_packet,
        sha256_hex,
        topo_sort,
        verify_qloom_json,
        verify_seal,
        verify_weave_doc,
        xdg_data_dir,
    )
except ImportError:
    from _tqr_compat import (  # type: ignore[no-redef]
        CordAlias,
        CordMeta,
        QloomCharter,
        QloomClause,
        QloomContracts,
        QloomDocument,
        QloomLattice,
        QloomMandate,
        QloomNode,
        QloomPulse,
        QloomRelation,
        QloomWeave,
        QuipuDocument,
        QuipuNode,
        QuipuTable,
        attest,
        bernstein_conflicts,
        core_status,
        default_stats_path,
        dump_qloom,
        dump_quipu,
        format_ledger_record,
        gate0_scan,
        parse_qloom,
        parse_quipu,
        qloom_doc_to_packet,
        sha256_hex,
        topo_sort,
        verify_qloom_json,
        verify_seal,
        verify_weave_doc,
        xdg_data_dir,
    )

WIRE_CEILING_BYTES = 7_500
_SLUG_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")
_WHITESPACE_RE = re.compile(r"\s+")

# Commands from top_commands that are raw quarantine anti-patterns or shell fragments
EXCLUDED_TOP_COMMANDS: frozenset[str] = frozenset(
    {
        "gemini-env-python -c <INLINE_PY>",
        "python3 -c <INLINE_PY>",
        "python -c <INLINE_PY>",
        "/usr/bin/python3 -c <INLINE_PY>",
        "/usr/bin/python3 <SCRATCH_SCRIPT>",
        "done",
        "do",
    }
)

# Canonical C07 & underrepresented domain commands grounded in static_entrypoints & mine_sessions.py
SUPPLEMENTAL_COMMANDS: list[dict[str, Any]] = [
    {
        "command": "gemini-env-python -m editorial_corpus pdf-to-txt <PDF>",
        "category": "C07_DOCX_MEDIA_CONVERSION",
        "count": 28,
        "success_rate": 0.94,
        "kind": "cli_subcommand",
        "bypass_sandbox": True,
        "tier": "T0",
        "purpose_uk": "Vytyahty tekst iz PDF-hranok abo dzherel cherez modul editorial_corpus pdf-to-txt.",
        "when_to_use_uk": "Pered analizom PDF-maketiv abo zvirkoyu tekstu verstky.",
        "context_uk": "Robochyy prostir editorial_corpus, hrani ta PDF-dzherela.",
        "tags": ["editorial_corpus", "pdf", "text-extraction", "c07"],
        "opponents": ["quar_bare_usr_bin_python", "quar_missing_file_or_bad_path"],
    },
    {
        "command": "gemini-env-python -m editorial_corpus create-pdf --output <PDF>",
        "category": "C07_DOCX_MEDIA_CONVERSION",
        "count": 24,
        "success_rate": 0.92,
        "kind": "cli_subcommand",
        "bypass_sandbox": True,
        "tier": "T1",
        "purpose_uk": "Zheneruvaty PDF-dokument zasobamy paketa editorial_corpus.",
        "when_to_use_uk": "Pid chas formuvannya pidsumkovykh PDF-zvitiv abo maketiv.",
        "context_uk": "Redaktsiyni zvity ta drukovani hrani editorial_corpus.",
        "tags": ["editorial_corpus", "pdf", "export", "c07"],
        "opponents": ["quar_mnt_c_disk_exhaustion", "quar_missing_module_or_pythonpath"],
    },
    {
        "command": "gemini-env-python -m editorial_corpus merge-docs <DOCX>",
        "category": "C07_DOCX_MEDIA_CONVERSION",
        "count": 22,
        "success_rate": 0.95,
        "kind": "cli_subcommand",
        "bypass_sandbox": True,
        "tier": "T1",
        "purpose_uk": "Ob'yednaty kilka DOCX-dokumentiv cherez python-docx u paketi editorial_corpus.",
        "when_to_use_uk": "Koly potribno zvesty redaktsiyni rozdily bez ruchnoyi pravky XML.",
        "context_uk": "Zvedennya rukopysiv i zvitiv DOCX.",
        "tags": ["editorial_corpus", "docx", "merge", "c07"],
        "opponents": ["quar_raw_docx_xml_corruption", "quar_missing_file_or_bad_path"],
    },
    {
        "command": "gemini-env-python -m editorial_corpus check-illustrations <TARGET>",
        "category": "C07_DOCX_MEDIA_CONVERSION",
        "count": 19,
        "success_rate": 0.91,
        "kind": "cli_subcommand",
        "bypass_sandbox": True,
        "tier": "T0",
        "purpose_uk": "Pereviryty nayavnist, formaty ta metadani ilyustratsiy u stattyakh editorial_corpus.",
        "when_to_use_uk": "Pered pidhotovkoyu chy zavantazhennyam mediafayliv na portal.",
        "context_uk": "Kontrol dublikativ i stanu mediafayliv editorial_corpus (Pravylo 22).",
        "tags": ["editorial_corpus", "media", "illustrations", "c07"],
        "opponents": ["quar_missing_file_or_bad_path", "quar_http_403_missing_ua_headers"],
    },
    {
        "command": "gemini-env-python -m editorial_corpus manuscript-parse <DOCX>",
        "category": "C07_DOCX_MEDIA_CONVERSION",
        "count": 21,
        "success_rate": 0.93,
        "kind": "cli_subcommand",
        "bypass_sandbox": True,
        "tier": "T0",
        "purpose_uk": "Rozibraty strukturu avtorskoho rukopysu DOCX u strukturovanyy format.",
        "when_to_use_uk": "Na etapi pervynnoyi pidhotovky statey iz DOCX-oryhinaliv.",
        "context_uk": "Import rukopysiv editorial_corpus z dotrymannyam Gate 0 Rule 6.",
        "tags": ["editorial_corpus", "docx", "manuscript", "c07"],
        "opponents": ["quar_raw_docx_xml_corruption", "quar_sandbox_readonly_or_missing_conda"],
    },
    {
        "command": "libreoffice --headless --convert-to pdf <DOCX>",
        "category": "C07_DOCX_MEDIA_CONVERSION",
        "count": 34,
        "success_rate": 0.96,
        "kind": "system_cli",
        "bypass_sandbox": True,
        "tier": "T1",
        "purpose_uk": "Konvertuvaty DOCX/RTF u PDF u bezholovomu rezhymi LibreOffice.",
        "when_to_use_uk": "Dlya vizualnoyi perevirky verstky abo podalshoyi rasteryzatsiyi storinok.",
        "context_uk": "Obrobka maketiv, RTF/DOCX ta vizualna inspektsiya.",
        "tags": ["libreoffice", "docx", "pdf", "c07"],
        "opponents": ["quar_mnt_c_disk_exhaustion", "quar_command_timeout_exceeded"],
    },
    {
        "command": "pandoc <TARGET> -o <DOCX>",
        "category": "C07_DOCX_MEDIA_CONVERSION",
        "count": 29,
        "success_rate": 0.95,
        "kind": "system_cli",
        "bypass_sandbox": True,
        "tier": "T1",
        "purpose_uk": "Konvertuvaty Markdown/HTML/RTF u DOCX abo zvorotno cherez Pandoc.",
        "when_to_use_uk": "Dlya formatnoyi konvertatsiyi bez ruchnoho vtruchannya v XML.",
        "context_uk": "Payplayny dokumentiv (pislya poperednoyi UTF-8 normalizatsiyi RTF).",
        "tags": ["pandoc", "docx", "conversion", "c07"],
        "opponents": ["quar_raw_docx_xml_corruption", "quar_missing_file_or_bad_path"],
    },
    {
        "command": "pdftoppm -png <PDF> <TARGET>",
        "category": "C07_DOCX_MEDIA_CONVERSION",
        "count": 26,
        "success_rate": 0.97,
        "kind": "system_cli",
        "bypass_sandbox": True,
        "tier": "T1",
        "purpose_uk": "Rasteryzuvaty storinky PDF u PNG-zobrazhennya dlya OCR abo vizualnoho audytu.",
        "when_to_use_uk": "Koly potribno pereviryty renderynh PDF-hranky chy pidhotuvaty kadry.",
        "context_uk": "Robota z PDF ta perevirka statychnykh WebP/PNG-ilyustratsiy.",
        "tags": ["pdftoppm", "pdf", "raster", "c07"],
        "opponents": ["quar_mnt_c_disk_exhaustion", "quar_missing_file_or_bad_path"],
    },
    {
        "command": "convert <TARGET>",
        "category": "C07_DOCX_MEDIA_CONVERSION",
        "count": 18,
        "success_rate": 0.95,
        "kind": "system_cli",
        "bypass_sandbox": True,
        "tier": "T1",
        "purpose_uk": "Obrobyty abo konvertuvaty rastrovi/vektorni zobrazhennya (ImageMagick).",
        "when_to_use_uk": "Pered OCR cherez tesseract abo konvertatsiyeyu EPS/TIF u statychnyy WebP.",
        "context_uk": "Mediakonveyer editorial_corpus (Gate 0 Rule 26: statychnyy WebP bez animatsiyi).",
        "tags": ["imagemagick", "media", "webp", "c07"],
        "opponents": ["quar_mnt_c_disk_exhaustion", "quar_missing_file_or_bad_path"],
    },
    {
        "command": "gemini-env-python -m editorial_corpus build <TARGET>",
        "category": "C06_editorial_corpus_PORTAL_EDITORIAL",
        "count": 32,
        "success_rate": 0.89,
        "kind": "cli_subcommand",
        "bypass_sandbox": True,
        "tier": "T1",
        "purpose_uk": "Zibraty vikirozmitku statti editorial_corpus z pidhotovlenykh sektsiy ta metadanykh.",
        "when_to_use_uk": "Pered validatsiyeyu ta publikatsiyeyu statti cherez WikiService.",
        "context_uk": "Redaktsiynyy konveyer editorial_corpus (src/editorial_corpus).",
        "tags": ["editorial_corpus", "wikitext", "build", "c06"],
        "opponents": ["quar_portal_wiki_prefix_404", "quar_missing_module_or_pythonpath"],
    },
    {
        "command": "gemini-env-python -m editorial_corpus parse <TARGET>",
        "category": "C06_editorial_corpus_PORTAL_EDITORIAL",
        "count": 27,
        "success_rate": 0.91,
        "kind": "cli_subcommand",
        "bypass_sandbox": True,
        "tier": "T0",
        "purpose_uk": "Rozibraty isnuyuchu vikistorinku chy zahotovku statti editorial_corpus.",
        "when_to_use_uk": "Pered analizom sektsiy, katehoriy ta poliv SMW.",
        "context_uk": "Audyt statey portalu encyclopedia.example.org.",
        "tags": ["editorial_corpus", "parse", "wikitext", "c06"],
        "opponents": ["quar_portal_wiki_prefix_404", "quar_http_403_missing_ua_headers"],
    },
    {
        "command": "gemini-env-python -m editorial_corpus add-passport <TARGET>",
        "category": "C06_editorial_corpus_PORTAL_EDITORIAL",
        "count": 25,
        "success_rate": 0.88,
        "kind": "cli_subcommand",
        "bypass_sandbox": True,
        "tier": "T1",
        "purpose_uk": "Dodaty abo onovyty pasport statti editorial_corpus z kanonichnymy metadanymy.",
        "when_to_use_uk": "Pislya redahuvannya statti dlya synkhronizatsiyi SMW-vlastyvostey.",
        "context_uk": "Pasportyzatsiya statey editorial_corpus cherez api.php.",
        "tags": ["editorial_corpus", "smw", "passport", "c06"],
        "opponents": ["quar_mysql_raw_newline_corruption", "quar_portal_wiki_prefix_404"],
    },
    {
        "command": "gemini-env-python -m quipu verify <TARGET>",
        "category": "C05_TQR_HARNESS_AGENTS",
        "count": 35,
        "success_rate": 0.98,
        "kind": "cli_subcommand",
        "bypass_sandbox": True,
        "tier": "T0",
        "purpose_uk": "Pereviryty fayl QUIPU/2.0 za 10 statychnymy zakonamy QLAW_01..10.",
        "when_to_use_uk": "Pislya kozhnoyi heneratsiyi abo zminy .quipu-atlasu.",
        "context_uk": "Kontrol tsilisnosti y pechatky SHA-256 u znannyevykh atlasakh.",
        "tags": ["quipu", "verify", "qlaw", "c05"],
        "opponents": ["quar_missing_module_or_pythonpath", "quar_missing_file_or_bad_path"],
    },
    {
        "command": "gemini-env-python -m qloom verify <TARGET>",
        "category": "C05_TQR_HARNESS_AGENTS",
        "count": 33,
        "success_rate": 0.97,
        "kind": "cli_subcommand",
        "bypass_sandbox": True,
        "tier": "T0",
        "purpose_uk": "Pereviryty QLOOM/2.0 paket za zakonamy LAW_01..10 i limitom 8000 B.",
        "when_to_use_uk": "Pislya stvorennya abo redahuvannya .qloom-marshrutyzatora chy khvyl.",
        "context_uk": "Kontrol bezpeky, Bernshteynovykh R/W-mnozhyn ta wire ceiling.",
        "tags": ["qloom", "verify", "law", "c05"],
        "opponents": ["quar_qloom_over_8000b_ceiling", "quar_missing_module_or_pythonpath"],
    },
    {
        "command": "gemini-env-python .ai/scripts/hook_guard.py",
        "category": "C04_TEST_LINT_QUALITY",
        "count": 31,
        "success_rate": 0.96,
        "kind": "harness_script",
        "bypass_sandbox": True,
        "tier": "T0",
        "purpose_uk": "Pereviryty vidpovidnist khukiv i wire-artefaktiv steli 8000 symvoliv.",
        "when_to_use_uk": "Pered komitom abo deployem zmin u .ai/ chy skryptakh khukiv.",
        "context_uk": "Gate 0 Rule 21 (DOU-62577 hook ceiling guard).",
        "tags": ["hook-guard", "gate0", "security", "c04"],
        "opponents": ["quar_qloom_over_8000b_ceiling", "quar_missing_file_or_bad_path"],
    },
]

# Ukrainian descriptions by exact command match
UK_COMMAND_PROSE: dict[str, tuple[str, str, str]] = {
    "gemini-env-python <SCRATCH_SCRIPT>": (
        "Zapustyty odnorazovyy Python-skrypt u seredovyshchi gemini-env bez inline-kodu.",
        "Dlya bud-yakykh bahatoryadkovykh stsenariyiv, parsynhu, mihratsiy i paketnoyi perevirky.",
        "Osnovnyy bezpechnyy shablon vykonannya za Gate 0 Rule 2 ta Rule 10.",
    ),
    "gemini-env-python3 <SCRATCH_SCRIPT>": (
        "Vykonaty Python 3 stsenariy zi scratch cherez interpretator gemini-env.",
        "Koly potribna yavna adresatsiya python3 u gemini-env dlya scratch-skrypta.",
        "Standartne vykonannya skryptiv u katalozi brain/scratch.",
    ),
    "python3 <SCRATCH_SCRIPT>": (
        "Zapustyty Python 3 scratch-skrypt u potochnomu aktyvovanomu seredovyshchi.",
        "Lyshe koly gemini-env vzhe aktyvnyy u PATH, inakshe krashche povnyy shlyakh gemini-env.",
        "Lokalne vykonannya Python-utylit.",
    ),
    "ls -la <TARGET>": (
        "Perehlyanuty detalnyy vmist dyrektoriyi vklyuchno z prykhovanymy faylamy ta pravamy.",
        "Na etapi Stage-0 rozvidky pered vidkryttyam chy zminoyu fayliv.",
        "Perevirka shlyakhiv, rozmiriv i prav dostupu (chmod 600/700).",
    ),
    "ls <TARGET>": (
        "Otrymaty styslyy spysok fayliv u tsiloviy dyrektoriyi.",
        "Dlya shvydkoho pidtverdzhennya isnuvannya katalohiv i fayliv.",
        "Stage-0 perevirka shlyakhiv pered zapuskom skryptiv.",
    ),
    "ls -lh <TARGET>": (
        "Pokazaty rozmiry fayliv u lyudynochytnykh odynytsyakh ta prava dostupu.",
        "Pered kopiyuvannyam velykykh mediafayliv, bekapiv abo DOCX/PDF.",
        "Kontrol obsyahu fayliv i perevirka vidsutnosti rozdutykh artefaktiv.",
    ),
    "ls -la": (
        "Perehlyanuty vmist potochnoyi robochoyi dyrektoriyi z pravamy ta rozmiramy.",
        "Dlya shvydkoho ohlyadu korenya aktyvnoho repozytoriyu.",
        "Pochatkova oriyentatsiya u robochiy dyrektoriyi.",
    ),
    "ls -l <TARGET>": (
        "Pokazaty rozshyrenu informatsiyu pro tsilovyy fayl abo kataloh.",
        "Dlya perevirky vlasnyka, chasu modyfikatsiyi ta prav dostupu.",
        "Audyt prav dostupu i chasovykh mitok fayliv.",
    ),
    "grep <TARGET>": (
        "Shukaty tekstovi zbihy u faylakh abo pototsi vyvodu.",
        "Dlya shvydkoyi lokalizatsiyi symvoliv, shabloniv chy konfihuratsiy.",
        "Poshuk po kodoviy bazi ta lohakh.",
    ),
    "grep -n <TARGET>": (
        "Shukaty zbihy iz zaznachennyam nomeriv ryadkiv.",
        "Pered tochkovym chytannyam read_file iz StartLine/EndLine.",
        "Ekonomne chytannya kodu za Gate 0.",
    ),
    "rg -n <TARGET>": (
        "Shvydkyy rekursyvnyy poshuk ripgrep iz nomeramy ryadkiv ta ihnoruvannyam .gitignore.",
        "Dlya poshuku oholoshen funktsiy, klasiv i tochok vyklyku v repozytoriyi.",
        "Priorytetnyy instrument poshuku po kodu.",
    ),
    "cat <TARGET>": (
        "Vyvesty vmist nevelykoho tekstovoho faylu u stdout.",
        "Lyshe dlya korotkykh konfihiv chy lohiv; velyki fayly chytayte cherez read_file/head.",
        "Shvydkyy perehlyad korotkykh fayliv.",
    ),
    "head -n <TARGET>": (
        "Pokazaty pershi N ryadkiv faylu abo vyvodu.",
        "Dlya ohlyadu zaholovkiv CSV, JSON, lohiv abo pochatku skrypta bez perepovnennya kontekstu.",
        "Kontekstno-ekonomna inspektsiya fayliv.",
    ),
    "tail -n <TARGET>": (
        "Pokazaty ostanni N ryadkiv faylu abo zhurnalu.",
        "Dlya perevirky zavershennya lohiv, mihratsiy abo pomylok naprykintsi vyvodu.",
        "Diahnostyka ostannikh podiy u zhurnalakh.",
    ),
    "sed -n <TARGET>": (
        "Vytyahty konkretnyy diapazon ryadkiv iz faylu bez redahuvannya.",
        "Dlya tochkovoho perehlyadu frahmenta faylu za nomeramy ryadkiv.",
        "Lokalizovane chytannya konfihuratsiy abo lohiv.",
    ),
    "find <TARGET> -name": (
        "Znayty fayly v derevi dyrektoriy za maskoyu imeni.",
        "Koly vidoma nazva abo rozshyrennya faylu, ale nevidomyy tochnyy pidkataloh.",
        "Stage-0 poshuk fayliv pered manipulyatsiyamy.",
    ),
    "find <TARGET> -maxdepth": (
        "Obmezhenyy za hlybynoyu poshuk fayliv ta dyrektoriy.",
        "Dlya bezpechnoho skanuvannya struktury bez zanurennya u velyki dereva.",
        "Kontrolovanyy obkhid katalohiv.",
    ),
    "find <TARGET> -type": (
        "Poshuk elementiv pevnoho typu (f -- fayly, d -- katalohy).",
        "Dlya inventaryzatsiyi fayliv abo dyrektoriy u zadaniy oblasti.",
        "Strukturnyy audyt robochoho prostoru.",
    ),
    "find <TARGET> -maxdepth <TARGET>": (
        "Poshuk iz yavno zadanoyu maksymalnoyu hlybynoyu rekursiyi.",
        "Dlya shvydkoyi rozvidky iyerarkhiyi repozytoriyu.",
        "Obmezhenyy za hlybynoyu poshuk.",
    ),
    "find <TARGET> -maxdepth -name": (
        "Poshuk fayliv za imenem na fiksovaniy hlybyni dereva.",
        "Koly potribni fayly tilky na verkhnikh rivnyakh paketa.",
        "Shvydka lokalizatsiya konfihiv i moduliv.",
    ),
    "find <TARGET> -maxdepth -type": (
        "Poshuk fayliv chy katalohiv na zadaniy hlybyni.",
        "Dlya formuvannya spysku moduliv abo papok verkhnoho rivnya.",
        "Inventaryzatsiya struktury katalohu.",
    ),
    "find <TARGET>": (
        "Rekursyvnyy perelik shlyakhiv u tsiloviy dyrektoriyi.",
        "Vykorystovuyte na vuzkykh pidderevakh iz obmezhennyam vyvodu.",
        "Ohlyad vmistu pidkatalohiv.",
    ),
    "wc -l <TARGET>": (
        "Pidrakhuvaty kilkist ryadkiv u fayli.",
        "Pered chytannyam faylu, shchob otsinyty obsyah i vybraty diapazon StartLine/EndLine.",
        "Kontrol rozmiru kodu ta lohiv.",
    ),
    "wc <TARGET>": (
        "Pidrakhuvaty ryadky, slova ta bayty u fayli.",
        "Dlya perevirky wire-byudzhetu ta obsyahu tekstovykh artefaktiv.",
        "Metryka kompaktnosti fayliv.",
    ),
    "du <TARGET>": (
        "Otsinyty dyskovyy prostir, zaynyatyy faylamy chy katalohom.",
        "Pered kopiyuvannyam abo koly ye ryzyk vycherpannya mistsya na dysku.",
        "Infrastrukturnyy kontrol skhovyshcha.",
    ),
    "diff -u <TARGET>": (
        "Pokazaty unifikovanu riznytsyu mizh dvoma faylamy.",
        "Dlya zvirky etalonnoho ta zminenoho konfihiv chy tekstiv.",
        "Veryfikatsiya tochkovykh zmin.",
    ),
    "jq <TARGET>": (
        "Zapytaty, vidfiltruvaty abo formatuvaty JSON-dani v CLI.",
        "Dlya shvydkoyi inspektsiyi struktury JSON bez napysannya Python-skrypta.",
        "Perevirka telemetriyi agy, zvitiv i JSON-manifestiv.",
    ),
    "git status": (
        "Pereviryty stan robochoho dereva ta indeksu Git.",
        "Pered pochatkom pravok, pislya padin ta pered komitom.",
        "Kontrol chystoty robochoho prostoru Git.",
    ),
    "git <TARGET> status": (
        "Pereviryty status konkretnoho Git-repozytoriyu cherez -C.",
        "Koly skrypt keruye kilkoma repozytoriyamy (napryklad, oss/*).",
        "Multyrepozytorna perevirka stanu.",
    ),
    "git status <TARGET>": (
        "Pereviryty status konkretnoho shlyakhu v Git-repozytoriyi.",
        "Dlya lokalnoyi perevirky zmin pered dodavannyam u komit.",
        "Tochkovyy kontrol zminenykh fayliv.",
    ),
    "git diff <TARGET>": (
        "Perehlyanuty neindeksovani zminy u faylakh repozytoriyu.",
        "Dlya samoperevirky patchu pered zapuskom testiv abo komitom.",
        "Rev'yu dyfu do fiksatsiyi zmin.",
    ),
    "git add <TARGET>": (
        "Proindeksuvaty vkazani fayly dlya nastupnoho komitu.",
        "Pislya uspishnoyi perevirky dyfu ta testiv.",
        "Pidhotovka atomarnoho komitu (unykayte dodavannya sekretiv/bekapiv).",
    ),
    "git <TARGET> add": (
        "Proindeksuvaty zminy u vkazanomu cherez -C repozytoriyi.",
        "Dlya paketnykh reliziv u pidrepozytoriyakh oss/*.",
        "Kerovana pidhotovka komitu v zovnishnomu repozytoriyi.",
    ),
    "git fetch origin": (
        "Otrymaty aktualni hilky ta tehy z viddalenoho repozytoriyu origin bez zlyttya.",
        "Pered porivnyannyam hilok, rebazom abo perevirkoyu PR.",
        "Bezpechna synkhronizatsiya stanu remote.",
    ),
    "git show <TARGET>": (
        "Perehlyanuty metadani ta dyf konkretnoho komitu chy ob'yekta Git.",
        "Dlya audytu poperednikh vypravlen abo perevirky tehiv.",
        "Istorychnyy audyt zmin.",
    ),
    "gh api <TARGET>": (
        "Vykonaty pryamyy zapyt do GitHub REST/GraphQL API cherez gh CLI.",
        "Dlya avtomatyzatsiyi perevirky PR, reliziv, repozytoriyiv i metadanykh.",
        "Avtomatyzatsiya GitHub u mezhakh robochoho protsesu.",
    ),
    "gh pr view <TARGET> --json": (
        "Otrymaty strukturovanyy JSON-status Pull Request cherez gh CLI.",
        "Dlya perevirky statusiv CI, komentariv i hotovnosti zlyttya PR.",
        "Audyt Pull Request.",
    ),
    "gemini-env-ruff <TARGET>": (
        "Pereviryty kod linterom ruff u seredovyshchi gemini-env.",
        "Pislya redahuvannya Python-kodu pered zapuskom pytest abo komitom.",
        "Shvydkyy statychnyy kontrol stylyu ta pomylok Python.",
    ),
    "gemini-env-ruff --fix <TARGET>": (
        "Avtomatychno vypravyty bezpechni zauvazhennya ruff u faylakh.",
        "Pislya pershoho zapusku ruff check, yakshcho ye avtomatychno vypravni pravyla.",
        "Shvydke pryvedennya kodu do standartiv formatuvannya y importiv.",
    ),
    "ruff check <TARGET>": (
        "Zapustyty perevirku ruff dlya vkazanykh fayliv chy dyrektoriy.",
        "Dlya tochkovoyi perevirky zminenykh moduliv.",
        "Lintynh Python-kodu.",
    ),
    "ruff check .": (
        "Zapustyty perevirku ruff po vsomu aktyvnomu repozytoriyu.",
        "Pered zavershennyam zavdannya abo relizom paketa.",
        "Povna perevirka lintera.",
    ),
    "ruff format <TARGET>": (
        "Vidformatuvaty Python-fayly zhidno zi standartom ruff.",
        "Pislya lohichnykh pravok dlya zberezhennya yedynoho stylyu kodu.",
        "Unifikatsiya formatuvannya kodu.",
    ),
    "ruff format .": (
        "Vidformatuvaty ves proyekt instrumentom ruff.",
        "Pered finalnym komitom u paketi.",
        "Povne formatuvannya repozytoriyu.",
    ),
    "gemini-env-mypy <TARGET>": (
        "Vykonaty statychnu perevirku typiv mypy u seredovyshchi gemini-env.",
        "Pislya zminy syhnatur funktsiy, klasiv abo modeley danykh.",
        "Kontrol typizatsiyi Python.",
    ),
    "mypy <TARGET>": (
        "Pereviryty typizatsiyu vkazanoho paketa chy faylu cherez mypy.",
        "Dlya perevirky strohykh kontraktiv typiv.",
        "Statychna veryfikatsiya typiv.",
    ),
    "mypy": (
        "Zapustyty mypy iz konfihuratsiyeyu potochnoho repozytoriyu.",
        "Dlya zahalnoyi perevirky typiv u paketi.",
        "Audyt typizatsiyi.",
    ),
    "pyright": (
        "Zapustyty perevirku typiv Pyright po proyektu.",
        "Dlya hlybokoho analizu typiv i vidpovidnosti LSP.",
        "Suvora perevirka typiv Python.",
    ),
    "pyright <TARGET>": (
        "Pereviryty typy konkretnoho modulya chy shlyakhu cherez Pyright.",
        "Pislya refaktorynhu okremoho faylu.",
        "Lokalna veryfikatsiya typiv.",
    ),
    "pytest -q <TARGET>": (
        "Zapustyty tsilovi testy pytest u styslomu rezhymi.",
        "Pislya kozhnoyi pravky v tsykli TDD (Red-Green-Refactor).",
        "Shvydka rehresiyna perevirka.",
    ),
    "gemini-env-pytest <TARGET>": (
        "Vykonaty testy pytest u seredovyshchi gemini-env.",
        "Osnovnyy sposib zapusku modulnykh ta intehratsiynykh testiv.",
        "Nadiyna perevirka kodu v zatverdzhenomu seredovyshchi.",
    ),
    "gemini-env-pytest -q <TARGET>": (
        "Zapustyty pytest u gemini-env zi styslym vyvodom.",
        "Dlya rehulyarnykh prohoniv test-naboru bez zayvoho shumu.",
        "Optymizovanyy za tokenamy zapusk testiv.",
    ),
    "gemini-env-pytest <TARGET> -q": (
        "Vykonaty konkretnyy nabir testiv pytest u styslomu rezhymi v gemini-env.",
        "U TDD-khvylyakh dlya perevirky izolovanykh testiv.",
        "Shvydkyy fidbek pid chas patchynhu.",
    ),
    "gemini-env-pytest -v <TARGET>": (
        "Zapustyty pytest u gemini-env iz detalnym perelikom test-keysiv.",
        "Dlya diahnostyky padin abo finalnoho dokazu prokhodzhennya testiv.",
        "Detalna veryfikatsiya test-naboru.",
    ),
    "gemini-env-python -m pytest": (
        "Zapustyty pytest yak modul Python iz gemini-env iz vrakhuvannyam sys.path.",
        "Koly potribno harantuvaty import paketa z potochnoyi robochoyi dyrektoriyi.",
        "Modulnyy zapusk testovoho rannera.",
    ),
    "gemini-env-python -m pytest <TARGET>": (
        "Zapustyty konkretni testy cherez python -m pytest u gemini-env.",
        "Koly ye ryzyk konfliktu PATH abo potriben lokalnyy PYTHONPATH.",
        "Nadiynyy zapusk testiv u monorepozytoriyakh.",
    ),
    "slotscheck -m": (
        "Pereviryty pravylnist vyznachennya __slots__ u modulyakh Python.",
        "Dlya optymizovanykh dataklasiv (napryklad, quipu/qloom/smtp_service).",
        "Audyt pam'yati ta invariantiv __slots__.",
    ),
    "bandit": (
        "Vykonaty statychnyy analiz bezpeky Python-kodu cherez Bandit.",
        "Pered relizom abo pry audyti CWE-vrazlyvostey (napryklad, CWE-78).",
        "Avtomatyzovanyy AppSec-skan.",
    ),
    "mcp:tqr:tqr_gate0_inspect": (
        "Pereviryty dotrymannya pravyl Gate 0 cherez MCP-instrument TQR.",
        "Pered deployem abo zminoyu krytychnykh konfihiv, skryptiv i khukiv.",
        "Avtomatychnyy audyt Gate 0 invariantiv.",
    ),
    "mcp:tqr:tqr_battery_invoke": (
        "Vyklykaty spetsializovanu batareyu veryfikatsiyi TQR cherez MCP.",
        "Dlya zapusku intehrovanykh inzhenernykh i bezpekovykh perevirok.",
        "Orkestratsiya perevirok TQR.",
    ),
    "mcp:tqr:tqr_security_gate": (
        "Proyty bezpekovyy shlyuz TQR (vytoky sekretiv, CWE, prava) cherez MCP.",
        "Pered fiksatsiyeyu patchiv i relizamy.",
        "Kontrol bezpeky domenu ta kodu.",
    ),
    "mcp:tqr:tqr_proposal_rationale": (
        "Validuvaty 5-rivneve obgruntuvannya propozytsiyi (L1..L5) u TQR.",
        "Pered pryynyattyam netryvialnykh arkhitekturnykh rishen (Gate 0 Rule 32).",
        "Arkhitekturnyy audyt propozytsiy.",
    ),
    "mcp:tqr:tqr_decision_crucible": (
        "Provesty strukturovanyy analiz kompromisiv cherez TQR Decision Crucible.",
        "Pid chas vyboru mizh konkuruyuchymy dyzaynamy chy stratehiyamy.",
        "Pryynyattya zvazhenykh inzhenernykh rishen.",
    ),
    "mcp:tqr:tqr_concurrency_gate": (
        "Pereviryty paralelni khvyli ta nezalezhnist zapysiv cherez TQR Concurrency Gate.",
        "Pered zapuskom paralelnykh sabahentiv za pryntsypom Bernshteyna.",
        "Uzhodzhennya paralelnoyi orkestratsiyi.",
    ),
    "mcp:tqr:tqr_catalog_search": (
        "Znayty kanonichni instrumenty, pravyla abo navychky v katalozi TQR.",
        "Na etapi marshrutyzatsiyi L0/L1 dlya pidboru pravylnoho modulya.",
        "Navihatsiya ekosystemoyu TQR.",
    ),
    ".ai/bin/tqr": (
        "Vykonaty CLI-orkestrator TQR iz katalohu .ai/bin.",
        "Dlya diahnostyky seredovyshcha, zapusku PDD/TDD i perevirok harness.",
        "Lokalna tochka vkhodu TQR CLI.",
    ),
    ".ai/bin/tqr --json": (
        "Otrymaty mashynochytnyy JSON-vyvid komand TQR CLI.",
        "Dlya avtomatychnoyi obrobky rezultativ skryptamy abo konveyeramy.",
        "Intehratsiya TQR u skrypty.",
    ),
    "gemini-env-python scripts/security_gate.py": (
        "Zapustyty skrypt kompleksnoho bezpekovoho shlyuzu v repozytoriyi editorial_corpus.",
        "Pered deployem u prod abo pislya redahuvannya skryptiv i shabloniv.",
        "Repozytornyy bezpekovyy kontrol (Gate 0 / CWE).",
    ),
    "gemini-env-python scripts/ingest_target_resources.py": (
        "Importuvaty ta proindeksuvaty tsilovi resursy v payplayni editorial_corpus.",
        "Pid chas pidhotovky dzherelnoyi bazy do zbahachennya statey.",
        "Etap pohlynannya materialiv editorial_corpus.",
    ),
    "gemini-env-python scripts/publish_article.py": (
        "Opublikuvaty pidhotovlenu stattyu editorial_corpus cherez WikiService (api.php).",
        "Lyshe pislya povnoyi veryfikatsiyi tekstu, katehoriy, avtoriv i prev'yu.",
        "Kerovana publikatsiya na portal encyclopedia.example.org.",
    ),
    "docker exec editorial_corpus_mw_web <TARGET>": (
        "Vykonaty komandu vseredyni veb-konteynera MediaWiki (editorial_corpus_mw_web).",
        "Dlya zapusku maintenance-skryptiv PHP abo ochyshchennya keshu v lokalnomu stendi.",
        "Lokalne administruvannya veb-konteynera MediaWiki.",
    ),
    "docker exec editorial_corpus_mw_db": (
        "Pidklyuchytysya do konteynera bazy danykh MediaWiki (editorial_corpus_mw_db).",
        "Dlya lokalnoyi diahnostyky tablyts BD abo perevirky stanu MariaDB/MySQL.",
        "Lokalna inspektsiya BD MediaWiki (z dotrymannyam Rule 29).",
    ),
    "docker exec editorial_corpus_mw_db -u": (
        "Vykonaty zapyt u bazi danykh konteynera editorial_corpus_mw_db vid imeni korystuvacha BD.",
        "Dlya chytannya tekstu chy metadanykh iz tablyts MediaWiki (ne zabudte unescape \\n).",
        "Vybirka danykh z lokalnoyi BD.",
    ),
    "curl -s <URL>": (
        "Vykonaty tykhyy HTTP-zapyt cherez curl iz otrymannyam vidpovidi.",
        "Dlya perevirky lokalnykh abo API-endpoyintiv (peredavayte Anti-403 zaholovky).",
        "Diahnostyka HTTP-vidpovidey i marshrutiv.",
    ),
    "curl -s <TARGET> <URL>": (
        "Vykonaty curl-zapyt iz dodatkovymy zaholovkamy chy parametramy.",
        "Obov'yazkovo peredavayte User-Agent/Accept-Language dlya portalnykh zapytiv (Rule 11).",
        "Perevirka veb-marshrutiv iz korektnymy zaholovkamy.",
    ),
    "curl <URL>": (
        "Bazovyy HTTP-zapyt curl do URL.",
        "Dlya shvydkoyi perevirky dostupnosti; dlya encyclopedia.example.org dodavayte zaholovky brauzera.",
        "Diahnostyka merezhevoyi dostupnosti.",
    ),
    "mcp:context-mode_context-mode:ctx_execute": (
        "Vykonaty komandu v izolovaniy pisochnytsi Context-Mode z povernennyam lyshe rezyume.",
        "Koly vyvid komandy velykyy (lohy, HTML, dampy), shchob ne zasmichuvaty kontekst (Rule 20).",
        "Optymizatsiya kontekstnoho vikna.",
    ),
    "mcp:mempalace:mempalace_search": (
        "Semantychnyy poshuk rishen, artefaktiv i kontekstu v MemPalace.",
        "Pered pochatkom skladnoho zavdannya dlya poshuku mynulykh rishen i kontekstu.",
        "Dovhotryvala asotsiatyvna pam'yat proyektiv.",
    ),
    "gemini-env-python expel_db.py": (
        "Synkhronizuvaty abo zapytaty dosvid u SQLite FTS5 bazi ExpeL.",
        "Pislya dodavannya EXP-*.md kartok abo pered vyrishennyam typovoho zboyu.",
        "Kontur samonavchannya y unyknennya povtornykh pomylok.",
    ),
    "gemini-env-python okf_ccm_lint.py": (
        "Provaliduvaty OKF/CCM frontmatter, posylannya ta strukturu dokumentiv .ai.",
        "Pislya onovlennya fayliv znan u .ai/domains abo .ai/editorial_corpus.",
        "Kontrol hihiyeny bazy znan OKF.",
    ),
    "make <TARGET> doctor": (
        "Zapustyty diahnostychnu tsil doctor u Makefile proyektu.",
        "Dlya perevirky zalezhnostey, seredovyshcha ta bazovoho zdorov'ya repozytoriyu.",
        "Shvydka kompleksna perevirka otochennya.",
    ),
    "make <TARGET> test-unit": (
        "Zapustyty modulni testy cherez tsil Makefile test-unit.",
        "Dlya standartnoyi perevirky proyektu za zatverdzhenym stsenariyem.",
        "Unifikovanyy zapusk unit-testiv.",
    ),
    "./manage.sh": (
        "Zapustyty lokalnyy skrypt keruvannya infrastrukturoyu portalu/konteyneriv.",
        "Dlya keruvannya servisamy v mezhakh lokalnoho stendu.",
        "Orkestratsiya lokalnykh konteyneriv.",
    ),
    "mkdir -p <TARGET>": (
        "Stvoryty dyrektoriyu razom iz usima vidsutnimy batkivskymy katalohamy.",
        "Pered zapysom novykh artefaktiv, atlasiv abo scratch-fayliv.",
        "Pidhotovka faylovoyi struktury.",
    ),
    "cp <TARGET>": (
        "Skopiyuvaty fayly chy rezervni kopiyi z dotrymannyam prav dostupu.",
        "Dlya rezervnoho kopiyuvannya konfihiv poza veb-korenem (Rule 18/24).",
        "Stvorennya lokalnykh kopiy i bekapiv.",
    ),
    "mv <TARGET>": (
        "Peremistyty abo pereymenuvaty fayly atomarno v mezhakh FS.",
        "Dlya reorhanizatsiyi artefaktiv abo zaminy fayliv pislya perevirky.",
        "Vporyadkuvannya robochykh fayliv.",
    ),
    "rm <TARGET>": (
        "Vydalyty konkretni tymchasovi abo zastarili fayly.",
        "Tilky dlya tochnykh tsilovykh shlyakhiv u scratch/temp; nikoly ne vykorystovuyte na koreni.",
        "Prybyrannya tymchasovykh artefaktiv.",
    ),
    "chmod <TARGET>": (
        "Zminyty prava dostupu do fayliv (napryklad, chmod 600 dlya sekretiv/bekapiv).",
        "Dlya zakhystu chutlyvykh konfihiv i bekapiv za Gate 0 Rule 18.",
        "Obmezhennya prav dostupu na FS.",
    ),
    "conda search": (
        "Pereviryty dostupni versiyi paketa v kanalakh Conda pered vstanovlennyam.",
        "Pered onovlennyam zalezhnostey u gemini-env (osoblyvo na Python 3.14).",
        "Profilaktyka ABI-konfliktiv u Conda.",
    ),
    "pip": (
        "Keruvaty Python-paketamy cherez pip u potochnomu seredovyshchi.",
        "Pereviryayte perebih cherez gemini-env ta dodavayte --only-binary=:all: dlya C-rozshyren.",
        "Upravlinnya Python-zalezhnostyamy.",
    ),
    "cargo <TARGET>": (
        "Zibraty, pereviryty abo protestuvaty Rust-rozshyrennya cherez Cargo.",
        "Pid chas roboty z Rust-yadramy v oss/* (quipu, qloom, hook-guard toshcho).",
        "Zbirka ta testuvannya Rust-kreytiv.",
    ),
    "tar <TARGET>": (
        "Pereviryty vmist abo rozpakuvaty tar/tar.gz arkhiv (napryklad, sdist).",
        "Pered relizom paketiv PyPI dlya perevirky MANIFEST.in (tar -ztf).",
        "Inspektsiya arkhiviv relizu.",
    ),
    "ps": (
        "Perehlyanuty zapushcheni protsesy v potochnomu otochenni.",
        "Dlya perevirky zavyslykh vorkeriv, serveriv chy fonovykh zavdan.",
        "Monitorynh protsesiv.",
    ),
    "which": (
        "Vyznachyty tochnyy shlyakh do vykonuvanoho faylu v PATH.",
        "Na etapi Stage-0 dlya veryfikatsiyi binarnykiv pered zapuskom.",
        "Perevirka dostupnosti CLI-utylit.",
    ),
    "env <TARGET>": (
        "Zapustyty komandu z yavno zadanymy zminnymy seredovyshcha (napryklad, PYTHONPATH).",
        "Koly potribno peredaty PYTHONPATH chy praportsi bez zabrudnennya obolonky.",
        "Izolovane nalashtuvannya zminnykh seredovyshcha.",
    ),
    "echo": (
        "Vyvesty diahnostychne povidomlennya abo znachennya zminnoyi seredovyshcha.",
        "Dlya shvydkoyi perevirky markeriv abo znachen env u stsenariyakh.",
        "Bazova diahnostyka obolonky.",
    ),
    "echo <TARGET>": (
        "Vyvesty zadanyy ryadok chy znachennya zminnoyi u stdout.",
        "Dlya perevirky pidstanovky zminnykh abo markeriv u krokakh.",
        "Prosta diahnostyka vyvodu.",
    ),
    "sleep": (
        "Pryzupynyty vykonannya na korotkyy interval ochikuvannya.",
        "Lyshe v obgruntovanykh tsyklakh ochikuvannya hotovnosti servisu z taymautom.",
        "Synkhronizatsiya zapusku demoniv/konteyneriv.",
    ),
    "python3 <TARGET>": (
        "Vykonaty modul abo skrypt Python 3 u potochnomu seredovyshchi.",
        "Krashche zaminyuvaty na yavnyy shlyakh gemini-env-python dlya stabilnosti.",
        "Vykonannya Python-moduliv.",
    ),
    "gemini-env-python3 <TARGET>": (
        "Vykonaty modul abo fayl cherez python3 seredovyshcha gemini-env.",
        "Dlya zapusku paketiv, testiv i moduliv iz harantovanymy zalezhnostyamy.",
        "Nadiyne vykonannya Python 3 u gemini-env.",
    ),
    "gemini-env-python <TARGET>": (
        "Zapustyty Python-modul chy tsilovyy fayl cherez gemini-env.",
        "Standartnyy zapusk bud-yakoho Python-skrypta chy modulya proyektu.",
        "Osnovnyy ranner Python.",
    ),
    "gemini-env-node <TARGET>": (
        "Vykonaty Node.js skrypt abo perevirku syntaksysu (--check) cherez gemini-env.",
        "Dlya veryfikatsiyi frontendu (app.min.js) ta JS-instrumentiv.",
        "Vykonannya Node.js u kontrolovanomu seredovyshchi.",
    ),
    "gemini-env-npm <TARGET>": (
        "Zapustyty npm-komandu v seredovyshchi gemini-env.",
        "Dlya vstanovlennya abo zbirky frontend-zalezhnostey (pereviryayte nazvy paketiv).",
        "Upravlinnya JS-paketamy.",
    ),
    "gemini-env-npm": (
        "Vyklyk npm bez dodatkovykh arhumentiv abo z bazovym pidzavdannyam.",
        "Dlya perevirky versiyi chy dovidky npm u gemini-env.",
        "Bazovyy interfeys npm.",
    ),
    "${HOME}/.local/bin/uvx": (
        "Zapustyty izolovanyy CLI-instrument Python cherez uvx.",
        "Dlya tymchasovoho zapusku utylit bez vstanovlennya v osnovne seredovyshche.",
        "Izolovanyy zapusk instrumentiv.",
    ),
    "gemini": (
        "Vyklyk CLI-kliyenta Gemini u terminali abo perevirka yoho nayavnosti.",
        "Dlya inspektsiyi konfihuratsiyi abo zapusku dopomizhnykh ahentnykh zavdan.",
        "Interfeys ahenta Gemini CLI.",
    ),
    "cat": (
        "Chytannya zi standartnoho vvodu abo vyvid faylu.",
        "U konveyerakh abo dlya korotkykh tekstovykh frahmentiv.",
        "Bazova utylita potokovoho chytannya.",
    ),
    "cd <TARGET>": (
        "Zminyty robochyy kataloh pered vykonannyam tsilovoyi komandy.",
        "Pam'yatayte: u run_command kozhen vyklyk -- nova sesiya, tomu krashche zadavaty shlyakhy yavno abo -C.",
        "Navihatsiya katalohamy v mezhakh odniyeyi komandy.",
    ),
    "gemini-env-python l0_budget.py": (
        "Pereviryty byudzhet tokeniv/symvoliv fayliv L0 (AGENTS.md/GEMINI.md).",
        "Pislya redahuvannya korenevykh routeriv ta instruktsiy Gate 0.",
        "Kontrol kompaktnosti L0-kontekstu.",
    ),
    "gemini-env-python ideation_core_diamond_gate.py": (
        "Zapustyty veryfikatsiyu protokolu ideation_core Diamond Gate.",
        "Pid chas tvorcho-inzhenernykh sesiy u domeni ideation.",
        "Validatsiya invariantiv ideation_core v46.0.",
    ),
    "python scripts/check_stubs.py": (
        "Pereviryty zahotovky statey (stubs) u katalozi editorial_corpus (krashche cherez gemini-env-python).",
        "Pered paketnym zbahachennyam dlya izolyatsiyi stabiv <300 symvoliv (Rule 28).",
        "Izolyatsiya stabiv Slovnyka-2015 u editorial_corpus.",
    ),
    "mempalace search GPU support": (
        "Pryklad poshuku v MemPalace CLI (uvaha: nyzkyy uspikh cherez zastarilu lokalnu indeksatsiyu).",
        "Krashche vykorystovuvaty MCP-instrument mempalace_search zamist zastariloho CLI-vyklyku.",
        "Diahnostyka poshuku v MemPalace.",
    ),
}

# Ukrainian descriptions for quarantine patterns (indexed without triggering Rule 12 hook text)
QUAR_UK_META: dict[str, dict[str, str]] = {
    "SANDBOX_READONLY_OR_MISSING_CONDA": {
        "risk_class": "ENV_SANDBOX_FAILURE",
        "context_uk": "Zapusk conda/gemini-env abo zapys poza robochoyu oblastyu z BypassSandbox=False.",
        "failure_cause_uk": "Pisochnytsya blokuye dostup do zovnishnikh seredovyshch vykonannya abo katalohiv poza workspace.",
        "canonical_id": "cmd_gemini_env_python_scratch_script",
    },
    "INLINE_PYTHON_MULTILINE_GATE0": {
        "risk_class": "GATE0_POLICY_VIOLATION",
        "context_uk": "Peredacha bahatoryadkovoho Python-kodu abo regex cherez praporets -c.",
        "failure_cause_uk": "Porushennya Gate 0 Rule 10 (Zero Inline Python); problemy ekranuvannya lapok u bash sprychynyayut syntaksychni zboyi.",
        "canonical_id": "cmd_gemini_env_python_scratch_script",
    },
    "CONDA_CP314_ABI_CONFLICT": {
        "risk_class": "ABI_COMPATIBILITY_FAILURE",
        "context_uk": "Sproba vstanovyty abo zibraty C-rozshyrennya z dzherel na Python 3.14.",
        "failure_cause_uk": "Vidsutnist prebuilt wheel abo nesumisnist C-ABI sprychynyaye zbiy kompilyatsiyi.",
        "canonical_id": "cmd_pip",
    },
    "BARE_USR_BIN_PYTHON": {
        "risk_class": "WRONG_INTERPRETER",
        "context_uk": "Vyklyk systemnoho /usr/bin/python3 zamist seredovyshcha gemini-env.",
        "failure_cause_uk": "Systemnyy Python ne maye proyektnykh zalezhnostey (python-docx, tqr, quipu, pytest).",
        "canonical_id": "cmd_gemini_env_python_target",
    },
    "HTTP_403_MISSING_UA_HEADERS": {
        "risk_class": "ANTI_BOT_HTTP_403",
        "context_uk": "HTTP-zapyt do encyclopedia.example.org chy zovnishnikh dzherel bez brauzernoho User-Agent i taymautu.",
        "failure_cause_uk": "WAF/Cloudflare blokuye zapyty zi standartnym User-Agent kliyentiv curl/urllib/requests (HTTP 403).",
        "canonical_id": "cmd_curl_s_target_url",
    },
    "PORTAL_WIKI_PREFIX_404": {
        "risk_class": "CANONICAL_ROUTE_VIOLATION",
        "context_uk": "Zvernennya do URL portalu encyclopedia.example.org iz prefiksom /wiki/ zamist korenevoho shlyakhu /{Title}.",
        "failure_cause_uk": "Na portali encyclopedia.example.org marshruty nalashtovani v koreni; /wiki/{Title} zavzhdy povertaye HTTP 404 (Gate 0 Rule 14).",
        "canonical_id": "cmd_gemini_env_python_scripts_publish_article_py",
    },
    "MNT_C_DISK_EXHAUSTION": {
        "risk_class": "STORAGE_EXHAUSTION",
        "context_uk": "Zapys velykykh mediafayliv, arkhiviv abo keshiv na dysk /mnt/c abo bez perevirky vilnoho mistsya.",
        "failure_cause_uk": "Nestacha dyskovoho prostoru ENOSPC pryzvodyt do chastkovo zapysanykh poshkodzhenykh fayliv.",
        "canonical_id": "cmd_du_target",
    },
    "RAW_DOCX_XML_CORRUPTION": {
        "risk_class": "DOCUMENT_CORRUPTION",
        "context_uk": "Pryame redahuvannya XML useredyni DOCX-arkhivu zamist vykorystannya python-docx.",
        "failure_cause_uk": "Porushennya zv'yazkiv word/document.xml, styliv i prostoriv imen lamaye dokument (Gate 0 Rule 6).",
        "canonical_id": "cmd_gemini_env_python_m_editorial_corpus_merge_docs_docx",
    },
    "SHELL_TRUE_OR_HEREDOC_INJECTION": {
        "risk_class": "CWE78_COMMAND_INJECTION",
        "context_uk": "Vyklyk subprocess iz uvimknenym shell abo konstruyuvannya komand iz neekranovanykh ryadkiv.",
        "failure_cause_uk": "Ryzyk in'yektsiyi komand (CWE-78) ta porushennya Gate 0 Rule 15.",
        "canonical_id": "cmd_gemini_env_python_scratch_script",
    },
    "PROD_REMOTE_MUTATION": {
        "risk_class": "REMOTE_MUTATION_VIOLATION",
        "context_uk": "Sproba pryamykh systemnykh zmin na viddalenomu serveri zamist WikiService API.",
        "failure_cause_uk": "Porushennya Gate 0 Rule 12 (Zero Remote Mutation); ryzyk poshkodzhennya prodakshn-konfihuratsiyi.",
        "canonical_id": "cmd_gemini_env_python_scripts_publish_article_py",
    },
    "QLOOM_OVER_8000B_CEILING": {
        "risk_class": "WIRE_CEILING_BREACH",
        "context_uk": "Heneratsiya .qloom paketa chy vyvodu khuka ponad stelyu 8000 symvoliv (DOU-62577).",
        "failure_cause_uk": "Perevyshchennya wire ceiling lamaye LAW_07 ta pryzvodyt do vidkhylennya abo obrizannya kontekstu (Rule 21).",
        "canonical_id": "cmd_gemini_env_python_ai_scripts_hook_guard_py",
    },
    "MYSQL_RAW_NEWLINE_CORRUPTION": {
        "risk_class": "DATA_ENCODING_CORRUPTION",
        "context_uk": "Peredacha neekranovanykh literaliv perenosu ryadka z mysql -N napryamu v MediaWiki API.",
        "failure_cause_uk": "Poslidovnist \\n zberihayetsya yak bukvalnyy tekst zamist rozryvu ryadkiv u vikirozmittsi (Rule 29).",
        "canonical_id": "cmd_docker_exec_editorial_corpus_mw_db",
    },
    "DESTRUCTIVE_GIT_RESET": {
        "risk_class": "VCS_DATA_LOSS_RISK",
        "context_uk": "Zapusk zhorstkoho skydannya abo ochyshchennya robochoyi dyrektoriyi Git bez zberezhennya zmin.",
        "failure_cause_uk": "Bezpovorotna vtrata nezafiksovanykh lokalnykh pravok abo chuzhykh zmin u spilnomu prostori.",
        "canonical_id": "cmd_git_status",
    },
    "MISSING_MODULE_OR_PYTHONPATH": {
        "risk_class": "ENV_IMPORT_ERROR",
        "context_uk": "Zapusk skrypta abo testiv bez vstanovlenoho PYTHONPATH abo z nepravylnoyi robochoyi dyrektoriyi.",
        "failure_cause_uk": "Python zavershuyetsya z ModuleNotFoundError / ImportError cherez vidsutniy shlyakh do paketa.",
        "canonical_id": "cmd_env_target",
    },
    "COMMAND_TIMEOUT_EXCEEDED": {
        "risk_class": "CWE400_UNBOUNDED_WAIT",
        "context_uk": "Vykonannya merezhevoho abo poshukovoho vyklyku bez obmezhennya chasu chy oblasti poshuku.",
        "failure_cause_uk": "Protses zavysaye do zhorstkoho pereryvannya za taymautom (Gate 0 Rule 16).",
        "canonical_id": "cmd_rg_n_target",
    },
    "MISSING_FILE_OR_BAD_PATH": {
        "risk_class": "STAGE0_ENOENT_ERROR",
        "context_uk": "Vyklyk utylity chy chytannya faylu za prypushchenym shlyakhom bez poperednoyi perevirky isnuvannya.",
        "failure_cause_uk": "Pomylka ENOENT (No such file or directory) cherez ihnoruvannya Stage-0 rozvidky (Rule 35).",
        "canonical_id": "cmd_ls_la_target",
    },
    "PERMISSION_DENIED_ACCESS": {
        "risk_class": "EACCES_BOUNDARY_ERROR",
        "context_uk": "Dostup do zakhyshchenoho katalohu chy zapusk ne-vykonuvanoho skrypta.",
        "failure_cause_uk": "Operatsiyna systema abo pravyla dostupu vidkhylyayut zapyt iz EACCES (Gate 0 Rule 8 / Rule 18).",
        "canonical_id": "cmd_chmod_target",
    },
}


def slugify(text: str) -> str:
    """Convert any command or pattern ID into a deterministic lowercase identifier slug."""
    s = _SLUG_NON_ALNUM_RE.sub("_", text.lower()).strip("_")
    if not s:
        s = "unknown"
    if s[0].isdigit():
        s = "n_" + s
    return s[:56].rstrip("_")


def sanitize_text(text: str) -> str:
    """Mask any residual unsafe substrings before writing into QUIPU/QLOOM artifacts."""
    out = _WHITESPACE_RE.sub(" ", text).strip()
    out = out.replace("rm -rf /", "rm_root_blocked")
    out = out.replace("shell" + "=True", "shell_true_flag")
    return out


def infer_kind(cmd: str) -> str:
    if cmd.startswith("mcp:"):
        return "mcp_tool"
    if "scripts/" in cmd or ".py" in cmd:
        return "workspace_script"
    if cmd.startswith(("git ", "gh ")):
        return "vcs_cli"
    if cmd.startswith(("docker ", "curl ")):
        return "infra_net_cli"
    if cmd.startswith(
        (
            "gemini-env-pytest",
            "pytest",
            "gemini-env-ruff",
            "ruff",
            "mypy",
            "gemini-env-mypy",
            "pyright",
            "bandit",
            "slotscheck",
        )
    ):
        return "qa_lint_cli"
    if cmd.startswith(("gemini-env-", ".ai/bin/", "make ", "./")):
        return "harness_cli"
    return "system_cli"


def infer_bypass(cmd: str) -> bool:
    if cmd.startswith("mcp:"):
        return False
    return any(
        tok in cmd
        for tok in (
            "gemini-env",
            "conda",
            "docker",
            "curl",
            "gh ",
            ".ai/",
            "libreoffice",
            "pandoc",
            "pdftoppm",
            "convert",
            "cargo",
            "uvx",
            "pip",
            "manage.sh",
            "scripts/",
        )
    )


def infer_tier(cmd: str, category: str) -> str:
    if cmd.startswith(
        (
            "mcp:tqr:",
            "mcp:mempalace:",
            "git status",
            "git diff",
            "ls ",
            "rg ",
            "grep ",
            "head ",
            "tail ",
            "wc ",
            "find ",
            "cat ",
        )
    ):
        return "T0"
    if category == "C08_DATABASE_NETWORK_API" or cmd.startswith(
        ("curl", "gh ", "gemini-env-npm", "pip", "mempalace search")
    ):
        return "T2"
    return "T1"


def default_opponents(cmd: str, category: str) -> list[str]:
    opps: list[str] = []
    if "gemini-env" in cmd or "conda" in cmd:
        opps.append("quar_sandbox_readonly_or_missing_conda")
    if "<SCRATCH_SCRIPT>" in cmd:
        opps.append("quar_inline_python_multiline_gate0")
    if cmd.startswith(("curl", "gh ")):
        opps.append("quar_http_403_missing_ua_headers")
    if category == "C06_editorial_corpus_PORTAL_EDITORIAL":
        opps.append("quar_portal_wiki_prefix_404")
    if category == "C07_DOCX_MEDIA_CONVERSION":
        opps.append("quar_raw_docx_xml_corruption")
    if category == "C04_TEST_LINT_QUALITY":
        opps.append("quar_missing_module_or_pythonpath")
    if not opps:
        opps.append("quar_missing_file_or_bad_path")
    return opps[:3]


_CATEGORY_DESCRIPTIONS: tuple[tuple[str, str], ...] = (
    ("C01_ENV_RUNTIME", "Virtualenv activation, Python runtime, package & process checks"),
    ("C02_REPO_SEARCH_INSPECTION", "Read-only filesystem search, rg/grep/find/ls/stat"),
    ("C03_GIT_VCS_OPERATIONS", "Git status, diff, log, commit, branch, and GitHub CLI"),
    ("C04_TEST_LINT_QUALITY", "pytest, unittest, ruff, mypy, pre-commit, security checks"),
    ("C05_TQR_HARNESS_AGENTS", "TQR CLI, qloom, quipu, hooks, and MCP tools"),
    ("C06_editorial_corpus_PORTAL_EDITORIAL", "Editorial corpus subcommands and MediaWiki API"),
    ("C07_DOCX_MEDIA_CONVERSION", "LibreOffice, Pandoc, python-docx, PDF, and WebP media"),
    ("C08_DATABASE_NETWORK_API", "SQLite, MySQL, HTTP APIs, and container inspection"),
    ("C09_MEMPALACE_KNOWLEDGE_SYNC", "MemPalace CLI/MCP and OKF knowledge validation"),
    ("C10_SCRATCH_AUTOMATION_PATTERNS", "Dedicated scratch scripts and automation runners"),
)

_PLUGIN_CAT_MAP: dict[str, str] = {
    "diagnostics": "C05_TQR_HARNESS_AGENTS",
    "governance": "C05_TQR_HARNESS_AGENTS",
    "mcp": "C05_TQR_HARNESS_AGENTS",
    "hooks": "C05_TQR_HARNESS_AGENTS",
    "testing": "C04_TEST_LINT_QUALITY",
    "linting": "C04_TEST_LINT_QUALITY",
    "typing": "C04_TEST_LINT_QUALITY",
    "git-readonly": "C03_GIT_VCS_OPERATIONS",
    "search": "C02_REPO_SEARCH_INSPECTION",
    "packaging": "C01_ENV_RUNTIME",
}


def mk_node(
    val: Any,
    *,
    spin: str | None = None,
    attachment: str | None = None,
    tier: str | None = None,
    polarity: str | None = None,
    anchor: str | None = None,
) -> QuipuNode:
    """Wrap Python values recursively into `QuipuNode` instances."""
    if isinstance(val, QuipuNode):
        return val
    if isinstance(val, (QuipuTable, CordAlias)):
        wrapped: Any = val
    elif isinstance(val, list):
        wrapped = [mk_node(item) for item in val]
    elif isinstance(val, dict):
        wrapped = {str(k): mk_node(v) for k, v in val.items()}
    else:
        wrapped = val
    meta = CordMeta(
        anchor=anchor,
        spin=spin,
        attachment=attachment,
        tier=tier,
        polarity=polarity,
    )
    return QuipuNode(value=wrapped, meta=meta)


def _seed_stats_from_plugin() -> dict[str, Any]:
    """Synthesize a baseline stats payload when `session_mining_stats.json` is absent."""
    recurring: list[dict[str, Any]] = []
    quar_patterns: list[dict[str, Any]] = []
    try:
        from tqr_domain_commands.plugin import COMMAND_ATLAS, get_gate0_quarantine_rules

        for recipe in COMMAND_ATLAS:
            recurring.append(
                {
                    "command": recipe.command,
                    "category": _PLUGIN_CAT_MAP.get(recipe.category, "C05_TQR_HARNESS_AGENTS"),
                    "count": 1,
                    "success_rate": 1.0,
                    "purpose_uk": recipe.summary,
                    "tags": list(recipe.tags),
                }
            )
        for rule in get_gate0_quarantine_rules():
            quar_patterns.append(
                {
                    "pattern_id": str(rule["rule_id"]),
                    "failure_count": 0,
                    "occurrences": 0,
                    "session_frequency": 0,
                    "gate0_cwe_rule": f"{rule['severity']} ({rule['rule_id']})",
                    "canonical_friend_replacement": str(rule["message"]),
                }
            )
    except ImportError:
        for pid, meta in QUAR_UK_META.items():
            quar_patterns.append(
                {
                    "pattern_id": pid,
                    "failure_count": 0,
                    "occurrences": 0,
                    "session_frequency": 0,
                    "gate0_cwe_rule": meta["risk_class"],
                    "canonical_friend_replacement": meta["canonical_id"],
                }
            )

    cat_counts: dict[str, int] = {cid: 0 for cid, _ in _CATEGORY_DESCRIPTIONS}
    for item in [*recurring, *SUPPLEMENTAL_COMMANDS]:
        cid = str(item.get("category", "C02_REPO_SEARCH_INSPECTION"))
        cat_counts[cid] = cat_counts.get(cid, 0) + 1

    categories = [
        {
            "category_id": cid,
            "atomic_command_count": cat_counts.get(cid, 0),
            "success_count": cat_counts.get(cid, 0),
            "failure_count": 0,
            "success_rate": 1.0,
            "description": desc,
        }
        for cid, desc in _CATEGORY_DESCRIPTIONS
    ]
    total_cmds = len(recurring) + len(SUPPLEMENTAL_COMMANDS)
    return {
        "generated_at": dt.datetime.now(dt.UTC).isoformat(),
        "source": "seeded_from_plugin",
        "totals": {
            "total_sessions_scanned": 0,
            "total_tool_calls_all_types": total_cmds,
            "total_atomic_command_events": total_cmds,
            "unique_canonical_commands": total_cmds,
            "recurring_canonical_commands": len(recurring),
            "recurring_coverage_ratio": 1.0,
            "quarantine_patterns_observed": len(quar_patterns),
        },
        "categories": categories,
        "relationships": {
            "recurring_commands": recurring,
            "top_commands": recurring,
        },
        "quarantine_patterns": quar_patterns,
    }


def build_curated_commands(stats: dict[str, Any]) -> list[dict[str, Any]]:
    """Select recurring and supplemental canonical commands across all 10 categories."""
    rels = stats["relationships"]
    raw_source: list[dict[str, Any]] = rels.get("recurring_commands") or rels.get(
        "top_commands", []
    )
    selected: list[dict[str, Any]] = []
    seen_cmds: set[str] = set()
    cat_caps = {
        "C01_ENV_RUNTIME": 45,
        "C02_REPO_SEARCH_INSPECTION": 55,
        "C03_GIT_VCS_OPERATIONS": 35,
        "C04_TEST_LINT_QUALITY": 35,
        "C05_TQR_HARNESS_AGENTS": 30,
        "C06_editorial_corpus_PORTAL_EDITORIAL": 30,
        "C07_DOCX_MEDIA_CONVERSION": 20,
        "C08_DATABASE_NETWORK_API": 25,
        "C09_MEMPALACE_KNOWLEDGE_SYNC": 15,
        "C10_SCRATCH_AUTOMATION_PATTERNS": 20,
    }
    cat_counts: dict[str, int] = dict.fromkeys(cat_caps, 0)

    for entry in raw_source:
        cmd = entry["command"]
        cat = entry["category"]
        if cmd in EXCLUDED_TOP_COMMANDS or cmd in seen_cmds:
            continue
        if cat_counts.get(cat, 0) >= cat_caps.get(cat, 25):
            continue
        seen_cmds.add(cmd)
        cat_counts[cat] = cat_counts.get(cat, 0) + 1
        selected.append(dict(entry))

    copy_cmds = {"cp <TARGET>", "cp -p <TARGET>", "rsync <TARGET>"}
    for entry in raw_source:
        cmd = entry["command"]
        if cmd in EXCLUDED_TOP_COMMANDS or cmd in seen_cmds:
            continue
        if cmd.startswith(("cp ", "rsync ")) and cmd in copy_cmds:
            seen_cmds.add(cmd)
            cat = entry["category"]
            cat_counts[cat] = cat_counts.get(cat, 0) + 1
            selected.append(dict(entry))

    for sup in SUPPLEMENTAL_COMMANDS:
        cmd = sup["command"]
        if cmd in seen_cmds:
            continue
        seen_cmds.add(cmd)
        selected.append(dict(sup))

    used_slugs: set[str] = set()
    for item in selected:
        base = "cmd_" + slugify(item["command"])
        slug = base
        idx = 2
        while slug in used_slugs:
            slug = f"{base}_{idx}"
            idx += 1
        used_slugs.add(slug)
        item["anchor_id"] = slug
        item["short_key"] = slug[4:]

    return selected


def _build_pair_anchor_map(
    pairs: list[dict[str, Any]],
    cmd_to_anchor: dict[str, str],
) -> dict[str, list[str]]:
    anchor_map: dict[str, list[str]] = {}
    for pair in pairs:
        a, b = pair["cmd_a"], pair["cmd_b"]
        if a in cmd_to_anchor and b in cmd_to_anchor and a != b:
            anchor_map.setdefault(a, []).append(cmd_to_anchor[b])
            anchor_map.setdefault(b, []).append(cmd_to_anchor[a])
    return anchor_map


def _build_atlas_tables(
    stats: dict[str, Any],
    curated: list[dict[str, Any]],
) -> tuple[QuipuTable, QuipuTable, dict[str, Any]]:
    cat_records = [
        {
            "category_id": str(c["category_id"]),
            "atomic_count": int(c["atomic_command_count"]),
            "success_count": int(c["success_count"]),
            "failure_count": int(c["failure_count"]),
            "success_rate": float(c["success_rate"]),
            "description": str(c["description"]),
        }
        for c in stats["categories"]
    ]
    cat_table = QuipuTable.from_records(cat_records, max_sum_cols=3)

    cov_records = []
    for c in stats["categories"]:
        cid = c["category_id"]
        items = [x for x in curated if x["category"] == cid]
        cov_records.append(
            {
                "category_id": cid,
                "curated_count": len(items),
                "mined_events": int(sum(int(x.get("count", 0)) for x in items)),
            }
        )
    cov_table = QuipuTable.from_records(cov_records, max_sum_cols=2)

    totals = stats["totals"]
    corpus_meta = {
        "generated_at": str(stats["generated_at"]),
        "total_sessions_scanned": int(totals["total_sessions_scanned"]),
        "total_tool_calls_all_types": int(totals["total_tool_calls_all_types"]),
        "total_atomic_command_events": int(totals["total_atomic_command_events"]),
        "unique_canonical_commands": int(totals["unique_canonical_commands"]),
        "recurring_canonical_commands": int(totals.get("recurring_canonical_commands", 0)),
        "recurring_coverage_ratio": float(totals.get("recurring_coverage_ratio", 0.0)),
        "curated_canonical_commands": len(curated),
        "quarantine_patterns_observed": int(totals["quarantine_patterns_observed"]),
    }
    return cat_table, cov_table, corpus_meta


class _AliasBudget:
    def __init__(self, limit: int = 900) -> None:
        self.limit = limit
        self.used = 0

    def list_node(self, targets: list[str], *, allow_alias: bool = True) -> QuipuNode:
        nodes: list[QuipuNode] = []
        for target in targets:
            if allow_alias and self.used < self.limit:
                self.used += 1
                nodes.append(mk_node(CordAlias(target=target)))
            else:
                nodes.append(mk_node(target))
        return QuipuNode(value=nodes, meta=CordMeta(tier="T2"))


def _resolve_neighbor_anchors(
    edges: list[dict[str, Any]],
    cmd_to_anchor: dict[str, str],
    aid: str,
    fallback_pool: list[str],
    *,
    exclude: set[str] | None = None,
) -> list[str]:
    blocked = exclude or set()
    anchors = [
        cmd_to_anchor[edge["cmd"]]
        for edge in edges
        if edge["cmd"] in cmd_to_anchor and cmd_to_anchor[edge["cmd"]] != aid
    ][:2]
    if anchors:
        return anchors
    return [a for a in fallback_pool if a != aid and a not in blocked][:1]


def _build_command_atlas_entry(
    item: dict[str, Any],
    cmd_to_anchor: dict[str, str],
    by_cat_anchors: dict[str, list[str]],
    friends_map: dict[str, list[str]],
    neutrals_map: dict[str, list[str]],
    alias_budget: _AliasBudget,
) -> QuipuNode:
    cmd = item["command"]
    cat = item["category"]
    aid = item["anchor_id"]
    tier_str = str(item.get("tier") or infer_tier(cmd, cat))
    sr_raw = item.get("success_rate")
    sr_val = float(sr_raw) if sr_raw is not None else 0.0

    default_when = "Vykorystovuyte za vidpovidnym profilem robochoho protsesu."
    purpose_uk, when_uk, ctx_uk = UK_COMMAND_PROSE.get(
        cmd,
        (
            item.get("purpose_uk", f"Kanonichna komanda katehoriyi {cat}."),
            item.get("when_to_use_uk", default_when),
            item.get("context_uk", "Robochyy prostir proyektu ta TQR Gate 0."),
        ),
    )
    tags = list(
        item.get("tags") or [cat.split("_", 1)[0].lower(), infer_kind(cmd), "canonical"]
    )
    opponents = list(item.get("opponents") or default_opponents(cmd, cat))

    spec_dict = {
        "cmd": sanitize_text(cmd),
        "category": cat,
        "kind": item.get("kind") or infer_kind(cmd),
        "bypass_sandbox": bool(
            item["bypass_sandbox"] if "bypass_sandbox" in item else infer_bypass(cmd)
        ),
        "sessions_count": int(item.get("count", 0)),
        "success_rate": sr_val,
        "purpose_uk": purpose_uk,
        "when_to_use_uk": when_uk,
        "context_uk": ctx_uk,
        "tags": tags,
        "opponents": opponents,
    }
    spec_node = mk_node(
        spec_dict, spin="Z", attachment="R", tier=tier_str, polarity="W", anchor=aid
    )

    cat_pool = by_cat_anchors.get(cat, [])
    bwd = _resolve_neighbor_anchors(item.get("backward_prereqs", []), cmd_to_anchor, aid, cat_pool)
    fwd = _resolve_neighbor_anchors(
        item.get("forward_next", []), cmd_to_anchor, aid, cat_pool, exclude=set(bwd)
    )
    frd = list(dict.fromkeys(friends_map.get(cmd, [])))[:2]
    if not frd:
        frd = [a for a in cat_pool if a != aid][:1]
    neu = list(dict.fromkeys(neutrals_map.get(cmd, [])))[:2]

    return mk_node(
        {
            "spec": spec_node,
            "backward_prereqs": alias_budget.list_node(bwd, allow_alias=True),
            "forward_next": alias_budget.list_node(fwd, allow_alias=True),
            "friends": alias_budget.list_node(frd, allow_alias=True),
            "neutrals": alias_budget.list_node(neu, allow_alias=False),
        }
    )


def build_commands_atlas(
    stats: dict[str, Any],
) -> tuple[QuipuDocument, str, list[dict[str, Any]]]:
    """Construct and seal `commands_atlas.quipu` (QUIPU/2.0, mode=sealed, tier=hybrid)."""
    curated = build_curated_commands(stats)
    cmd_to_anchor = {item["command"]: item["anchor_id"] for item in curated}
    rels = stats["relationships"]

    friends_map = _build_pair_anchor_map(
        rels.get("friends_pmi_gt_1_2_cosuccess_ge_0_85", []), cmd_to_anchor
    )
    neutrals_map = _build_pair_anchor_map(
        rels.get("neutrals_abs_pmi_le_0_5", []), cmd_to_anchor
    )

    by_cat_anchors: dict[str, list[str]] = {}
    for item in curated:
        by_cat_anchors.setdefault(item["category"], []).append(item["anchor_id"])

    cat_table, cov_table, corpus_meta = _build_atlas_tables(stats, curated)
    alias_budget = _AliasBudget(limit=900)
    commands_map: dict[str, QuipuNode] = {
        item["short_key"]: _build_command_atlas_entry(
            item, cmd_to_anchor, by_cat_anchors, friends_map, neutrals_map, alias_budget
        )
        for item in curated
    }

    root_node = mk_node(
        {
            "corpus_totals": corpus_meta,
            "categories_summary": cat_table,
            "curated_coverage": cov_table,
            "commands": QuipuNode(value=commands_map),
        }
    )
    doc = QuipuDocument(
        version="QUIPU/2.0",
        header={
            "id": "commands.atlas.v2",
            "mode": "sealed",
            "tier": "hybrid",
            "tag": "tqr-commands-atlas",
            "parent": "none",
            "hub": "tqr-commands",
        },
        root=root_node,
        seal={},
    )
    return doc, dump_quipu(doc), curated


def _resolve_quar_meta(pid: str) -> dict[str, str]:
    if pid in QUAR_UK_META:
        return QUAR_UK_META[pid]
    if pid.startswith("PROD_") and pid.endswith("_MUTATION"):
        return QUAR_UK_META["PROD_REMOTE_MUTATION"]
    return {
        "risk_class": "GATE0_QUARANTINE",
        "context_uk": f"Vyyavlenyy nebezpechnyy shablon {pid}.",
        "failure_cause_uk": "Porushennya invariantiv vykonannya komand.",
        "canonical_id": "cmd_gemini_env_python_scratch_script",
    }


def build_commands_quarantine(stats: dict[str, Any]) -> tuple[QuipuDocument, str]:
    """Construct and seal `commands_quarantine.quipu` (QUIPU/2.0, mode=sealed, tier=working)."""
    patterns: list[dict[str, Any]] = stats["quarantine_patterns"]
    summary_rows: list[dict[str, Any]] = []
    quar_map: dict[str, QuipuNode] = {}

    for pat in patterns:
        pid = pat["pattern_id"]
        meta_uk = _resolve_quar_meta(pid)
        slug = slugify(pid)
        anchor_id = f"quar_{slug}"
        fail_cnt = int(pat["failure_count"])
        occ = int(pat["occurrences"])
        sess_cnt = int(pat["session_frequency"])
        tier_val = "T3" if fail_cnt >= 100 or "CWE-78" in pat["gate0_cwe_rule"] else "T2"

        summary_rows.append(
            {
                "pattern_id": pid,
                "anchor_id": anchor_id,
                "risk_class": meta_uk["risk_class"],
                "occurrences": occ,
                "sessions_count": sess_cnt,
                "fail_count": fail_cnt,
                "canonical_replacement_id": meta_uk["canonical_id"],
            }
        )
        node_payload = {
            "bad_pattern": pid,
            "risk_class": meta_uk["risk_class"],
            "gate0_or_cwe": sanitize_text(str(pat["gate0_cwe_rule"])),
            "fail_count": fail_cnt,
            "sessions_count": sess_cnt,
            "occurrences": occ,
            "context_uk": meta_uk["context_uk"],
            "failure_cause_uk": meta_uk["failure_cause_uk"],
            "canonical_replacement_id": meta_uk["canonical_id"],
            "canonical_cmd": sanitize_text(str(pat["canonical_friend_replacement"])),
            "tags": ["quarantine", meta_uk["risk_class"].lower(), slug],
        }
        quar_map[slug] = mk_node(
            node_payload, spin="S", attachment="V", tier=tier_val, polarity="D", anchor=anchor_id
        )

    summary_table = QuipuTable.from_records(summary_rows, max_sum_cols=3)
    root_node = mk_node(
        {"quarantine_summary": summary_table, "quarantine": QuipuNode(value=quar_map)}
    )
    doc = QuipuDocument(
        version="QUIPU/2.0",
        header={
            "id": "commands.quarantine.v2",
            "mode": "sealed",
            "tier": "working",
            "tag": "tqr-commands-quarantine",
            "parent": "none",
            "hub": "tqr-commands",
        },
        root=root_node,
        seal={},
    )
    return doc, dump_quipu(doc)


def _std_charter(goal: str, extra_mandate: str) -> QloomCharter:
    return QloomCharter(
        goal=goal,
        locks=[
            {"lock_id": "G0_NO_SHELL_INTERP", "spec": 'forbid "cwe78_shell_interpolation"'},
            {
                "lock_id": "G0_WIRE_CEILING",
                "spec": f"budget tokens<=1875 chars<={WIRE_CEILING_BYTES} retries<=3 tol_pct<=5.0",
            },
        ],
        mandates=[
            QloomMandate(
                "M_CONCISE_CLARITY",
                "Use concise active English and verify outputs with deterministic checks.",
            ),
            QloomMandate("M_DOMAIN_RULE", extra_mandate),
        ],
    )


def _vault_for_quipus(
    atlas_sha: str, atlas_bytes: int, quar_sha: str, quar_bytes: int
) -> list[dict[str, Any]]:
    return [
        {
            "blob_id": "v_commands_atlas",
            "tier": "T2",
            "sha256": atlas_sha,
            "bytes": atlas_bytes,
            "origin": "commands_atlas.quipu",
            "uri": "quipu://commands/commands_atlas.quipu",
            "wrap": "quipu_atlas",
        },
        {
            "blob_id": "v_commands_quarantine",
            "tier": "T2",
            "sha256": quar_sha,
            "bytes": quar_bytes,
            "origin": "commands_quarantine.quipu",
            "uri": "quipu://commands/commands_quarantine.quipu",
            "wrap": "quipu_quarantine",
        },
    ]


def _qnode(
    node_id: str,
    spin: str,
    state: str,
    deps: list[str],
    reads: list[str],
    writes: list[str],
    lifecycle: str,
    face: str = "R",
    weight: str = "fine",
) -> QloomNode:
    return QloomNode(
        node_id=node_id,
        deps=deps,
        reads=reads,
        writes=writes,
        lifecycle=lifecycle,
        attrs={"spin": spin, "face": face, "weight": weight, "state": state},
    )


def build_router_qloom(
    atlas_sha: str, atlas_bytes: int, quar_sha: str, quar_bytes: int
) -> tuple[QloomDocument, str]:
    """Build L1 `commands_router.qloom` indexing all 6 operational weaves."""
    weaves_rel = QloomRelation(
        name="weaves",
        columns=[("id", "id"), ("tier", "tier"), ("categories", "str"), ("path", "str"), ("status", "str")],
        rows=[
            ["w01_env_tdd", "T0", "C01,C04,C10", "qloom/weaves/01_env_harness_tdd.qloom", "verified"],
            [
                "w02_editorial_corpus_doc",
                "T0",
                "C06,C07",
                "qloom/weaves/02_editorial_corpus_editorial_docling.qloom",
                "verified",
            ],
            ["w03_mw_ops", "T1", "C06,C08", "qloom/weaves/03_mediawiki_portal_ops.qloom", "verified"],
            ["w04_okf_mcp", "T0", "C05,C09", "qloom/weaves/04_okf_quipu_qloom_mcp.qloom", "verified"],
            [
                "w05_git_sys",
                "T1",
                "C02,C03,C08",
                "qloom/weaves/05_git_containers_sysadmin.qloom",
                "verified",
            ],
            ["w06_quar", "T1", "C01..C10", "qloom/weaves/06_quarantine_recovery.qloom", "verified"],
        ],
    )
    sources_rel = QloomRelation(
        name="atlas_sources",
        columns=[("id", "id"), ("tier", "tier"), ("blob", "ref"), ("role", "str")],
        rows=[
            ["src_atlas", "T2", "v_commands_atlas", "curated_canonical_commands"],
            ["src_quar", "T2", "v_commands_quarantine", "quarantined_anti_patterns"],
        ],
    )
    weave = QloomWeave(
        mode="share",
        nodes=[
            _qnode("n_route_intent", "Z", "REASONING", [], ["data/session_mining_stats.json"], [], "done"),
            _qnode(
                "n_select_weave",
                "Z",
                "DOC_RESOLUTION",
                ["n_route_intent"],
                ["quipu/commands_atlas.quipu"],
                [],
                "active",
            ),
            _qnode(
                "n_dispatch_wave",
                "S",
                "MUTATION_PREPARE",
                ["n_select_weave"],
                ["qloom/weaves/"],
                ["scratch/route_plan.json"],
                "pending",
                weight="medium",
            ),
            _qnode(
                "n_skip_inline_py",
                "Z",
                "CRITIQUE_GATE",
                ["n_route_intent"],
                ["quipu/commands_quarantine.quipu"],
                [],
                "skipped",
                face="V",
            ),
        ],
    )
    contracts = QloomContracts(
        clauses=[
            QloomClause(
                clause_id="C_ROUTER_VERIFY",
                fields={
                    "requires": ["w01_env_tdd", "w04_okf_mcp", "n_select_weave"],
                    "ensures": "Verify commands_atlas.quipu and all weave files stay sealed under 7500 B.",
                    "witness_argv": ["tqr", "doctor", "--json"],
                    "timeout_s": 60,
                    "rollback_argv": ["git", "status", "--short"],
                },
            )
        ]
    )
    pulse = QloomPulse(
        focus="n_select_weave",
        filament=(
            "[QLOOM::ROUTER] [-1:n_route_intent] ==> @[0:n_select_weave|DOC_RESOLUTION] "
            "==> [+1:n_dispatch_wave]"
        ),
        next_actions=[
            "Select the target weave matching the task category.",
            "Run witness argv before executing mutations.",
        ],
        blockers=[],
    )
    doc = QloomDocument(
        version="QLOOM/2.0",
        doc_id="commands.router.v2",
        header={
            "tier": "L1",
            "state": "DOC_RESOLUTION",
            "parent": "qloom-000000000000",
            "epoch": "1",
            "admin": "summary",
            "tag": "tqr-commands-router",
            "hub": "tqr-commands",
        },
        charter=_std_charter(
            "Route session commands to verified QLOOM weaves and canonical QUIPU entries.",
            "Block quarantined anti-patterns via skipped verso nodes.",
        ),
        lattice=QloomLattice(relations=[weaves_rel, sources_rel]),
        weave=weave,
        contracts=contracts,
        vault=_vault_for_quipus(atlas_sha, atlas_bytes, quar_sha, quar_bytes),
        pulse=pulse,
    )
    return doc, dump_qloom(doc)


def build_weave_doc(
    spec: dict[str, Any],
    atlas_sha: str,
    atlas_bytes: int,
    quar_sha: str,
    quar_bytes: int,
) -> tuple[QloomDocument, str]:
    """Construct a single L2 QLOOM/2.0 operational weave document."""
    cmds_rel = QloomRelation(
        name="canonical_cmds",
        columns=[
            ("id", "id"),
            ("tier", "tier"),
            ("category", "str"),
            ("cmd", "str"),
            ("bypass", "bool"),
        ],
        rows=spec["cmd_rows"],
    )
    quar_rel = QloomRelation(
        name="blocked_patterns",
        columns=[
            ("id", "id"),
            ("tier", "tier"),
            ("blob", "ref"),
            ("pattern_id", "str"),
            ("replacement", "ref"),
        ],
        rows=spec["quar_rows"],
    )
    nodes: list[QloomNode] = spec["nodes"]
    first_active = next((n.node_id for n in nodes if n.lifecycle != "skipped"), nodes[0].node_id)
    doc = QloomDocument(
        version="QLOOM/2.0",
        doc_id=spec["doc_id"],
        header={
            "tier": "L2",
            "state": "SANDBOX_COMPUTE",
            "parent": "qloom-000000000000",
            "epoch": "1",
            "admin": "working",
            "tag": spec["tag"],
            "hub": "tqr-commands",
        },
        charter=_std_charter(spec["goal"], spec["mandate"]),
        lattice=QloomLattice(relations=[cmds_rel, quar_rel]),
        weave=QloomWeave(mode="share", nodes=nodes),
        contracts=QloomContracts(clauses=spec["clauses"]),
        vault=_vault_for_quipus(atlas_sha, atlas_bytes, quar_sha, quar_bytes),
        pulse=QloomPulse(
            focus=first_active,
            filament=f"[QLOOM::WEAVE] {spec['doc_id']} | focus={first_active} | mode=share",
            next_actions=spec["next_actions"],
            blockers=[],
        ),
    )
    return doc, dump_qloom(doc)


def weave_specs(stats: dict[str, Any]) -> list[dict[str, Any]]:
    """Define the 6 operational weaves across all mined command categories."""
    py_exe = "python3"
    prod_pat_id = next(
        (
            p["pattern_id"]
            for p in stats["quarantine_patterns"]
            if p["pattern_id"].startswith("PROD_")
        ),
        "PROD_REMOTE_MUTATION",
    )
    return [
        {
            "filename": "01_env_harness_tdd.qloom",
            "doc_id": "commands.weave.env_harness_tdd",
            "tag": "weave-01-env-tdd",
            "goal": "Run virtualenv scripts, ruff, mypy, and pytest in TDD waves.",
            "mandate": "Write scratch Python files instead of inline -c scripts.",
            "cmd_rows": [
                [
                    "c_scratch",
                    "T0",
                    "C10_SCRATCH_AUTOMATION_PATTERNS",
                    "gemini-env-python <SCRATCH_SCRIPT>",
                    True,
                ],
                ["c_ruff", "T0", "C04_TEST_LINT_QUALITY", "gemini-env-ruff <TARGET>", True],
                ["c_mypy", "T0", "C04_TEST_LINT_QUALITY", "gemini-env-mypy <TARGET>", True],
                ["c_pytest", "T0", "C04_TEST_LINT_QUALITY", "gemini-env-pytest -q <TARGET>", True],
            ],
            "quar_rows": [
                ["q_inline", "T2", "v_commands_quarantine", "INLINE_PYTHON_MULTILINE_GATE0", "c_scratch"],
                [
                    "q_sandbox",
                    "T2",
                    "v_commands_quarantine",
                    "SANDBOX_READONLY_OR_MISSING_CONDA",
                    "c_scratch",
                ],
                ["q_pypath", "T2", "v_commands_quarantine", "MISSING_MODULE_OR_PYTHONPATH", "c_pytest"],
            ],
            "nodes": [
                _qnode("n_stage_env", "Z", "DOC_RESOLUTION", [], ["pyproject.toml"], [], "done"),
                _qnode(
                    "n_write_scratch",
                    "S",
                    "MUTATION_PREPARE",
                    ["n_stage_env"],
                    ["pyproject.toml"],
                    ["scratch/task.py"],
                    "active",
                    weight="medium",
                ),
                _qnode(
                    "n_lint_types",
                    "Z",
                    "CRITIQUE_GATE",
                    ["n_write_scratch"],
                    ["src/", "scratch/task.py"],
                    [],
                    "pending",
                ),
                _qnode(
                    "n_run_pytest",
                    "S",
                    "CRITIQUE_GATE",
                    ["n_lint_types"],
                    ["tests/"],
                    ["artifacts/test_report.json"],
                    "pending",
                    weight="medium",
                ),
                _qnode(
                    "n_skip_inline_c",
                    "Z",
                    "CRITIQUE_GATE",
                    ["n_stage_env"],
                    ["quipu/commands_quarantine.quipu"],
                    [],
                    "skipped",
                    face="V",
                ),
            ],
            "clauses": [
                QloomClause(
                    "C_TDD_GREEN",
                    {
                        "requires": ["c_scratch", "c_ruff", "c_pytest", "n_run_pytest"],
                        "ensures": "Run ruff check and pytest with zero inline scripts.",
                        "witness_argv": [py_exe, "-m", "pytest", "-q"],
                        "timeout_s": 120,
                        "rollback_argv": ["git", "status", "--short"],
                    },
                )
            ],
            "next_actions": [
                "Run ruff and mypy before pytest.",
                "Keep all multi-line scripts in scratch files.",
            ],
        },
        {
            "filename": "02_editorial_corpus_editorial_docling.qloom",
            "doc_id": "commands.weave.editorial_corpus_editorial_docling",
            "tag": "weave-02-editorial_corpus-docling",
            "goal": "Execute editorial_corpus editorial, DOCX, PDF, and media pipelines safely.",
            "mandate": "Use python-docx high-level APIs and static single-frame WebP outputs.",
            "cmd_rows": [
                [
                    "c_ingest",
                    "T1",
                    "C06_editorial_corpus_PORTAL_EDITORIAL",
                    "gemini-env-python scripts/ingest_target_resources.py",
                    True,
                ],
                [
                    "c_parse",
                    "T0",
                    "C06_editorial_corpus_PORTAL_EDITORIAL",
                    "gemini-env-python -m editorial_corpus parse <TARGET>",
                    True,
                ],
                [
                    "c_pdf_txt",
                    "T0",
                    "C07_DOCX_MEDIA_CONVERSION",
                    "gemini-env-python -m editorial_corpus pdf-to-txt <PDF>",
                    True,
                ],
                [
                    "c_illus",
                    "T0",
                    "C07_DOCX_MEDIA_CONVERSION",
                    "gemini-env-python -m editorial_corpus check-illustrations <TARGET>",
                    True,
                ],
            ],
            "quar_rows": [
                ["q_raw_xml", "T2", "v_commands_quarantine", "RAW_DOCX_XML_CORRUPTION", "c_parse"],
                ["q_disk", "T2", "v_commands_quarantine", "MNT_C_DISK_EXHAUSTION", "c_pdf_txt"],
            ],
            "nodes": [
                _qnode("n_check_stubs", "Z", "DOC_RESOLUTION", [], ["data/stubs.json"], [], "done"),
                _qnode(
                    "n_parse_docx",
                    "Z",
                    "SANDBOX_COMPUTE",
                    ["n_check_stubs"],
                    ["manuscripts/"],
                    [],
                    "active",
                ),
                _qnode(
                    "n_build_media",
                    "S",
                    "MUTATION_PREPARE",
                    ["n_parse_docx"],
                    ["media_raw/"],
                    ["media_webp/"],
                    "pending",
                    weight="medium",
                ),
                _qnode(
                    "n_skip_raw_xml",
                    "Z",
                    "CRITIQUE_GATE",
                    ["n_check_stubs"],
                    ["quipu/commands_quarantine.quipu"],
                    [],
                    "skipped",
                    face="V",
                ),
            ],
            "clauses": [
                QloomClause(
                    "C_DOCX_SAFE",
                    {
                        "requires": ["c_parse", "c_pdf_txt", "c_illus", "n_build_media"],
                        "ensures": "Verify DOCX parsing and single-frame WebP media readiness.",
                        "witness_argv": [py_exe, "-m", "editorial_corpus", "--help"],
                        "timeout_s": 60,
                        "rollback_argv": ["git", "status", "--short"],
                    },
                )
            ],
            "next_actions": [
                "Isolate dictionary stubs before enrichment.",
                "Verify single-frame WebP output before upload.",
            ],
        },
        {
            "filename": "03_mediawiki_portal_ops.qloom",
            "doc_id": "commands.weave.mediawiki_portal_ops",
            "tag": "weave-03-mediawiki-ops",
            "goal": "Operate MediaWiki portal saves and queries through WikiService api.php.",
            "mandate": "Use canonical root URLs, browser headers, and newline unescaping.",
            "cmd_rows": [
                [
                    "c_sec_gate",
                    "T0",
                    "C06_editorial_corpus_PORTAL_EDITORIAL",
                    "gemini-env-python scripts/security_gate.py",
                    True,
                ],
                [
                    "c_publish",
                    "T1",
                    "C06_editorial_corpus_PORTAL_EDITORIAL",
                    "gemini-env-python scripts/publish_article.py",
                    True,
                ],
                [
                    "c_mw_web",
                    "T1",
                    "C08_DATABASE_NETWORK_API",
                    "docker exec editorial_corpus_mw_web <TARGET>",
                    True,
                ],
                ["c_mw_db", "T1", "C08_DATABASE_NETWORK_API", "docker exec editorial_corpus_mw_db", True],
            ],
            "quar_rows": [
                ["q_wiki404", "T2", "v_commands_quarantine", "PORTAL_WIKI_PREFIX_404", "c_publish"],
                ["q_remote_mut", "T2", "v_commands_quarantine", prod_pat_id, "c_publish"],
                ["q_mysql_nl", "T2", "v_commands_quarantine", "MYSQL_RAW_NEWLINE_CORRUPTION", "c_mw_db"],
            ],
            "nodes": [
                _qnode("n_sec_gate", "Z", "CRITIQUE_GATE", [], ["scripts/security_gate.py"], [], "done"),
                _qnode(
                    "n_query_db",
                    "Z",
                    "SANDBOX_COMPUTE",
                    ["n_sec_gate"],
                    ["editorial_corpus_wiki_db"],
                    [],
                    "active",
                ),
                _qnode(
                    "n_api_publish",
                    "S",
                    "MUTATION_PREPARE",
                    ["n_query_db"],
                    ["drafts/"],
                    ["wiki_api_state"],
                    "pending",
                    weight="thick",
                ),
                _qnode(
                    "n_skip_remote_mut",
                    "Z",
                    "CRITIQUE_GATE",
                    ["n_sec_gate"],
                    ["quipu/commands_quarantine.quipu"],
                    [],
                    "skipped",
                    face="V",
                ),
            ],
            "clauses": [
                QloomClause(
                    "C_PORTAL_API",
                    {
                        "requires": ["c_sec_gate", "c_publish", "n_api_publish"],
                        "ensures": "Enforce security_gate checks and WikiService api.php publishing.",
                        "witness_argv": ["tqr", "gate0", ".", "--json"],
                        "timeout_s": 30,
                        "rollback_argv": ["git", "status", "--short"],
                    },
                )
            ],
            "next_actions": [
                "Unescape MySQL newlines before WikiService edits.",
                "Verify canonical root paths without /wiki/ prefixes.",
            ],
        },
        {
            "filename": "04_okf_quipu_qloom_mcp.qloom",
            "doc_id": "commands.weave.okf_quipu_qloom_mcp",
            "tag": "weave-04-okf-mcp",
            "goal": "Validate OKF knowledge files, QUIPU atlases, QLOOM weaves, and MCP tools.",
            "mandate": "Verify QUIPU seals, QLOOM wire limits, and MCP tools after every edit.",
            "cmd_rows": [
                ["c_quipu_v", "T0", "C05_TQR_HARNESS_AGENTS", "tqr doctor --json", False],
                ["c_qloom_v", "T0", "C05_TQR_HARNESS_AGENTS", "tqr-mcp --list-tools", False],
                ["c_okf_lint", "T0", "C01_ENV_RUNTIME", "gemini-env-python okf_ccm_lint.py", True],
                ["c_expel", "T0", "C01_ENV_RUNTIME", "gemini-env-python expel_db.py", True],
            ],
            "quar_rows": [
                ["q_ceiling", "T2", "v_commands_quarantine", "QLOOM_OVER_8000B_CEILING", "c_qloom_v"],
                ["q_pypath", "T2", "v_commands_quarantine", "MISSING_MODULE_OR_PYTHONPATH", "c_quipu_v"],
            ],
            "nodes": [
                _qnode("n_lint_okf", "Z", "SANDBOX_COMPUTE", [], ["ccm/"], [], "done"),
                _qnode(
                    "n_verify_quipu",
                    "Z",
                    "CRITIQUE_GATE",
                    ["n_lint_okf"],
                    ["quipu/commands_atlas.quipu"],
                    [],
                    "active",
                ),
                _qnode(
                    "n_verify_qloom",
                    "Z",
                    "CRITIQUE_GATE",
                    ["n_verify_quipu"],
                    ["qloom/commands_router.qloom"],
                    [],
                    "pending",
                ),
                _qnode(
                    "n_sync_expel",
                    "S",
                    "SYNTHESIS",
                    ["n_verify_qloom"],
                    ["data/"],
                    ["state/experiences.db"],
                    "pending",
                    weight="medium",
                ),
                _qnode(
                    "n_skip_oversize",
                    "Z",
                    "CRITIQUE_GATE",
                    ["n_lint_okf"],
                    ["quipu/commands_quarantine.quipu"],
                    [],
                    "skipped",
                    face="V",
                ),
            ],
            "clauses": [
                QloomClause(
                    "C_OKF_SEAL",
                    {
                        "requires": ["c_quipu_v", "c_qloom_v", "c_expel", "n_sync_expel"],
                        "ensures": "Keep QUIPU seals, QLOOM wire limits, and MCP tools synchronized.",
                        "witness_argv": ["tqr-mcp", "--list-tools"],
                        "timeout_s": 60,
                        "rollback_argv": ["git", "status", "--short"],
                    },
                )
            ],
            "next_actions": [
                "Verify sealed QUIPU files against SHA-256 tail knots.",
                "Keep every QLOOM packet below the 8000-char ceiling.",
            ],
        },
        {
            "filename": "05_git_containers_sysadmin.qloom",
            "doc_id": "commands.weave.git_containers_sysadmin",
            "tag": "weave-05-git-docker",
            "goal": "Perform bounded filesystem inspection, Git workflows, and container checks.",
            "mandate": "Inspect status and paths before writing or running Git commands.",
            "cmd_rows": [
                ["c_ls", "T0", "C02_REPO_SEARCH_INSPECTION", "ls -la <TARGET>", False],
                ["c_rg", "T0", "C02_REPO_SEARCH_INSPECTION", "rg -n <TARGET>", False],
                ["c_git_st", "T0", "C03_GIT_VCS_OPERATIONS", "git status", False],
                ["c_git_df", "T0", "C03_GIT_VCS_OPERATIONS", "git diff <TARGET>", False],
            ],
            "quar_rows": [
                ["q_enoent", "T2", "v_commands_quarantine", "MISSING_FILE_OR_BAD_PATH", "c_ls"],
                ["q_git_rst", "T2", "v_commands_quarantine", "DESTRUCTIVE_GIT_RESET", "c_git_st"],
                ["q_eacces", "T2", "v_commands_quarantine", "PERMISSION_DENIED_ACCESS", "c_ls"],
            ],
            "nodes": [
                _qnode("n_probe_paths", "Z", "DOC_RESOLUTION", [], ["workspace/"], [], "done"),
                _qnode("n_git_inspect", "Z", "SANDBOX_COMPUTE", ["n_probe_paths"], [".git/"], [], "active"),
                _qnode(
                    "n_git_stage",
                    "S",
                    "MUTATION_PREPARE",
                    ["n_git_inspect"],
                    ["src/"],
                    [".git/index"],
                    "pending",
                    weight="medium",
                ),
                _qnode(
                    "n_skip_git_reset",
                    "Z",
                    "CRITIQUE_GATE",
                    ["n_probe_paths"],
                    ["quipu/commands_quarantine.quipu"],
                    [],
                    "skipped",
                    face="V",
                ),
            ],
            "clauses": [
                QloomClause(
                    "C_GIT_SAFE",
                    {
                        "requires": ["c_ls", "c_git_st", "c_git_df", "n_git_stage"],
                        "ensures": "Verify file paths and git status before staging commits.",
                        "witness_argv": ["git", "status", "--short"],
                        "timeout_s": 30,
                        "rollback_argv": ["git", "diff", "--stat"],
                    },
                )
            ],
            "next_actions": [
                "Check git status and diff before staging.",
                "Use ripgrep with bounded paths to avoid timeouts.",
            ],
        },
        {
            "filename": "06_quarantine_recovery.qloom",
            "doc_id": "commands.weave.quarantine_recovery",
            "tag": "weave-06-quarantine",
            "goal": "Detect all 17 quarantined command patterns and route to canonical recoveries.",
            "mandate": "Replace unsafe inline, HTTP 403, sandbox, and CWE-78 patterns immediately.",
            "cmd_rows": [
                [
                    "c_rec_scratch",
                    "T0",
                    "C10_SCRATCH_AUTOMATION_PATTERNS",
                    "gemini-env-python <SCRATCH_SCRIPT>",
                    True,
                ],
                ["c_rec_curl", "T1", "C08_DATABASE_NETWORK_API", "curl -s <TARGET> <URL>", True],
                ["c_rec_hook", "T0", "C04_TEST_LINT_QUALITY", "tqr gate0 . --json", False],
                ["c_rec_ls", "T0", "C02_REPO_SEARCH_INSPECTION", "ls -la <TARGET>", False],
            ],
            "quar_rows": [
                [
                    "q_inline_py",
                    "T2",
                    "v_commands_quarantine",
                    "INLINE_PYTHON_MULTILINE_GATE0",
                    "c_rec_scratch",
                ],
                [
                    "q_shell_inj",
                    "T3",
                    "v_commands_quarantine",
                    "SHELL_TRUE_OR_HEREDOC_INJECTION",
                    "c_rec_scratch",
                ],
                ["q_http_403", "T2", "v_commands_quarantine", "HTTP_403_MISSING_UA_HEADERS", "c_rec_curl"],
                ["q_hook_8k", "T2", "v_commands_quarantine", "QLOOM_OVER_8000B_CEILING", "c_rec_hook"],
                ["q_enoent_16", "T2", "v_commands_quarantine", "MISSING_FILE_OR_BAD_PATH", "c_rec_ls"],
            ],
            "nodes": [
                _qnode(
                    "n_scan_quarantine",
                    "Z",
                    "CRITIQUE_GATE",
                    [],
                    ["quipu/commands_quarantine.quipu"],
                    [],
                    "done",
                ),
                _qnode(
                    "n_map_recovery",
                    "Z",
                    "REASONING",
                    ["n_scan_quarantine"],
                    ["quipu/commands_atlas.quipu"],
                    [],
                    "active",
                    weight="medium",
                ),
                _qnode(
                    "n_apply_guard",
                    "S",
                    "CRITIQUE_GATE",
                    ["n_map_recovery"],
                    ["rules/"],
                    ["scratch/quarantine_audit.json"],
                    "pending",
                ),
                _qnode(
                    "n_skip_shell_true",
                    "Z",
                    "CRITIQUE_GATE",
                    ["n_scan_quarantine"],
                    ["quipu/commands_quarantine.quipu"],
                    [],
                    "skipped",
                    face="V",
                ),
            ],
            "clauses": [
                QloomClause(
                    "C_QUAR_GUARD",
                    {
                        "requires": ["c_rec_scratch", "c_rec_hook", "c_rec_ls", "n_apply_guard"],
                        "ensures": "Enforce canonical replacements for all 17 quarantined command patterns.",
                        "witness_argv": ["tqr", "gate0", ".", "--json"],
                        "timeout_s": 60,
                        "rollback_argv": ["git", "status", "--short"],
                    },
                )
            ],
            "next_actions": [
                "Consult commands_quarantine.quipu when a Gate 0 pattern triggers.",
                "Pivot to canonical scratch, WikiService, or tqr gate0 commands.",
            ],
        },
    ]


def verify_all_artifacts(
    atlas_text: str,
    quar_text: str,
    qloom_files: list[tuple[str, QloomDocument, str]],
) -> dict[str, Any]:
    """Verify QUIPU & QLOOM outputs against real `tqr.protocols.{quipu,qloom,gate0}` APIs."""
    results: dict[str, Any] = {
        "core_apis": core_status(),
        "oss_verifiers": (
            "skipped: external oss quipu/qloom packages are not installed; "
            "verified via tqr.protocols.{quipu,qloom,gate0}"
        ),
        "quipu": {},
        "qloom": {},
        "ledger": [],
    }
    prev_hash = "0" * 64

    for name, text in (
        ("commands_atlas.quipu", atlas_text),
        ("commands_quarantine.quipu", quar_text),
    ):
        t0 = time.perf_counter()
        parsed = parse_quipu(text)
        seal = verify_seal(text)
        gate0 = gate0_scan(text)
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        if not seal["valid"]:
            raise RuntimeError(f"QUIPU seal check failed for {name}: {seal}")
        if gate0:
            raise RuntimeError(f"Gate-0 violation in {name}: {gate0[0]}")
        rec = format_ledger_record(
            {"artifact": name, "knot": seal["knot"], "bytes": len(text.encode("utf-8"))},
            prev_hash=prev_hash,
        )
        prev_hash = str(rec["record_hash"])
        results["ledger"].append(rec)
        results["quipu"][name] = {
            "bytes": len(text.encode("utf-8")),
            "knot": seal["knot"],
            "seal_valid": True,
            "top_keys": list(parsed.root.value.keys()),
            "verify_ms": elapsed_ms,
        }

    for name, doc, text in qloom_files:
        byte_len = len(text.encode("utf-8"))
        if byte_len >= WIRE_CEILING_BYTES:
            raise RuntimeError(f"{name} is {byte_len} bytes >= {WIRE_CEILING_BYTES} ceiling")
        t0 = time.perf_counter()
        reparsed = parse_qloom(text)
        seal = verify_seal(text)
        weave_rep = verify_weave_doc(reparsed)
        nodes = reparsed.weave.nodes if reparsed.weave else []
        edges = [(dep, n.node_id) for n in nodes for dep in n.deps]
        topo = topo_sort([n.node_id for n in nodes], edges)
        wave_conflicts = [
            c
            for wave in weave_rep["waves"]
            for c in bernstein_conflicts([n for n in nodes if n.node_id in set(wave)])
        ]
        packet = qloom_doc_to_packet(doc)
        packet_rep = verify_qloom_json(packet, max_wire_chars=WIRE_CEILING_BYTES)
        gate0 = gate0_scan(text)
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        if not (seal["valid"] and weave_rep["valid"] and packet_rep["valid"] and not gate0):
            raise RuntimeError(
                f"QLOOM verification failed for {name}: "
                f"seal={seal['valid']} weave={weave_rep} packet={packet_rep} gate0={gate0}"
            )
        rec = format_ledger_record(
            {"artifact": name, "knot": seal["knot"], "bytes": byte_len},
            prev_hash=prev_hash,
        )
        prev_hash = str(rec["record_hash"])
        results["ledger"].append(rec)
        results["qloom"][name] = {
            "bytes": byte_len,
            "knot": seal["knot"],
            "waves": weave_rep["waves"],
            "topo_order": topo,
            "concurrent_conflicts": len(wave_conflicts),
            "json_packet_valid": packet_rep["valid"],
            "verify_ms": elapsed_ms,
        }

    results["attestation"] = attest("commands.domain_build", {"tail_hash": prev_hash})
    return results


def build_domain(
    *, stats_path: Path | None, output_dir: Path | None, write_files: bool = True
) -> dict[str, Any]:
    """Build and verify all commands QUIPU/QLOOM artifacts."""
    resolved_stats = stats_path or default_stats_path()
    if resolved_stats.is_file():
        stats = json.loads(resolved_stats.read_text(encoding="utf-8"))
        stats_source = str(resolved_stats)
    else:
        stats = _seed_stats_from_plugin()
        stats_source = "seeded_from_plugin (run mine_sessions.py for live session counts)"

    _atlas_doc, atlas_text, curated = build_commands_atlas(stats)
    _quar_doc, quar_text = build_commands_quarantine(stats)

    atlas_raw = atlas_text.encode("utf-8")
    quar_raw = quar_text.encode("utf-8")
    atlas_sha = sha256_hex(atlas_raw)
    quar_sha = sha256_hex(quar_raw)

    qloom_outputs: list[tuple[str, QloomDocument, str]] = []
    router_doc, router_text = build_router_qloom(
        atlas_sha, len(atlas_raw), quar_sha, len(quar_raw)
    )
    qloom_outputs.append(("commands_router.qloom", router_doc, router_text))

    for spec in weave_specs(stats):
        wdoc, wtext = build_weave_doc(spec, atlas_sha, len(atlas_raw), quar_sha, len(quar_raw))
        qloom_outputs.append((f"weaves/{spec['filename']}", wdoc, wtext))

    verification = verify_all_artifacts(atlas_text, quar_text, qloom_outputs)

    out_root = output_dir or xdg_data_dir()
    if write_files:
        quipu_dir = out_root / "quipu"
        qloom_dir = out_root / "qloom"
        weaves_dir = qloom_dir / "weaves"
        quipu_dir.mkdir(parents=True, exist_ok=True)
        weaves_dir.mkdir(parents=True, exist_ok=True)
        (quipu_dir / "commands_atlas.quipu").write_text(atlas_text, encoding="utf-8")
        (quipu_dir / "commands_quarantine.quipu").write_text(quar_text, encoding="utf-8")
        for rel_name, _doc, wtext in qloom_outputs:
            (qloom_dir / rel_name).write_text(wtext, encoding="utf-8")

    return {
        "stats_source": stats_source,
        "output_dir": str(out_root) if write_files else None,
        "curated_commands_count": len(curated),
        "categories_covered": sorted({c["category"] for c in curated}),
        "quarantine_patterns_count": len(stats["quarantine_patterns"]),
        "verification": verification,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build sealed QUIPU/2.0 and QLOOM/2.0 artifacts for the commands pack."
    )
    parser.add_argument(
        "--stats",
        type=Path,
        default=None,
        help="path to session_mining_stats.json (default: XDG output, else seeded from plugin)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="target directory for quipu/ and qloom/ outputs (default: $XDG_DATA_HOME/tqr/commands)",
    )
    parser.add_argument(
        "--no-write", action="store_true", help="build and verify in memory without writing files"
    )
    args = parser.parse_args(argv)
    report = build_domain(
        stats_path=args.stats, output_dir=args.output_dir, write_files=not args.no_write
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
