---
type: Reference
title: Reyestr kurovanykh komand i skryptiv (Dual Ledger)
description: Podviynyy reyestr (Dual Ledger) 10 kanonichnykh katehoriy, 120 top-komand, 1,597 povtoryuvanykh form i statychnykh tochok vkhodu TQR/editorial_corpus/OSS.
tags: [commands, catalog, dual-ledger, cli, scripts, tqr]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-02" }
verified:
  - { by: "agent:antigravity", at: "2026-12-02" }
stale_after: "2027-06-02"
ccm_layer: catalog
---

# Reyestr kurovanykh komand i skryptiv (`commands_register.md`)

> **Dzherelo danykh:** `session_mining_stats.json` (`602` sesiy: `504` brain + `98` tmp; `93,098` tool calls; `43,461` atomarnykh komand; `3,123` unikalnykh kanonichnykh komand; `1,597` povtoryuvanykh kanonichnykh komand iz pokryttyam `96.49%`; `2,561` scratch-skryptiv; `1,904` indeksovanykh komand u `commands_atlas.quipu`).
> **Standart oformlennya:** Gate 0 Rule 9 (Dual Ledger bez usichen) ta Ukrayinskyy orthography 2026.

---

## (a) Hrupovane zvedennya za 10 kanonichnymy katehoriyamy (`C01`–`C10`)

