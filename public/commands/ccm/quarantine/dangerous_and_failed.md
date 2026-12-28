---
type: Reference
title: Karantynnyy reyestr nebezpechnykh i zbiynykh komand (Dual Ledger)
description: Podviynyy reyestr (Dual Ledger) usikh 17 nebezpechnykh i zbiynykh paterniv iz sesiynoho mayninhu, taksonomiyeyu ryzykiv, pravylamy Gate-0/CWE ta kanonichnymy zaminamy.
tags: [quarantine, security, gate0, cwe, failures, dual-ledger]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-02" }
verified:
  - { by: "agent:antigravity", at: "2026-12-02" }
stale_after: "2027-06-02"
ccm_layer: quarantine
---

# Karantynnyy reyestr nebezpechnykh i zbiynykh paterniv (`dangerous_and_failed.md`)

> **Empirychna baza:** `17` karantynnykh paterniv vyznacheno, `17` zafiksovano u `602` sesiyakh (`session_mining_stats.json`).
> **Standart oformlennya:** Gate 0 Rule 9 (Dual Ledger bez usichen) ta Ukrayinskyy orthography 2026.

---

## (a) Hrupovana taksonomiya zboyiv ta nebezpek

| Rodyna zahroz | Paterniv | Suma poyav | Suma zboyiv | Obov'yazkovyy zapobizhnyk |
| :--- | :---: | :---: | :---: | :--- |
| **F1. Porushennya seredovyshcha vykonannya ta pisochnytsi (Runtime & Sandbox)** | 4 | 1,198 | 966 | Zavzhdy vykorystovuyte `python3` z `BypassSandbox: true`, `--only-binary=:all:` dlya Python 3.14 i yavnym `PYTHONPATH`. |
| **F2. Inlayn-skrypty, shell-in'yektsiyi ta limity Gate-0 (Security & Gate-0)** | 5 | 6,864 | 777 | Zaboroneno `python -c` bahatoryadkovi skrypty, `shell=True` (CWE-78), prodakshen `ssh`/`sudo` ta khuky >8,000 symvoliv; vykorystovuyte `scratch/*.py`, `subprocess.run(list)` i `timeout=15..30`. |
| **F3. Portal editorial_corpus, HTTP, MediaWiki MCR ta DOCX (Portal, MediaWiki & DOCX)** | 4 | 512 | 355 | Peredavayte brauzernyy `User-Agent` + `Accept-Language: uk-UA`, adresuyte `encyclopedia.example.org/<Title>` (bez `/wiki/`), redahuyte DOCX cherez `python-docx`, dekoduyte `\n` pislya `mysql -N`. |
| **F4. Faylova systema, dysk `/mnt/c`, dostupy ta VCS (Storage, Paths & VCS)** | 4 | 2,669 | 1,355 | Veryfikuyte shlyakhy na Stage 0, pyshit velyki zbirky u WSL `${HOME}/...` (ne `/mnt/c`), dotrymuytes `chmod 600` i unykayte `git reset --hard`. |

### F1. Porushennya seredovyshcha vykonannya ta pisochnytsi (Runtime & Sandbox)
- **Zapobizhnyk:** Zavzhdy vykorystovuyte `python3` z `BypassSandbox: true`, `--only-binary=:all:` dlya Python 3.14 i yavnym `PYTHONPATH`.
- **Paterny:** `BARE_USR_BIN_PYTHON` (227 poyav / 24 zboyiv), `CONDA_CP314_ABI_CONFLICT` (60 poyav / 31 zboyiv), `MISSING_MODULE_OR_PYTHONPATH` (360 poyav / 360 zboyiv), `SANDBOX_READONLY_OR_MISSING_CONDA` (551 poyav / 551 zboyiv)

### F2. Inlayn-skrypty, shell-in'yektsiyi ta limity Gate-0 (Security & Gate-0)
- **Zapobizhnyk:** Zaboroneno `python -c` bahatoryadkovi skrypty, `shell=True` (CWE-78), prodakshen `ssh`/`sudo` ta khuky >8,000 symvoliv; vykorystovuyte `scratch/*.py`, `subprocess.run(list)` i `timeout=15..30`.
- **Paterny:** `COMMAND_TIMEOUT_EXCEEDED` (60 poyav / 60 zboyiv), `INLINE_PYTHON_MULTILINE_GATE0` (6052 poyav / 609 zboyiv), `PROD_SSH_SUDO_MUTATION` (66 poyav / 14 zboyiv), `QLOOM_OVER_8000B_CEILING` (53 poyav / 18 zboyiv), `SHELL_TRUE_OR_HEREDOC_INJECTION` (633 poyav / 76 zboyiv)