| ID | Katehoriya | Komand | Uspikh | Zbiy | Rate | Klyuchovyy fokus |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `C01_ENV_RUNTIME` | Conda/gemini-env activation, Python runtime, pip/uv installs, env & process checks | 4,993 | 3,677 | 856 | 0.811 | `env`, `gemini-env`, `conda`, `pip`, `runtime` |
| `C02_REPO_SEARCH_INSPECTION` | Read-only filesystem search, rg/grep/find/ls/cat/head/tail/wc/stat | 12,070 | 9,480 | 1,809 | 0.840 | `search`, `inspection`, `read-only`, `stage-0`, `grep` |
| `C03_GIT_VCS_OPERATIONS` | Git status, diff, log, commit, branch, reset, and GitHub CLI operations | 3,414 | 2,806 | 429 | 0.867 | `git`, `gh`, `vcs`, `pr`, `ci` |
| `C04_TEST_LINT_QUALITY` | pytest, unittest, ruff, mypy, pre-commit, hook_guard, pip-audit, security checks | 3,194 | 1,485 | 1,186 | 0.556 | `pytest`, `ruff`, `mypy`, `pyright`, `tdd`, `lint` |
| `C05_TQR_HARNESS_AGENTS` | TQR CLI, agy, qloom, quipu, .ai/harness, .ai/scripts, orchestration MCP tools | 2,622 | 2,176 | 327 | 0.869 | `tqr`, `harness`, `mcp`, `gate0`, `qloom`, `quipu` |
| `C06_editorial_corpus_PORTAL_EDITORIAL` | python -m editorial_corpus subcommands, src/editorial_corpus/scripts, MediaWiki api.php, orthography, eloquence | 2,233 | 1,337 | 513 | 0.723 | `editorial_corpus`, `mediawiki`, `orthography`, `eloquence`, `editorial` |
| `C07_DOCX_MEDIA_CONVERSION` | LibreOffice, Pandoc, python-docx, PDF/PyMuPDF, Pillow/WebP/EPS/TIF/ffmpeg media | 404 | 353 | 13 | 0.964 | `docx`, `pdf`, `libreoffice`, `pandoc`, `media`, `webp` |
| `C08_DATABASE_NETWORK_API` | MySQL, SQLite, curl/wget/HTTP APIs, Docker, SSH, Airtable, GitHub/Context7 MCP | 2,042 | 1,701 | 280 | 0.859 | `docker`, `mysql`, `curl`, `api`, `database`, `http` |
| `C09_MEMPALACE_KNOWLEDGE_SYNC` | MemPalace CLI/MCP, context-mode MCP, OKF validation, GitHub about sync | 644 | 497 | 119 | 0.807 | `mempalace`, `context-mode`, `okf`, `knowledge`, `sync` |
| `C10_SCRATCH_AUTOMATION_PATTERNS` | Execution of scratch/*.py|sh scripts, bash/sh runners, inline python -c, heredocs | 11,845 | 9,028 | 1,375 | 0.868 | `scratch`, `automation`, `python`, `etl`, `batch` |

### `C01_ENV_RUNTIME` (4,993 vyklykiv, rate `0.811`)
- **Pryznachennya:** Aktyvatsiya Conda/`gemini-env`, keruvannya Python-paketamy (`pip`/`uv`), protsesamy y diahnostykoyu seredovyshcha.
- **Koly vykorystovuvaty:** Na pochatku Stage 0, pry vstanovlenni zalezhnostey abo perevirtsi resursiv (`ps`, `df`, `env`).
- **Kontekst vykonannya:** WSL Linux (`${VIRTUAL_ENV}`), `BypassSandbox=true`.
- **Tehy:** `env`, `gemini-env`, `conda`, `pip`, `runtime`
- **Zv'yazky (Backward / Forward):** ← `which`, `conda list`, `ls -la` · → `gemini-env-python <SCRATCH_SCRIPT>`, `okf_ccm_lint.py`
- **Druzi / Oponenty / Neytralni:** Friends: `conda list -n gemini-env` ↔ `conda uninstall -y -n` (PMI `13.524`); `mkdir -p` → `mv` (`59`) | Opponents: `pip` bez `--only-binary=:all:` → `CONDA_CP314_ABI_CONFLICT`; `/usr/bin/python3` → `BARE_USR_BIN_PYTHON` | Neutrals: `gemini-env-python -c` ↔ `mkdir -p` (PMI `+0.221`)

### `C02_REPO_SEARCH_INSPECTION` (12,070 vyklykiv, rate `0.840`)
- **Pryznachennya:** Lyshe dlya chytannya (read-only) poshuk ta inspektsiya fayliv, symvoliv i konfihuratsiy (`ls`, `grep`, `rg`, `find`, `cat`, `head`, `tail`, `wc`, `sed`).
- **Koly vykorystovuvaty:** Pered redahuvannyam abo zapuskom skryptiv dlya pidtverdzhennya shlyakhiv (Stage-0 readiness) i poshuku call sites.
- **Kontekst vykonannya:** Robochyy kataloh proyektu (`${HOME}/src/editorial_corpus` abo `~/.config/tqr`); obmezhenyy poshuk.
- **Tehy:** `search`, `inspection`, `read-only`, `stage-0`, `grep`
- **Zv'yazky (Backward / Forward):** ← `git status`, `cd <TARGET>` · → `gemini-env-python <SCRATCH_SCRIPT>`, `grep -n <TARGET>`, `sed -n <TARGET>`
- **Druzi / Oponenty / Neytralni:** Friends: `ls -la` → `grep` (`84`); `grep` → `grep -n` (`72`); `make <TARGET> doctor` (rate `1.000`) | Opponents: `rg -n` [`exit_code_127`] → `grep`; `ls -la` [`enoent`] → `mkdir -p` / perevirka batkivskoho shlyakhu | Neutrals: `ls -la` ↔ `gemini-env-python -c` (PMI `-0.104`), `grep` ↔ `gemini-env-python -c` (PMI `-0.048`)

### `C03_GIT_VCS_OPERATIONS` (3,414 vyklykiv, rate `0.867`)
- **Pryznachennya:** Keruvannya versiyamy Git ta GitHub CLI (`git status`, `diff`, `log`, `add`, `commit`, `gh api`, `gh pr view`).
- **Koly vykorystovuvaty:** Pered khvylyamy zmin, pid chas audytu dyfu, synkhronizatsiyi hilok i perevirky PR/CI.
- **Kontekst vykonannya:** Korin Git-repozytoriyu; obov'yazkova dyz'yunktnist Bernshteyna.
- **Tehy:** `git`, `gh`, `vcs`, `pr`, `ci`
- **Zv'yazky (Backward / Forward):** ← `cd <TARGET>`, `gemini-env-pytest`, `tqr_gate0_inspect` · → `git diff`, `git add`, `pre-commit`, `gh run list`
- **Druzi / Oponenty / Neytralni:** Friends: `git branch -m main` ↔ `git init` (PMI `12.010`); `gh api DELETE` ↔ `gh api PATCH` (PMI `11.787`) | Opponents: `git reset --hard` (`DESTRUCTIVE_GIT_RESET`, 48 hits) → `git status && git diff` / `git stash push` | Neutrals: `git status` ↔ `gemini-env-python -c` (PMI `-0.162`)

### `C04_TEST_LINT_QUALITY` (3,194 vyklykiv, rate `0.556`)
- **Pryznachennya:** Testuvannya, lintynh, typizatsiya ta perevirky bezpeky (`pytest`, `unittest`, `ruff`, `mypy`, `pyright`, `bandit`, `slotscheck`, `pre-commit`).
- **Koly vykorystovuvaty:** U tsykli Classic TDD (Red → Green → Refactor) ta pered zavershennyam zmin.
- **Kontekst vykonannya:** `gemini-env`, `${HOME}/src/editorial_corpus` abo OSS-paket u `${HOME}/src/projects/oss/`.
- **Tehy:** `pytest`, `ruff`, `mypy`, `pyright`, `tdd`, `lint`
- **Zv'yazky (Backward / Forward):** ← `gemini-env-python <SCRATCH_SCRIPT>`, `cd <TARGET>` · → `gemini-env-mypy`, `pyright`, `ruff format`, `okf_ccm_lint.py`
- **Druzi / Oponenty / Neytralni:** Friends: `ruff check .` → `ruff format .` (`45`); `gemini-env-ruff` → `gemini-env-mypy` (`103`); `mypy` → `pyright` (`53`) | Opponents: `gemini-env-ruff` [`exit_code_1`] → `gemini-env-ruff --fix`; `pytest` z nyzkym success rate (0.36–0.55) syhnalizuye RED-fazu TDD | Neutrals: `gemini-env-ruff` ↔ `gemini-env-python <SCRATCH_SCRIPT>` (PMI `-0.338`)

### `C05_TQR_HARNESS_AGENTS` (2,622 vyklykiv, rate `0.869`)
- **Pryznachennya:** Orkestratsiya TQR CLI (`.ai/bin/tqr`), kharnesu (`.ai/harness/*`), `qloom`/`quipu` ta MCP-instrumentiv ahenta.
- **Koly vykorystovuvaty:** Dlya Gate-0 inspektsiyi, PDD SpecKit/Rationale, ConcurrencyGate, bezpeky ta zapusku batarey.
- **Kontekst vykonannya:** `~/.config/tqr`, MCP `tqr`, `BypassSandbox=true`.
- **Tehy:** `tqr`, `harness`, `mcp`, `gate0`, `qloom`, `quipu`
- **Zv'yazky (Backward / Forward):** ← `tqr_catalog_search`, `tqr_battery_list`, `ls -la` · → `tqr_security_gate`, `tqr_proposal_rationale`, `tqr_classic_tdd`, `gemini-env-python <SCRATCH_SCRIPT>`
- **Druzi / Oponenty / Neytralni:** Friends: `code_graph.py` ↔ `gemini-env-ruff` (PMI `13.109`); `tiered_memory.py` ↔ `curriculum_gate.py` (PMI `12.050`) | Opponents: `.ai/bin/tqr <TARGET>` [`exit_code_2`] → `.ai/bin/tqr` (perevirka syntaksysu pidkomand) | Neutrals: `mcp:tqr:tqr_battery_invoke` ↔ `gemini-env-python <SCRATCH_SCRIPT>`

### `C06_editorial_corpus_PORTAL_EDITORIAL` (2,233 vyklykiv, rate `0.723`)
- **Pryznachennya:** Redaktsiynyy i portalnyy konveyer editorial_corpus (`python -m editorial_corpus`, `src/editorial_corpus/scripts/*`, MediaWiki API, `orthography`, `eloquence`).
- **Koly vykorystovuvaty:** Pid chas pidhotovky, zbahachennya, pravopysnoyi perevirky ta publikatsiyi statey `encyclopedia.example.org`.
- **Kontekst vykonannya:** `${HOME}/src/editorial_corpus`, `gemini-env`, dotrymannya pravyl 11, 14, 19, 25–34.
- **Tehy:** `editorial_corpus`, `mediawiki`, `orthography`, `eloquence`, `editorial`
- **Zv'yazky (Backward / Forward):** ← `scripts/security_gate.py`, `scripts/check_stubs.py` · → `scripts/batch_relink_mute_articles.py`, `eloquence_audit`, `orthography_chain`
- **Druzi / Oponenty / Neytralni:** Friends: `eloquence_chain` ↔ `eloquence_fsm` (PMI `12.787`); `eloquence_audit` ↔ `orthography_chain` | Opponents: `/wiki/<Title>` (`PORTAL_WIKI_PREFIX_404`, 99 hits) → `/<Title>`; vidsutnist UA-zaholovkiv (`HTTP_403_MISSING_UA_HEADERS`, 260 hits) | Neutrals: `python -m editorial_corpus` ↔ `ls -la`

### `C07_DOCX_MEDIA_CONVERSION` (404 vyklykiv, rate `0.964`)
- **Pryznachennya:** Konvertatsiya ta perevirka dokumentiv i media (`soffice`/LibreOffice, `pandoc`, `python-docx`, PyMuPDF/`fitz`, Pillow, WebP/EPS/TIF, `tesseract`).
- **Koly vykorystovuvaty:** Pry ekstrakti tekstiv iz hranok/PDF, formuvanni zvitiv DOCX/PDF abo rasteryzatsiyi ilyustratsiy.
- **Kontekst vykonannya:** WSL `/` (ne `/mnt/c`), `python-docx` API (Rule 6), statychnyy WebP (`n_frames==1`, Rule 26).
- **Tehy:** `docx`, `pdf`, `libreoffice`, `pandoc`, `media`, `webp`
- **Zv'yazky (Backward / Forward):** ← `mkdir -p`, `ls -lh` · → `pkill` (pislya headless LibreOffice), `rm <TEMP>`, `tesseract`
- **Druzi / Oponenty / Neytralni:** Friends: `convert` ↔ `tesseract` (PMI `12.109`); `libreoffice --headless --convert-to docx` ↔ `pkill` | Opponents: Pryama mutatsiya XML (`RAW_DOCX_XML_CORRUPTION`, 131 hits) → `python-docx Document()` | Neutrals: `pandoc` ↔ `ls -lh`

### `C08_DATABASE_NETWORK_API` (2,042 vyklykiv, rate `0.859`)
- **Pryznachennya:** Dostup do BD, konteyneriv i HTTP API (`docker exec editorial_corpus_mw_web/db`, `mysql`, SQLite, `curl`, `requests`, Airtable, GitHub/Context7 MCP).
- **Koly vykorystovuvaty:** Dlya introspektsiyi MCR-tablyts MediaWiki, perevirky lokalnoho Docker chy zovnishnikh API.
- **Kontekst vykonannya:** Lyshe cherez `WikiService` (`api.php`) na prodaksheni (Rule 12), `timeout=15..30s` (Rule 16), `.replace(r'\n', '\n')` (Rule 29).
- **Tehy:** `docker`, `mysql`, `curl`, `api`, `database`, `http`
- **Zv'yazky (Backward / Forward):** ← `gemini-env-python <SCRATCH_SCRIPT>`, `grep` · → `jq`, `gemini-env-python <SCRATCH_SCRIPT>`, `docker exec editorial_corpus_mw_db`
- **Druzi / Oponenty / Neytralni:** Friends: `curl <PDF>` ↔ `curl <TARGET> <PDF>` (PMI `12.109`); `docker exec editorial_corpus_mw_web` ↔ `purgeParserCache.php` | Opponents: `docker exec` [`exit_code_1`] → `WikiService` skrypt; `curl` bez UA [`http_403`] → Rule 11 zaholovky | Neutrals: `docker exec editorial_corpus_mw_web` ↔ `gemini-env-python <SCRATCH_SCRIPT>` (PMI `+0.439`)

### `C09_MEMPALACE_KNOWLEDGE_SYNC` (644 vyklykiv, rate `0.807`)
- **Pryznachennya:** Prostorovyy hraf pam'yati `MemPalace`, `context-mode` MCP, validatsiya OKF/CCM (`okf_ccm_lint.py`, `expel_db.py`) ta synkhronizatsiya GitHub About.
- **Koly vykorystovuvaty:** Pry zberezhenni rishen, poshuku istorychnoho kontekstu, stysnenni velykykh vyvodiv (`ctx_execute`) abo validatsiyi `.ai/`.
- **Kontekst vykonannya:** MCP `mempalace`, `context-mode`, `~/.config/tqr`.
- **Tehy:** `mempalace`, `context-mode`, `okf`, `knowledge`, `sync`
- **Zv'yazky (Backward / Forward):** ← `tqr_gate0_inspect`, `mempalace_list_drawers` · → `qloom_plan_waves`, `tqr_concurrency_gate`, `l0_budget.py`
- **Druzi / Oponenty / Neytralni:** Friends: `okf_ccm_lint.py` → `l0_budget.py`; `mcp:context-mode:ctx_execute` ↔ `tqr_gate0_inspect` | Opponents: `mempalace search GPU support` [`traceback`, 22 hits] → perevirka `conda list`/`pip` pered GPU-poshukom | Neutrals: `okf_ccm_lint.py` ↔ `gemini-env-python <SCRATCH_SCRIPT>`

### `C10_SCRATCH_AUTOMATION_PATTERNS` (11,845 vyklykiv, rate `0.868`)
- **Pryznachennya:** Vykonannya odnorazovykh i paketnykh skryptiv avtomatyzatsiyi (`scratch/*.py`, `2,561` skrypty: ETL `902`, utility `638`, PDF/OCR `589`, MediaWiki `464`, DOCX `402`).
- **Koly vykorystovuvaty:** Dlya bud-yakoyi netryvialnoyi lohiky, parsynhu, mihratsiyi danykh chy paketnoyi perevirky.
- **Kontekst vykonannya:** Shlyakh `<appDataDir>/brain/<cid>/scratch/&lt;script>.py`, zapusk cherez `gemini-env-python` (`BypassSandbox=true`).
- **Tehy:** `scratch`, `automation`, `python`, `etl`, `batch`
- **Zv'yazky (Backward / Forward):** ← `ls -la <TARGET>`, `grep <TARGET>`, `tqr_gate0_inspect` · → `ls -la <TARGET>`, `make <TARGET> doctor`, `make <TARGET> test-unit`
- **Druzi / Oponenty / Neytralni:** Friends: `gemini-env-python3 <SCRATCH_SCRIPT>` ↔ `make <TARGET> doctor` (rate `0.989`) | Opponents: `python -c <INLINE_PY>` (`INLINE_PYTHON_MULTILINE_GATE0`, 6,052 hits) → perenosyty v `scratch/*.py` | Neutrals: `gemini-env-python -c` ↔ `gemini-env-python <SCRATCH_SCRIPT>` (n=`1,091`, PMI `+0.157`)

---

## (b) Povnyy alfavitnyy reyestr kurovanykh komand i skryptiv

### b.1. Top-120 kanonichnykh komand iz sesiynoho mayninhu (alfavitnyy poryadok; povnyy perelik usikh 1,597 povtoryuvanykh form — u [`commands_atlas.quipu`](../../quipu/commands_atlas.quipu))

| # | Kanonichna komanda | Katehoriya | Vyklykiv | Uspikh | Zbiy | Rate | Poperedni (Backward) | Nastupni (Forward) |
| :-: | :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| 1 | `./manage.sh` | `C02` | 66 | 32 | 13 | 0.711 | `cd <TARGET>` (59), `echo` (6) | `cd <TARGET>` (46), `.ai/bin/tqr` (9) |
| 2 | `.ai/bin/tqr` | `C05` | 151 | 88 | 33 | 0.727 | `gemini-env-python -m pytest` (25), `.ai/bin/tqr --json` (23) | `.ai/bin/tqr <TARGET>` (25), `gemini-env-python okf_ccm_lint.py` (23) |
| 3 | `.ai/bin/tqr --json` | `C05` | 55 | 25 | 10 | 0.714 | `.ai/bin/tqr <TARGET> --json` (10), `gemini-env-pytest -v <TARGET>` (10) | `.ai/bin/tqr` (15), `cd <TARGET>` (15) |
| 4 | `${HOME}/.local/bin/uvx` | `C02` | 123 | 120 | 3 | 0.976 | `find -name -name` (30), `gemini` (27) | `gemini-env-npm` (40), `gemini` (22) |
| 5 | `/usr/bin/python3 -c <INLINE_PY>` | `C10` | 49 | 36 | 11 | 0.766 | `git status` (6), `ruff check .` (5) | `gh api graphql <TARGET>` (13), `git fetch origin` (11) |
| 6 | `/usr/bin/python3 <SCRATCH_SCRIPT>` | `C10` | 107 | 94 | 6 | 0.940 | `grep -n <TARGET>` (10), `which` (7) | `grep <TARGET>` (13), `gh api graphql <TARGET>` (7) |
| 7 | `bandit` | `C04` | 53 | 37 | 16 | 0.698 | `slotscheck -m` (30), `mypy` (26) | `pytest -n <TARGET>` (17), `typos` (16) |
| 8 | `cargo <TARGET>` | `C02` | 62 | 38 | 15 | 0.717 | `gemini-env-mypy <TARGET>` (17), `gemini-env-python -m pytest` (12) | `gemini-env-ruff <TARGET>` (18), `gemini-env-mypy <TARGET>` (18) |
| 9 | `cat` | `C02` | 375 | 313 | 35 | 0.899 | `gemini-env-python -c <INLINE_PY>` (73), `python3 -c <INLINE_PY>` (52) | `gemini-env-python -c <INLINE_PY>` (78), `gemini` (42) |
| 10 | `cat <TARGET>` | `C02` | 641 | 583 | 52 | 0.918 | `ls -la <TARGET>` (124), `ls <TARGET>` (107) | `ls -la <TARGET>` (87), `ls <TARGET>` (71) |
| 11 | `cd <TARGET>` | `C02` | 527 | 325 | 128 | 0.717 | `git status` (53), `ls -la <TARGET>` (47) | `git status` (66), `./manage.sh` (57) |
| 12 | `chmod <TARGET>` | `C01` | 74 | 57 | 11 | 0.838 | `mkdir -p <TARGET>` (22), `ls -la <TARGET>` (16) | `cd <TARGET>` (17), `gemini-env-python <SCRATCH_SCRIPT>` (7) |
| 13 | `conda search` | `C01` | 72 | 58 | 2 | 0.967 | `conda list` (33), `pip` (23) | `conda install cuda-libraries -y` (33), `mempalace mine .` (33) |
| 14 | `cp <TARGET>` | `C01` | 204 | 188 | 12 | 0.940 | `mkdir -p <TARGET>` (36), `gemini-env-python <SCRATCH_SCRIPT>` (29) | `gemini-env-python <SCRATCH_SCRIPT>` (24), `ls -la <TARGET>` (19) |
| 15 | `curl -s <TARGET> <URL>` | `C08` | 215 | 186 | 27 | 0.873 | `grep <TARGET>` (31), `gemini-env-python -c <INLINE_PY>` (30) | `gemini-env-python -c <INLINE_PY>` (38), `grep <TARGET>` (36) |
| 16 | `curl -s <URL>` | `C08` | 224 | 200 | 21 | 0.905 | `gemini-env-python -c <INLINE_PY>` (41), `docker exec editorial_corpus_mw_web <TARGET>` (26) | `gemini-env-python -c <INLINE_PY>` (42), `docker exec editorial_corpus_mw_web <TARGET>` (24) |
| 17 | `curl <URL>` | `C08` | 66 | 41 | 23 | 0.641 | `ls -la <TARGET>` (18), `cat <TARGET>` (12) | `source <TARGET>` (11), `export <TARGET>` (11) |
| 18 | `diff -u <TARGET>` | `C02` | 75 | 41 | 33 | 0.554 | `ls -la <TARGET>` (19), `grep <TARGET>` (13) | `grep <TARGET>` (12), `echo` (11) |
| 19 | `do` | `C02` | 53 | 40 | 6 | 0.870 | `for <TARGET>` (20), `for` (15) | `done` (36), `echo` (10) |
| 20 | `docker exec editorial_corpus_mw_db` | `C08` | 153 | 141 | 7 | 0.953 | `docker exec editorial_corpus_mw_web <TARGET>` (31), `gemini-env-python <SCRATCH_SCRIPT>` (21) | `gemini-env-python <SCRATCH_SCRIPT>` (35), `docker exec editorial_corpus_mw_web <TARGET>` (33) |
| 21 | `docker exec editorial_corpus_mw_db -u` | `C08` | 60 | 53 | 7 | 0.883 | `gemini-env-python <SCRATCH_SCRIPT>` (21), `grep <TARGET>` (14) | `gemini-env-python <SCRATCH_SCRIPT>` (20), `grep <TARGET>` (12) |
| 22 | `docker exec editorial_corpus_mw_web <TARGET>` | `C08` | 531 | 475 | 49 | 0.906 | `gemini-env-python -c <INLINE_PY>` (126), `python3 -c <INLINE_PY>` (50) | `gemini-env-python -c <INLINE_PY>` (117), `python3 -c <INLINE_PY>` (51) |
| 23 | `done` | `C02` | 71 | 53 | 7 | 0.883 | `do` (36), `for <TARGET>` (21) | `echo` (13), `for <TARGET>` (11) |
| 24 | `du <TARGET>` | `C02` | 52 | 44 | 2 | 0.957 | `ps` (16), `cat <TARGET>` (13) | `ps` (16), `cat <TARGET>` (13) |
| 25 | `echo` | `C01` | 726 | 532 | 114 | 0.824 | `ls -la <TARGET>` (87), `ls <TARGET>` (69) | `ls -la <TARGET>` (81), `grep <TARGET>` (66) |
| 26 | `echo <TARGET>` | `C01` | 55 | 41 | 11 | 0.788 | `echo` (17), `grep <TARGET>` (13) | `echo` (25), `grep <TARGET>` (12) |
| 27 | `env <TARGET>` | `C01` | 60 | 59 | 0 | 1.000 | `env <TARGET> --all-files` (13), `env <TARGET> -n` (6) | `env <TARGET> --all-files` (12), `env <TARGET> -m` (7) |
| 28 | `find <TARGET>` | `C02` | 48 | 31 | 6 | 0.838 | `ls -la <TARGET>` (10), `gemini-env-python -c <INLINE_PY>` (7) | `ls -la <TARGET>` (9), `grep -n <TARGET>` (6) |
| 29 | `find <TARGET> -maxdepth` | `C02` | 118 | 101 | 15 | 0.871 | `ls -la <TARGET>` (54), `find <TARGET> -maxdepth <TARGET>` (12) | `ls -la <TARGET>` (49), `gemini-env-python <SCRATCH_SCRIPT>` (18) |
| 30 | `find <TARGET> -maxdepth -name` | `C02` | 67 | 62 | 3 | 0.954 | `ls -la <TARGET>` (21), `which` (12) | `ls -la <TARGET>` (23), `ls <TARGET>` (6) |
| 31 | `find <TARGET> -maxdepth -type` | `C02` | 58 | 54 | 3 | 0.947 | `ls -la <TARGET>` (22), `ls <TARGET>` (10) | `ls -la <TARGET>` (16), `grep <TARGET>` (7) |
| 32 | `find <TARGET> -maxdepth <TARGET>` | `C02` | 71 | 61 | 10 | 0.859 | `ls -la <TARGET>` (22), `find <TARGET> -maxdepth` (8) | `ls -la <TARGET>` (21), `gemini-env-python <SCRATCH_SCRIPT>` (13) |
| 33 | `find <TARGET> -name` | `C02` | 240 | 137 | 34 | 0.801 | `ls -la <TARGET>` (56), `grep <TARGET>` (35) | `ls -la <TARGET>` (64), `grep <TARGET>` (41) |
| 34 | `find <TARGET> -type` | `C02` | 80 | 71 | 6 | 0.922 | `ls -la <TARGET>` (21), `echo` (6) | `ls -la <TARGET>` (16), `gemini-env-python <SCRATCH_SCRIPT>` (7) |
| 35 | `gemini` | `C02` | 271 | 247 | 11 | 0.957 | `cat <TARGET>` (90), `cat` (49) | `cat <TARGET>` (97), `ls -la <TARGET>` (55) |
| 36 | `gemini-env-mypy <TARGET>` | `C04` | 154 | 64 | 60 | 0.516 | `gemini-env-ruff <TARGET>` (111), `cd <TARGET>` (29) | `gemini-env-ruff <TARGET>` (30), `cd <TARGET>` (19) |
| 37 | `gemini-env-node <TARGET>` | `C01` | 67 | 39 | 25 | 0.609 | `ls <TARGET>` (9), `${HOME}/.local/bin/uvx` (9) | `${HOME}/.local/bin/uvx` (6), `ls <TARGET>` (6) |
| 38 | `gemini-env-npm` | `C01` | 52 | 31 | 21 | 0.596 | `gemini-env-npm <TARGET>` (40), `${HOME}/.local/bin/uvx` (20) | `gemini-env-npm <TARGET>` (40), `cat` (20) |
| 39 | `gemini-env-npm <TARGET>` | `C01` | 80 | 20 | 60 | 0.250 | `gemini-env-npm --json` (30), `gemini-env-npm` (30) | `gemini-env-npm` (50), `${HOME}/.local/bin/uvx` (20) |
| 40 | `gemini-env-pytest -q <TARGET>` | `C04` | 71 | 18 | 30 | 0.375 | `gemini-env-ruff <TARGET>` (23), `gemini-env-mypy <TARGET>` (17) | `gemini-env-ruff <TARGET>` (16), `gemini-env-python <SCRATCH_SCRIPT>` (16) |
| 41 | `gemini-env-pytest -v <TARGET>` | `C04` | 57 | 29 | 13 | 0.690 | `gemini-env-ruff <TARGET>` (15), `gemini-env-mypy` (14) | `gemini-env-ruff <TARGET>` (26), `cd <TARGET>` (16) |
| 42 | `gemini-env-pytest <TARGET>` | `C04` | 173 | 80 | 54 | 0.597 | `ls -la <TARGET>` (26), `gemini-env-ruff --fix <TARGET>` (24) | `gemini-env-ruff <TARGET>` (41), `gemini-env-ruff --fix <TARGET>` (33) |
| 43 | `gemini-env-pytest <TARGET> -q` | `C04` | 64 | 19 | 28 | 0.404 | `gemini-env-mypy <TARGET>` (13), `gemini-env-ruff <TARGET>` (9) | `gemini-env-ruff <TARGET>` (10), `gemini-env-mypy <TARGET>` (9) |
| 44 | `gemini-env-python -c <INLINE_PY>` | `C10` | 4633 | 3572 | 473 | 0.883 | `gemini-env-python <SCRATCH_SCRIPT>` (345), `ls -la <TARGET>` (168) | `gemini-env-python <SCRATCH_SCRIPT>` (371), `ls -la <TARGET>` (159) |
| 45 | `gemini-env-python -m pytest` | `C04` | 99 | 30 | 53 | 0.361 | `gemini-env-python scripts/venture_evaluator.py` (17), `gemini-env-ruff <TARGET>` (11) | `gemini-env-python okf_ccm_lint.py` (31), `gemini-env-ruff <TARGET>` (20) |
| 46 | `gemini-env-python -m pytest <TARGET>` | `C04` | 49 | 19 | 27 | 0.413 | `ls -la <TARGET>` (10), `gemini-env-python <SCRATCH_SCRIPT>` (8) | `gemini-env-ruff <TARGET>` (11), `gemini-env-python <SCRATCH_SCRIPT>` (8) |
| 47 | `gemini-env-python <SCRATCH_SCRIPT>` | `C10` | 4479 | 3245 | 573 | 0.850 | `gemini-env-python -c <INLINE_PY>` (375), `ls -la <TARGET>` (305) | `gemini-env-python -c <INLINE_PY>` (356), `ls -la <TARGET>` (268) |
| 48 | `gemini-env-python <TARGET>` | `C01` | 83 | 56 | 20 | 0.737 | `gemini-env-python <SCRATCH_SCRIPT>` (12), `gemini-env-python -c <INLINE_PY>` (8) | `gemini-env-python <SCRATCH_SCRIPT>` (8), `gemini-env-python scripts/publish_article.py` (7) |
| 49 | `gemini-env-python ideation_core_diamond_gate.py` | `C01` | 51 | 19 | 32 | 0.373 | `gemini-env-python okf_ccm_lint.py` (12), `gemini-env-python -m pytest` (8) | `gemini-env-python okf_ccm_lint.py` (22), `gemini-env-python scripts/venture_evaluator.py` (15) |
| 50 | `gemini-env-python expel_db.py` | `C01` | 135 | 116 | 19 | 0.859 | `ls -la <TARGET>` (37), `gemini-env-python -c <INLINE_PY>` (34) | `gemini-env-python -c <INLINE_PY>` (38), `gemini-env-python <SCRATCH_SCRIPT>` (21) |
| 51 | `gemini-env-python l0_budget.py` | `C01` | 71 | 48 | 22 | 0.686 | `gemini-env-python okf_ccm_lint.py` (30), `gemini-env-python .ai/harness/contracts.py` (14) | `gemini-env-python okf_ccm_lint.py` (20), `gemini-env-python <SCRATCH_SCRIPT>` (15) |
| 52 | `gemini-env-python okf_ccm_lint.py` | `C01` | 173 | 106 | 55 | 0.658 | `gemini-env-python -m pytest` (31), `gemini-env-python <SCRATCH_SCRIPT>` (29) | `gemini-env-python l0_budget.py` (33), `gemini-env-python <SCRATCH_SCRIPT>` (19) |
| 53 | `gemini-env-python scripts/ingest_target_resources.py` | `C06` | 58 | 38 | 19 | 0.667 | `ls -la <TARGET>` (10), `gemini-env-python <SCRATCH_SCRIPT>` (6) | `gemini-env-python <SCRATCH_SCRIPT>` (8), `mcp:tqr:tqr_gate0_inspect` (8) |
| 54 | `gemini-env-python scripts/publish_article.py` | `C06` | 51 | 10 | 3 | 0.769 | `gemini-env-python -c <INLINE_PY>` (20), `ls -la <TARGET>` (8) | `gemini-env-python -c <INLINE_PY>` (25), `ls -la <TARGET>` (10) |
| 55 | `gemini-env-python scripts/security_gate.py` | `C06` | 161 | 116 | 22 | 0.841 | `gemini-env-python <SCRATCH_SCRIPT>` (33), `gemini-env-python -c <INLINE_PY>` (26) | `gemini-env-python <SCRATCH_SCRIPT>` (28), `gemini-env-python -c <INLINE_PY>` (26) |
| 56 | `gemini-env-python3 <SCRATCH_SCRIPT>` | `C10` | 469 | 455 | 5 | 0.989 | `make <TARGET> doctor` (47), `gemini-env-python3 <TARGET>` (26) | `make <TARGET> doctor` (44), `make <TARGET> test-unit` (33) |
| 57 | `gemini-env-python3 <TARGET>` | `C01` | 136 | 130 | 2 | 0.985 | `gemini-env-python3 <SCRATCH_SCRIPT>` (19), `gemini-env-ruff <TARGET>` (19) | `gemini-env-ruff <TARGET>` (20), `gemini-env-python3 <SCRATCH_SCRIPT>` (18) |
| 58 | `gemini-env-ruff` | `C04` | 96 | 40 | 38 | 0.513 | `cd <TARGET>` (82), `gemini-env-pytest` (15) | `gemini-env-mypy` (50), `gemini-env-mypy <TARGET>` (32) |
| 59 | `gemini-env-ruff --fix <TARGET>` | `C04` | 87 | 64 | 15 | 0.810 | `gemini-env-ruff <TARGET>` (54), `gemini-env-pytest <TARGET>` (30) | `gemini-env-ruff <TARGET>` (30), `gemini-env-pytest <TARGET>` (23) |
| 60 | `gemini-env-ruff <TARGET>` | `C04` | 401 | 232 | 121 | 0.657 | `cd <TARGET>` (49), `gemini-env-pytest <TARGET>` (46) | `gemini-env-mypy <TARGET>` (144), `gemini-env-ruff --fix <TARGET>` (67) |
| 61 | `gh api <TARGET>` | `C03` | 167 | 133 | 34 | 0.796 | `git reset --hard <TARGET>` (13), `gh run view <TARGET>` (10) | `python -c <INLINE_PY>` (13), `ls -la <TARGET>` (13) |
| 62 | `gh pr view <TARGET> --json` | `C03` | 48 | 42 | 6 | 0.875 | `mcp:tqr:tqr_gate0_inspect` (8), `git status` (7) | `gh run list <TARGET> --json` (6), `mcp:tqr:tqr_gate0_inspect` (6) |
| 63 | `git <TARGET> add` | `C03` | 60 | 51 | 3 | 0.944 | `git <TARGET> status` (14), `git <TARGET> config user.email` (11) | `git <TARGET> push origin` (23), `git <TARGET> commit -m` (18) |
| 64 | `git <TARGET> status` | `C03` | 188 | 154 | 28 | 0.846 | `ls -la <TARGET>` (22), `echo` (20) | `ls -la <TARGET>` (34), `echo` (16) |
| 65 | `git add <TARGET>` | `C03` | 86 | 59 | 17 | 0.776 | `cd <TARGET>` (24), `git status` (21) | `git status` (15), `gemini-env-pre-commit --all-files` (14) |
| 66 | `git diff <TARGET>` | `C03` | 50 | 48 | 2 | 0.960 | `git status` (22), `grep <TARGET>` (8) | `git status` (8), `git status <TARGET>` (5) |
| 67 | `git fetch origin` | `C03` | 61 | 49 | 6 | 0.891 | `gh api graphql <TARGET>` (43), `python -c <INLINE_PY>` (15) | `git reset --hard <TARGET>` (44), `rm <TARGET>` (15) |
| 68 | `git show <TARGET>` | `C03` | 57 | 31 | 25 | 0.554 | `echo` (36), `gh api <TARGET>` (8) | `echo` (33), `cd <TARGET>` (4) |
| 69 | `git status` | `C03` | 466 | 429 | 23 | 0.949 | `cd <TARGET>` (59), `gemini-env-python <SCRATCH_SCRIPT>` (45) | `ls -la <TARGET>` (73), `cd <TARGET>` (44) |
| 70 | `git status <TARGET>` | `C03` | 50 | 43 | 1 | 0.977 | `git status` (12), `gemini-env-python <SCRATCH_SCRIPT>` (8) | `cd <TARGET>` (10), `ls -la <TARGET>` (9) |
| 71 | `grep` | `C02` | 54 | 41 | 8 | 0.837 | `ls -la <TARGET>` (6), `grep <TARGET>` (6) | `ls <TARGET>` (7), `python scripts/check_stubs.py` (5) |
| 72 | `grep -n <TARGET>` | `C02` | 559 | 487 | 72 | 0.871 | `grep <TARGET>` (131), `gemini-env-python <SCRATCH_SCRIPT>` (92) | `grep <TARGET>` (106), `gemini-env-python <SCRATCH_SCRIPT>` (104) |
| 73 | `grep <TARGET>` | `C02` | 1287 | 955 | 191 | 0.833 | `ls -la <TARGET>` (215), `gemini-env-python <SCRATCH_SCRIPT>` (121) | `ls -la <TARGET>` (167), `grep -n <TARGET>` (152) |
| 74 | `head -n <TARGET>` | `C02` | 231 | 209 | 21 | 0.909 | `ls -la <TARGET>` (78), `echo` (28) | `ls -la <TARGET>` (56), `grep -n <TARGET>` (25) |
| 75 | `jq <TARGET>` | `C02` | 50 | 47 | 3 | 0.940 | `echo` (11), `curl -sS <TARGET> <URL> <TARGET>` (11) | `echo` (11), `curl -sS <TARGET> <URL> <TARGET>` (9) |
| 76 | `ls -l <TARGET>` | `C02` | 69 | 48 | 21 | 0.696 | `gemini` (12), `gemini <TARGET>` (10) | `cat <TARGET>` (15), `git status` (10) |
| 77 | `ls -la` | `C02` | 68 | 62 | 6 | 0.912 | `ls <TARGET>` (15), `ls -la <TARGET>` (13) | `ls -la <TARGET>` (18), `which` (14) |
| 78 | `ls -la <TARGET>` | `C02` | 2002 | 1647 | 328 | 0.834 | `gemini-env-python <SCRATCH_SCRIPT>` (200), `grep <TARGET>` (156) | `gemini-env-python <SCRATCH_SCRIPT>` (228), `grep <TARGET>` (196) |
| 79 | `ls -lh <TARGET>` | `C02` | 175 | 159 | 9 | 0.946 | `gemini-env-python <SCRATCH_SCRIPT>` (44), `ls -la <TARGET>` (35) | `gemini-env-python <SCRATCH_SCRIPT>` (39), `ls -la <TARGET>` (22) |
| 80 | `ls <TARGET>` | `C02` | 672 | 558 | 111 | 0.834 | `ls -la <TARGET>` (131), `cat <TARGET>` (65) | `ls -la <TARGET>` (106), `cat <TARGET>` (100) |
| 81 | `make <TARGET> doctor` | `C02` | 75 | 75 | 0 | 1.000 | `gemini-env-ruff <TARGET>` (31), `gemini-env-python3 <SCRATCH_SCRIPT>` (26) | `gemini-env-python3 <SCRATCH_SCRIPT>` (24), `gemini-env-ruff <TARGET>` (16) |
| 82 | `make <TARGET> test-unit` | `C02` | 68 | 66 | 0 | 1.000 | `gemini-env-ruff <TARGET>` (22), `gemini-env-python3 <SCRATCH_SCRIPT>` (16) | `gemini-env-ruff <TARGET>` (32), `make <TARGET> doctor` (27) |
| 83 | `mcp:context-mode_context-mode:ctx_execute` | `C09` | 198 | 160 | 38 | 0.808 | `mcp:tqr:tqr_gate0_inspect` (13), `ls -la <TARGET>` (11) | `mcp:tqr:tqr_gate0_inspect` (11), `mcp:qloom:qloom_plan_waves` (10) |
| 84 | `mcp:mempalace:mempalace_search` | `C09` | 76 | 76 | 0 | 1.000 | `mcp:mempalace:mempalace_list_drawers` (13), `mkdir -p <TARGET>` (11) | `mcp:mempalace:mempalace_list_drawers` (12), `cat <TARGET>` (11) |
| 85 | `mcp:tqr:tqr_battery_invoke` | `C05` | 173 | 166 | 7 | 0.960 | `gemini-env-python okf_ccm_lint.py` (16), `curl -sS -m <URL>` (16) | `mcp:tqr:tqr_gate0_inspect` (17), `mcp:tqr:tqr_security_gate` (16) |
| 86 | `mcp:tqr:tqr_catalog_search` | `C05` | 56 | 56 | 0 | 1.000 | `ls -la <TARGET>` (16), `mcp:tqr:tqr_battery_list` (14) | `ls -la <TARGET>` (17), `mcp:tqr:tqr_battery_list` (12) |
| 87 | `mcp:tqr:tqr_concurrency_gate` | `C05` | 67 | 67 | 0 | 1.000 | `mcp:tqr:tqr_proposal_rationale` (13), `mcp:tqr:tqr_battery_invoke` (10) | `gemini-env-python <SCRATCH_SCRIPT>` (20), `mcp:tqr:tqr_classic_tdd` (13) |
| 88 | `mcp:tqr:tqr_decision_crucible` | `C05` | 68 | 67 | 1 | 0.985 | `gemini-env-python <SCRATCH_SCRIPT>` (20), `mcp:tqr:tqr_concurrency_gate` (14) | `gemini-env-python <SCRATCH_SCRIPT>` (10), `gemini-env-python -m pytest` (8) |
| 89 | `mcp:tqr:tqr_gate0_inspect` | `C05` | 379 | 374 | 5 | 0.987 | `gemini-env-python <SCRATCH_SCRIPT>` (39), `ls -la <TARGET>` (37) | `gemini-env-python <SCRATCH_SCRIPT>` (66), `ls -la <TARGET>` (54) |
| 90 | `mcp:tqr:tqr_proposal_rationale` | `C05` | 101 | 99 | 2 | 0.980 | `mcp:tqr:tqr_security_gate` (14), `ls -la <TARGET>` (12) | `gemini-env-python <SCRATCH_SCRIPT>` (21), `mcp:tqr:tqr_security_gate` (17) |
| 91 | `mcp:tqr:tqr_security_gate` | `C05` | 121 | 116 | 5 | 0.959 | `gemini-env-python <SCRATCH_SCRIPT>` (19), `mcp:tqr:tqr_proposal_rationale` (16) | `git status` (16), `mcp:tqr:tqr_proposal_rationale` (15) |
| 92 | `mempalace search GPU support` | `C09` | 55 | 11 | 44 | 0.200 | `python -c <INLINE_PY>` (22), `find <TARGET> -name` (22) | `pip` (33), `conda remove -y` (22) |
| 93 | `mkdir -p <TARGET>` | `C01` | 212 | 178 | 26 | 0.873 | `ls -la <TARGET>` (42), `rm <TARGET>` (41) | `mv <TARGET>` (60), `ls -la <TARGET>` (28) |
| 94 | `mv <TARGET>` | `C01` | 187 | 151 | 34 | 0.816 | `mkdir -p <TARGET>` (130), `rm <TARGET>` (34) | `mv scripts/convert_docx.py scripts/pdf_to_doc.py <TARGET>` (66), `mv scripts/extract_from_pdf_trg_register_to_tsv.py scripts/extract_image.py <TARGET>` (44) |
| 95 | `mypy` | `C04` | 101 | 41 | 56 | 0.423 | `ruff check .` (29), `pyright` (25) | `pyright` (68), `slotscheck -m` (50) |
| 96 | `mypy <TARGET>` | `C04` | 103 | 53 | 47 | 0.530 | `ruff check <TARGET>` (29), `mypy` (26) | `pyright <TARGET>` (31), `slotscheck -m` (22) |
| 97 | `pip` | `C01` | 134 | 124 | 6 | 0.954 | `mempalace search GPU support` (44), `ls <TARGET>` (39) | `python -c <INLINE_PY>` (61), `mempalace search GPU support` (33) |
| 98 | `ps` | `C02` | 86 | 81 | 2 | 0.976 | `cat <TARGET>` (22), `du <TARGET>` (19) | `cat <TARGET>` (32), `du <TARGET>` (19) |
| 99 | `pyright` | `C02` | 105 | 40 | 52 | 0.435 | `mypy` (69), `ruff check .` (22) | `slotscheck -m` (54), `mypy` (25) |
| 100 | `pyright <TARGET>` | `C02` | 49 | 26 | 22 | 0.542 | `mypy <TARGET>` (29), `ruff check <TARGET>` (23) | `pytest -q <TARGET>` (26), `ruff format <TARGET>` (11) |
| 101 | `pytest -q <TARGET>` | `C04` | 198 | 88 | 71 | 0.553 | `ruff format <TARGET>` (34), `mcp:tqr:tqr_gate0_inspect` (33) | `ruff format <TARGET>` (43), `ruff check <TARGET>` (38) |
| 102 | `python -c <INLINE_PY>` | `C10` | 239 | 157 | 75 | 0.677 | `pip` (39), `pip -y` (22) | `pip` (24), `mempalace search GPU support` (22) |
| 103 | `python scripts/check_stubs.py` | `C06` | 80 | 37 | 35 | 0.514 | `pyright` (17), `slotscheck -m` (13) | `mypy` (24), `pyright` (19) |
| 104 | `python3 -c <INLINE_PY>` | `C10` | 1061 | 914 | 116 | 0.887 | `ls -la <TARGET>` (90), `python3 <SCRATCH_SCRIPT>` (52) | `ls -la <TARGET>` (86), `python3 <SCRATCH_SCRIPT>` (70) |
| 105 | `python3 <SCRATCH_SCRIPT>` | `C10` | 378 | 270 | 51 | 0.841 | `python3 -c <INLINE_PY>` (72), `grep <TARGET>` (38) | `python3 -c <INLINE_PY>` (57), `grep <TARGET>` (43) |
| 106 | `python3 <TARGET>` | `C01` | 142 | 115 | 22 | 0.839 | `grep <TARGET>` (30), `python3 -c <INLINE_PY>` (18) | `grep <TARGET>` (33), `python3 .ai/harness/pbom.py` (16) |
| 107 | `rg -n <TARGET>` | `C02` | 240 | 179 | 58 | 0.755 | `ls -la <TARGET>` (55), `echo` (45) | `gemini-env-python <SCRATCH_SCRIPT>` (41), `echo` (37) |
| 108 | `rm <TARGET>` | `C01` | 244 | 186 | 24 | 0.886 | `mv <TARGET>` (36), `gemini-env-python <SCRATCH_SCRIPT>` (26) | `mkdir -p <TARGET>` (41), `python split_granka.py` (32) |
| 109 | `ruff check .` | `C04` | 97 | 55 | 38 | 0.591 | `pytest -q <TARGET>` (23), `ruff format <TARGET>` (22) | `ruff format .` (50), `mypy` (30) |
| 110 | `ruff check <TARGET>` | `C04` | 116 | 67 | 45 | 0.598 | `ruff format <TARGET>` (55), `pytest -q <TARGET>` (28) | `ruff format <TARGET>` (38), `mypy <TARGET>` (26) |
| 111 | `ruff format .` | `C04` | 57 | 35 | 19 | 0.648 | `ruff check .` (47), `pytest -q <TARGET>` (14) | `mypy` (24), `pyright` (22) |
| 112 | `ruff format <TARGET>` | `C04` | 128 | 81 | 40 | 0.669 | `ruff check <TARGET>` (42), `pytest -q <TARGET>` (41) | `ruff check <TARGET>` (59), `pytest -q <TARGET>` (34) |
| 113 | `sed -n <TARGET>` | `C02` | 201 | 192 | 7 | 0.965 | `grep <TARGET>` (55), `grep -n <TARGET>` (51) | `grep <TARGET>` (37), `grep -n <TARGET>` (31) |
| 114 | `sleep` | `C01` | 63 | 23 | 1 | 0.958 | `python3 <SCRATCH_SCRIPT>` (10), `gemini-env-python <SCRATCH_SCRIPT>` (9) | `python3 <SCRATCH_SCRIPT>` (11), `cat <TARGET> -n <TARGET>` (7) |
| 115 | `slotscheck -m` | `C02` | 81 | 42 | 34 | 0.553 | `pyright` (54), `mypy` (50) | `bandit` (30), `typos` (15) |
| 116 | `tail -n <TARGET>` | `C02` | 117 | 107 | 9 | 0.922 | `grep -n <TARGET>` (30), `cat <TARGET>` (29) | `grep -n <TARGET>` (29), `cat <TARGET>` (24) |
| 117 | `tar <TARGET>` | `C02` | 58 | 44 | 2 | 0.957 | `cd <TARGET>` (24), `ls -lh <TARGET>` (7) | `gemini-env-python <SCRATCH_SCRIPT>` (14), `ls -lh <TARGET>` (10) |
| 118 | `wc -l <TARGET>` | `C02` | 71 | 64 | 7 | 0.901 | `ls -la <TARGET>` (17), `echo` (10) | `gemini-env-python -c <INLINE_PY>` (12), `grep <TARGET>` (12) |
| 119 | `wc <TARGET>` | `C02` | 54 | 44 | 10 | 0.815 | `gemini-env-python okf_ccm_lint.py` (11), `tqr domain validate` (11) | `curl -s <URL>` (9), `(grep <TARGET>` (9) |
| 120 | `which` | `C02` | 308 | 194 | 78 | 0.713 | `gemini-env-python -c <INLINE_PY>` (67), `ls -la <TARGET>` (39) | `ls -la <TARGET>` (49), `find <TARGET> -name` (41) |

### b.2. Povnyy kataloh statychnykh tochok vkhodu proyektiv (alfavitnyy poryadok)

#### TQR Binary (`.ai/bin`) (1)
`tqr`

#### TQR Hook & Security Scripts (`.ai/scripts`) (11)
`awesome_guards_hook.py`, `compile_security_triad.py`, `fix_coding_frontmatter.py`, `hook_guard.py`, `ingest_security_preventions.py`, `log_prompt_hook.py`, `pqc_audit_2026.sh`, `pqc_tqr_rollout.py`, `query_security_triad.py`, `roster_hook.py`, `tqr_hook.py`

#### TQR Harness Modules (`.ai/harness`) (44)
`agent_judge.py`, `agent_redteam.py`, `agentless_runner.py`, `ideation_core_ideate.py`, `candidate_ranker.py`, `checkpoint.py`, `code_graph.py`, `concurrency_gate.py`, `consensus_rubric.py`, `context_compactor.py`, `context_gc.py`, `contracts.py`, `curriculum_tier.py`, `dialectical_debate.py`, `epistemic_abstention.py`, `experience_distiller.py`, `export_bundle.py`, `htn_planner.py`, `import_pipeline.py`, `l2_meta_harness.py`, `lats_tree.py`, `match_globs.py`, `mcp_sampling_gateway.py`, `merkle_attest.py`, `okf_graph.py`, `pbom.py`, `portfolio_tax_calc.py`, `progress_evaluator.py`, `reasoning_composer.py`, `replay.py`, `repomap.py`, `reward_reflector.py`, `rule_optimizer.py`, `saga_journal.py`, `schema_repair.py`, `searchkit.py`, `shadow_workspace.py`, `skill_harvester.py`, `snapshot.py`, `sop_runner.py`, `speculative_runner.py`, `tiered_memory.py`, `tunnels.py`, `vfs_staging.py`

#### editorial_corpus Makefile Targets (`src/editorial_corpus/Makefile`) (24)
`all`, `analyze`, `clean`, `clean-build`, `clean-env`, `clean-other`, `clean-pyc`, `clean-temp`, `clean-test`, `dev`, `dist`, `doctor`, `environment`, `format`, `help`, `install`, `lint`, `mine`, `pre-commit`, `security-check`, `test`, `test-all`, `test-integration`, `test-unit`

#### editorial_corpus CLI Subcommands (`python -m editorial_corpus`) (44)
`add-passport`, `add-template`, `add-term`, `add-title`, `ask`, `ask-articles`, `ask-pipeline`, `bot`, `build`, `check-authors`, `check-illustrations`, `collect-stats`, `compare-articles`, `compare-authors`, `contact-author`, `create-org-letter`, `create-pdf`, `create-report`, `daily-report`, `expel`, `export-md`, `format-dictionary`, `generate-key`, `list-category`, `manuscript-build`, `manuscript-parse`, `merge-docs`, `notify-author`, `notify-director`, `notify-published-author`, `notify-published-editor`, `parse`, `pdf-to-txt`, `process-emails`, `redirect-titles`, `run-workflow`, `scrape-letter`, `scrape-nbuv`, `scrape-scholar`, `search-slovnyk`, `send-daily-report`, `send-editor`, `sync-demand`, `upload-audio`

#### editorial_corpus Production & Audit Scripts (`src/editorial_corpus/scripts`) (134)
`additional_45_events.py`, `analyze_full_dryrun.py`, `audit_batch_1000.py`, `audit_batch_2000.py`, `audit_batch_500.py`, `audit_batch_5000_full.py`, `audit_recent_prod_links.py`, `auto_update_llms.sh`, `backup_production_pages.py`, `batch_enrich_all_existing.py`, `batch_enrich_published_articles.py`, `batch_relink_mute_articles.py`, `batch_verstka_media_sync.py`, `build_all_branches_llms.py`, `build_caption_index.py`, `build_chronology_page.py`, `build_corpus_db.py`, `build_corpus_db_v2.py`, `build_full_master_page.py`, `build_mw_event_portal_v3.py`, `build_mw_laboratoria_portal.py`, `build_nmt_edudeck.py`, `build_offline_ns0_index.py`, `build_podia_wikitext_and_bundle.py`, `build_terminus_master.py`, `build_tome5_articles_payload.py`, `build_verified_corpus_events.py`, `build_editorial_corpus_ontology_graph.py`, `check_corpus.py`, `check_ns.py`, `check_pdf_grankas.py`, `check_secret_rotation.py`, `check_titles.py`, `classify_candidates.py`, `clean_5000_bad_links.py`, `clean_chronology_sources.py`, `collect_5000_fixes.py`, `compile_deficiency_registries.py`, `connect_category_and_portal.py`, `connect_portals_and_fix_props.py`, `create_events_portal_page.py`, `deploy_agentic_gateway_prod.sh`, `deploy_architecture_prod.py`, `deploy_author_prostir_znan.py`, `deploy_author_template_upgrades.py`, `deploy_certified_verstka_media.py`, `deploy_laboratoria_prod_api.py`, `deploy_priority_3_docker.py`, `deploy_semantic_schemas_production.py`, `deploy_staged_events.py`, `deploy_tome5_p1_p2.py`, `deploy_tome5_printed_articles.py`, `enrich_all_existing_offline.py`, `enrich_gateway_llms.py`, `events_pipeline.py`, `expand_and_sanitize_noosphere_suite.py`, `extract_and_verify_history_events.py`, `extract_corpus_link_stats.py`, `extract_pdf_captions.py`, `extract_skipped_titles.py`, `factcheck_events_editorial_corpus_standards.py`, `fix_dirty_event_pages.py`, `fix_geography_category_prod.py`, `fix_hero_links_contrast.py`, `gate0_preinvocation_hook.py`, `generate_all_final_reports.py`, `generate_final_reports.py`, `generate_full_innovation_datasets.py`, `generate_human_vision_report_docx.py`, `generate_semantic_relink_plan.py`, `generate_statehood_chronology.py`, `generate_top100_authors_portal.py`, `inspect_abelard.py`, `inspect_abos.py`, `inspect_edge_cases.py`, `inspect_eps_metadata.py`, `inspect_file_namespace.py`, `inspect_manual_details.py`, `inspect_portal_captions.py`, `inspect_template_illustration.py`, `inspect_verstka_layout_metadata.py`, `inspect_xml_structure.py`, `master_factcheck_and_test.py`, `modernize_media_category.py`, `optimize_pagespeed_local_files.py`, `prepare_architecture_prod_deploy.py`, `prepare_laboratoria_innovations.py`, `prepare_staged_enrichment.py`, `prepare_staged_new_events.py`, `process_part_a_enrichment.py`, `process_part_b_corpus_dates.py`, `process_tome5_single_pass.py`, `prod_rollback.sh`, `publish_common_css.py`, `purify_chronograph.py`, `query_austro.py`, `query_prus.py`, `query_sample_db.py`, `relink_specific_editorial_corpus_articles.py`, `rollback_enrichment.py`, `rollback_production_pages.py`, `rollback_semantic_schemas.py`, `run_agentic_gateway_local.sh`, `search_all_corpus.py`, `search_template_name.py`, `security_gate.py`, `subcat_classifier.py`, `survey_image_position.py`, `survey_image_standards.py`, `survey_verstka.py`, `test_article_search.py`, `test_corpus_frequency_gate.py`, `test_manual_resolution.py`, `test_nltk_disambig.py`, `test_ocr_disambig.py`, `test_perceptual_hash.py`, `test_person_search.py`, `test_relink_nlp.py`, `test_slug_translit.py`, `test_tl.py`, `update_authors_portal.py`, `update_event_template.py`, `update_llms.py`, `update_moderation_category_links.py`, `update_mw_podia_golovna.py`, `update_navigator_on_podia.py`, `update_tsey_den_navigation.py`, `upload_chronology_page.py`, `upload_events_to_portal.py`, `verify_all_staged_content.py`, `verstka_media_master.py`, `verstka_media_pipeline.py`, `wiki_resilient.py`, `wsl_containers.py`

#### OSS Console Scripts (`pyproject.toml`, 25 packages)
- **ai-native-sdlc**: `sdlc` → `ai_native_sdlc.cli:main`
- **bounded-search**: `bounded-search` → `bounded_search.cli:main`, `searchkit` → `bounded_search.cli:main`
- **code-graph**: `code-graph` → `code_graph.cli:main`
- **concurrency-gate**: `concurrency-gate` → `concurrency_gate.cli:main`
- **eloquence-engine**: `eloquence-engine` → `eloquence_engine.cli:main`
- **expel**: `expel` → `expel.cli:main`
- **fuzz-state-machine**: `fsm-engine` → `fuzz_state_machine.cli:main`
- **hook-guard**: `hook-guard` → `hook_guard.cli:main`
- **l2-meta-harness**: `meta-harness` → `l2_meta_harness.cli:main`
- **mcp-chaining**: `mcp-chain` → `mcp_chaining.cli:main`
- **mempalace**: `mempalace` → `mempalace.cli:main`, `mempalace-mcp` → `mempalace.mcp_server:main`
- **oss-template**: `oss-template` → `oss_template.cli:main`
- **pause-effect**: `pause-effect` → `pause_effect.cli:main`
- **orthography**: `orthography` → `orthography.cli:main`
- **qloom**: `qloom` → `qloom.cli:main`
- **quipu**: `quipu` → `quipu.cli:main`
- **rationale-engine**: `rationale-engine` → `rationale_engine.cli:main`
- **roster-engine**: `roster-engine` → `roster_engine.cli:main`
- **semver-gate**: `semver-gate` → `semver_gate.cli:main`
- **skill-breed**: `skill-breed` → `skill_breed.cli:main`
- **skill-scanner**: `skill-scan` → `skill_scanner.cli:main`
- **ste-writer**: `ste-writer` → `ste_writer.cli:main`
- **tqr-core**: `tqr-core` → `tqr_core.cli:main`
- **tool-chaining**: `tool-chain` → `tool_chaining.cli:main`
- **editorial_corpus**: `editorial_corpus` → `editorial_corpus.cli:run`