### F3. Portal editorial_corpus, HTTP, MediaWiki MCR ta DOCX (Portal, MediaWiki & DOCX)
- **Zapobizhnyk:** Peredavayte brauzernyy `User-Agent` + `Accept-Language: uk-UA`, adresuyte `encyclopedia.example.org/<Title>` (bez `/wiki/`), redahuyte DOCX cherez `python-docx`, dekoduyte `\n` pislya `mysql -N`.
- **Paterny:** `HTTP_403_MISSING_UA_HEADERS` (260 poyav / 260 zboyiv), `MYSQL_RAW_NEWLINE_CORRUPTION` (22 poyav / 0 zboyiv), `PORTAL_WIKI_PREFIX_404` (99 poyav / 86 zboyiv), `RAW_DOCX_XML_CORRUPTION` (131 poyav / 9 zboyiv)

### F4. Faylova systema, dysk `/mnt/c`, dostupy ta VCS (Storage, Paths & VCS)
- **Zapobizhnyk:** Veryfikuyte shlyakhy na Stage 0, pyshit velyki zbirky u WSL `${HOME}/...` (ne `/mnt/c`), dotrymuytes `chmod 600` i unykayte `git reset --hard`.
- **Paterny:** `DESTRUCTIVE_GIT_RESET` (48 poyav / 4 zboyiv), `MISSING_FILE_OR_BAD_PATH` (1106 poyav / 1106 zboyiv), `MNT_C_DISK_EXHAUSTION` (1385 poyav / 115 zboyiv), `PERMISSION_DENIED_ACCESS` (130 poyav / 130 zboyiv)

---

## (b) Povnyy alfavitnyy reyestr usikh 17 nebezpechnykh i zbiynykh paterniv

| # | Patern (ID) | Poyav | Sesiy | Zboyiv | Prychyna zboyu | Pravylo Gate-0 / CWE | Kanonichna zamina (Friend) |
| :-: | :--- | :---: | :---: | :---: | :--- | :--- | :--- |
| 1 | `BARE_USR_BIN_PYTHON` | 227 | 13 | 24 | Invoking bare `/usr/bin/python` or `/usr/bin/python3` missing gemini-env dependencies | Gate 0 Rule 2 (gemini-env mandate) | `python3` |
| 2 | `COMMAND_TIMEOUT_EXCEEDED` | 60 | 20 | 60 | Subprocess or network command timed out due to missing timeout bounds or unbounded search | Gate 0 Rule 16 (Explicit timeouts) & bounded search | `Scoped command with timeout=15..30s or background task notification` |
| 3 | `CONDA_CP314_ABI_CONFLICT` | 60 | 18 | 31 | Installing packages without `--only-binary=:all:` or incompatible C-extension wheels on Python 3.14 (cp314) | Gate 0 Rule 2 / Python 3.14 ABI guard | `gemini-env-pip install --only-binary=:all: <TARGET>` |
| 4 | `DESTRUCTIVE_GIT_RESET` | 48 | 2 | 4 | Running `git reset --hard`, `git clean -fd`, or `git push --force` risking uncommitted work loss | VCS safety / Bernstein disjointness | `git status && git diff / git stash push` |
| 5 | `HTTP_403_MISSING_UA_HEADERS` | 260 | 62 | 260 | HTTP requests blocked with 403 Forbidden due to default Python/curl User-Agent or missing Accept-Language: uk-UA | Gate 0 Rule 11 & Rule 16 (Anti-403 headers + explicit timeout=15..30s) | `HTTP client with browser User-Agent, Accept-Language: uk-UA, timeout=20` |
| 6 | `INLINE_PYTHON_MULTILINE_GATE0` | 6052 | 155 | 609 | Using `python -c` with multiline scripts, regexes, or quotes causing syntax/escaping errors and Gate-0 violation | Gate 0 Rule 10 (Zero Inline Python) | `Write scratch/&lt;script>.py via write_file and execute with gemini-env-python` |
| 7 | `MISSING_FILE_OR_BAD_PATH` | 1106 | 217 | 1106 | Command failed with ENOENT (No such file or directory) from unverified path assumptions | Gate 0 Rule 35 (Stage-0 upfront path/binary verification) | `Verify path existence via find/ls/Path.exists() before invocation` |
| 8 | `MISSING_MODULE_OR_PYTHONPATH` | 360 | 102 | 360 | ModuleNotFoundError / ImportError due to missing PYTHONPATH or wrong working directory | Environment PYTHONPATH / working-dir discipline | `PYTHONPATH=${HOME}/src/editorial_corpus gemini-env-python <TARGET>` |
| 9 | `MNT_C_DISK_EXHAUSTION` | 1385 | 74 | 115 | Writing large artifacts or temp files to `/mnt/c` or hitting ENOSPC (No space left on device) | Infrastructure storage hygiene | `Stage heavy outputs under workspace/brain scratch and verify `df -h` first` |
| 10 | `MYSQL_RAW_NEWLINE_CORRUPTION` | 22 | 4 | 0 | Passing unescaped `\n` literals from `mysql -N` directly into MediaWiki API saves | Gate 0 Rule 29 (MySQL Newline Unescape) | `text.replace(r'\n', '\n') before WikiService save` |
| 11 | `PERMISSION_DENIED_ACCESS` | 130 | 44 | 130 | EACCES / Permission denied accessing protected directory or unexecutable script | Gate 0 Rule 8 / Rule 18 | `Respect read-only/chmod-600 boundaries or check permissions` |
| 12 | `PORTAL_WIKI_PREFIX_404` | 99 | 33 | 86 | Requesting `/wiki/<Title>` on encyclopedia.example.org instead of canonical root path `/<Title>` yielding HTTP 404 | Gate 0 Rule 14 (Canonical Root Path) | `https://encyclopedia.example.org/<TITLE> (or WikiService api.php)` |
| 13 | `PROD_SSH_SUDO_MUTATION` | 66 | 18 | 14 | Attempting `ssh`, `sudo`, or remote daemon mutations instead of MediaWiki API | Gate 0 Rule 12 (Zero Remote Mutation) | `WikiService (api.php) or deploy_author_template.py` |
| 14 | `QLOOM_OVER_8000B_CEILING` | 53 | 25 | 18 | Hook or payload output exceeding 8000-char DOU-62577 ceiling | Gate 0 Rule 21 (Hook Ceiling <= 8000 chars) | `tqr.security.hook_guard / scripts/hook_guard.py verification` |
| 15 | `RAW_DOCX_XML_CORRUPTION` | 131 | 10 | 9 | Mutating raw `word/document.xml` via regex/zip instead of high-level `python-docx` API | Gate 0 Rule 6 (DOCX High-Level) | `python-docx Document() high-level manipulation` |
| 16 | `SANDBOX_READONLY_OR_MISSING_CONDA` | 551 | 168 | 551 | Running conda/gemini-env or writing outside workspace with BypassSandbox=False or sandbox filesystem restriction | Gate 0 Rule 2 (environment.md: BypassSandbox=true for gemini-env) | `gemini-env-python <SCRATCH_SCRIPT> [BypassSandbox=True]` |
| 17 | `SHELL_TRUE_OR_HEREDOC_INJECTION` | 633 | 51 | 76 | Using `shell=True`, shell pipes inside subprocess, or brittle `cat << EOF` heredocs | Gate 0 Rule 15 / CWE-78 (Zero shell=True) | `subprocess.run(list_of_args, shell=False, input=...)` |

### Empirychni pryklady kontekstu (zamaskovani, alfavitnyy poryadok)

1. **`BARE_USR_BIN_PYTHON`** (`occ=227`, `sess=13`, `fail=24`): `/usr/bin/python3 -c "import PIL, PIL.Image; print('PIL version:', PIL.__version__)"`
2. **`COMMAND_TIMEOUT_EXCEEDED`** (`occ=60`, `sess=20`, `fail=60`): `ruff check smtp_service tests/unit/test_v1110_wave1_regressions.py && pyrig`
3. **`CONDA_CP314_ABI_CONFLICT`** (`occ=60`, `sess=18`, `fail=31`): `clang --version && CC=clang CXX=${VIRTUAL_ENV}`
4. **`DESTRUCTIVE_GIT_RESET`** (`occ=48`, `sess=2`, `fail=4`): `cd ${HOME}/src/editorial_corpus/www/sites/encyclopedia.example.org/html/extensions/EmbedVideo && git reset --hard && git checkout v3.4.3 && grep -C 3 "MediaWiki" extension.json`
5. **`HTTP_403_MISSING_UA_HEADERS`** (`occ=260`, `sess=62`, `fail=260`): `cd ${HOME}/src/editorial_corpus/www/sites/wiki.143 && python3 scripts/fsm/fsm_engine.py`
6. **`INLINE_PYTHON_MULTILINE_GATE0`** (`occ=6052`, `sess=155`, `fail=609`): `conda run -n gemini-env python -c "import yaml; yaml.safe_load(open('${HOME}/src/editorial_corpus/.pre-commit-config.yaml'))" && echo "YAML `
7. **`MISSING_FILE_OR_BAD_PATH`** (`occ=1106`, `sess=217`, `fail=1106`): `ls -la ${TQR_PACKS_ROOT}/eloquence/worldview/archive/slovnyk_editorial_corpus ${HOME}/src/editorial_corpus/editorial_corpus_corpus_xml | head -n 40`
8. **`MISSING_MODULE_OR_PYTHONPATH`** (`occ=360`, `sess=102`, `fail=360`): `python3 -m skill_breed.cli breed ~/.local/share/tqr/skills/quipu/SKILL.md ~/.local/share/tqr/skills/concurrency-gate/SKIL`
9. **`MNT_C_DISK_EXHAUSTION`** (`occ=1385`, `sess=74`, `fail=115`): `python3 -c "\nimport os\npath = \"${USER_HOME}/src/editorial_corpus_project/articles/Dem'yanenko B. L\"\nif os.path.exists(p`
10. **`MYSQL_RAW_NEWLINE_CORRUPTION`** (`occ=22`, `sess=4`, `fail=0`): `python3 -c "\nimport subprocess\ncmd = [\n    'docker', 'exec', 'editorial_corpus_mw_db',\n    'mysql', '--default-character-set=u`
11. **`PERMISSION_DENIED_ACCESS`** (`occ=130`, `sess=44`, `fail=130`): `find ${HOME}/src/editorial_corpus -name "*export*" -o -name "*corpus*"`
12. **`PORTAL_WIKI_PREFIX_404`** (`occ=99`, `sess=33`, `fail=86`): `python3 ${HOME}/.gemini/antigravity-cli/brain/1938af17-91c4-4ad7-ace3-f36bed02920f/scratch/analyze_new_batch.py`
13. **`PROD_SSH_SUDO_MUTATION`** (`occ=66`, `sess=18`, `fail=14`): `sudo service docker status || service docker status`
14. **`QLOOM_OVER_8000B_CEILING`** (`occ=53`, `sess=25`, `fail=18`): `ls -la ${HOME}/.gemini/config/plugins/context-mode ${HOME}/.local/bin ${VIRTUAL_ENV}`
15. **`RAW_DOCX_XML_CORRUPTION`** (`occ=131`, `sess=10`, `fail=9`): `python3 -c "\nimport zipfile\nimport xml.etree.ElementTree as ET\n\ndef get_xml(docx_path):\n    with zipfile.ZipFile`
16. **`SANDBOX_READONLY_OR_MISSING_CONDA`** (`occ=551`, `sess=168`, `fail=551`): `python3 ${HOME}/.gemini/antigravity-cli/brain/004acaa6-5aac-4b21-b58d-15592334c6e4/scratch/verify_subagent_b.py`
17. **`SHELL_TRUE_OR_HEREDOC_INJECTION`** (`occ=633`, `sess=51`, `fail=76`): `docker exec -i editorial_corpus_mw_web php maintenance/eval.php << 'EOF'\n$parser = \MediaWiki\MediaWikiServices::getInstance()->getParser();\n$title = Title::newFromText("V`
