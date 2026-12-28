---
type: "Runbook"
title: "Forge & Multi-Track Portfolio Maintenance Master Prompt"
description: "Recurring 7-block Ukrainian+English master prompt, 1-line /swarm slash-command variant, and parameter table for TQR Forge, Enterprise Hub, .factory/ privacy firewall, OSS/Prototype promotion, ~/src/projects shipping, and profile sync."
tags: ["tqr", "software_factory", "forge", "portfolio", "conveyor", "prompt", "privacy", "oss"]
status: "active"
generated:
  by: "agent:prompt-skill"
  at: "2026-12-18T15:40:00Z"
verified: []
stale_after: "2027-06-18"
x-tqr-ccm-layer: "runbooks"
x-tqr-memory-class: "procedural"
x-tqr-version: "2027.01.07"
---

# Forge & Multi-Track Portfolio Maintenance Master Prompt

**BLUF:** Tsey runbook fiksuye povtoryuvanyy mayster-prompt dlya povnoho tsyklu obsluhovuvannya multytrekovoho portfelya (`tqr`, `oss`, `prototypes`, `enterprise`, `heritage`, `hub`) cherez lokalnyy Forge (`<bind_host>:8001`), Enterprise Hub, `.factory/` Privacy Firewall ta finalnu synkhronizatsiyu `contributor/README.md` i `contributor.github.io/#ai-lab`.

- **Domain Router:** [`../ccm/README.md`](../ccm/README.md)
- **Skill Companion:** [`../../../skills/forge-portfolio-conveyor/SKILL.md`](../../../skills/forge-portfolio-conveyor/SKILL.md)
- **Privacy & Release Gates:** [`../../../skills/forge-portfolio-conveyor/references/privacy_and_release_gates.md`](../../../skills/forge-portfolio-conveyor/references/privacy_and_release_gates.md)

---

## 1. Short 1-Line Slash-Command Invocation

Dlya shchodennoho abo shchotyzhnevoho zapusku v Antigravity CLI vykorystovuyte kompaktnyy 1-ryadkovyy vyklyk:

```text
/swarm /forge-portfolio-conveyor tracks=all api=http://<bind_host>:8001 promote=git-cortex,pulse-spine,undo-fix-gate privacy=.git/info/exclude push_gate=WAITING_HUMAN sync_profile=true
```

Shvydkyy audyt bez zmin (dry-run):

```text
/swarm /forge-portfolio-conveyor tracks=oss,prototypes,enterprise api=http://<bind_host>:8001 mode=audit-only privacy_check=strict push_gate=DRY_RUN
```

---

## 2. Full Structured Master Prompt (7 Deterministic Blocks)

Skopiyuyte ta adaptuyte zminni z tablytsi parametriv (Rozdil 3) pered zapuskom.

```markdown
Vykonay povnyy determinovanyy tsykl obsluhovuvannya ekosystemy TQR ta portfelya `~/src/projects` za 7 blokamy nyzhche. Dotrymuysya Gate 0 (`BypassSandbox: true` dlya `gemini-env` ta `bin/tqr`, bez `python -c`, bez shell-lantsyuzhkiv `&&`/`;`/`|`).

### Blok 1. Context & `:8001/api-reference`
1. Perevir dostupnist lokalnoho servera `http://<bind_host>:8001/health` ta prochytay `http://<bind_host>:8001/api-reference` i `/openapi.json`. Yakshcho server ne zapushcheno — startuy `tqr serve --host <bind_host> --port 8001` u fonovomu rezhymi.
2. Zapusty bazovu diahnostyku: `tqr doctor`, `tqr maintain --mode full --json`, `tqr domain validate` ta `tqr portfolio audit --track all --offline --json`.
3. Zvir aktualnyy stan reyestriv cherez `GET /v1/registry/summary` ta `GET /api/v1/forge/summary`.

### Blok 2. Enterprise Hub, SYN Economy, 360° Hiring & Marketplace
1. Perevir stan korporatyvnoyi struktury ta writing_studio / ideation_os v49.0: `tqr enterprise org`, `tqr enterprise ideation_core-v49`, `tqr enterprise accounting`, `GET /api/v1/enterprise/hub/profiles`.
2. Sklych korotki koordynatsiyni narady cherez `POST /api/v1/enterprise/hub/meetings/convene` (`obeya_standup`, `council_of_experts`, `trade_union_assembly`).
3. Vidkryy vakansiyi (`POST /api/v1/enterprise/hub/labor/vacancies`) ta zakripy vykonavtsiv (`/claim`). Dlya klyuchovykh zavdan vidkryy proyekty na marketpleysi (`POST /api/v1/enterprise/hub/marketplace/projects`, `voting_method: "quadratic"`), poday stavky (`/bids`), provedy holosuvannya (`/votes`) ta prysudy vykonannya (`/adjudicate`).
4. Stvory Master Epic i khvylovi zadachi v Jira (`POST /api/v1/enterprise/hub/jira/issues`, doshka `software_factory`) ta zafiksuy start u `#corp` Live Chat (`POST /api/v1/enterprise/hub/channels/{id}/messages`).

### Blok 3. Forge Issues & Staging PR Conveyor
1. Onovy indeks repozytoriyiv Forge: `POST /api/v1/forge/repos/refresh` ta perevir spysok trekiv (`GET /api/v1/forge/repos`).
2. Stvory abo onovy Forge Issues (`POST /api/v1/forge/issues`) dlya kozhnoyi khvyli robit (privacy firewall, promotion, portfolio remediation, profile sync).
3. Dlya kozhnoho zminenoho repozytoriyu prohanyay staging conveyor: `GET /api/v1/forge/repos/{slug}/staging/status` -> `POST /api/v1/forge/repos/{slug}/staging/stage` -> `POST /api/v1/forge/repos/{slug}/staging/commit`.
4. Vidkryvay lokalni Pull Requests (`POST /api/v1/forge/pulls`), zapuskay radu ohlyadu (`POST /api/v1/forge/pulls/{pr_id}/council`) ta finalizuy review (`POST /api/v1/forge/pulls/{pr_id}/review`). Synkhronizuy stan cherez `POST /api/v1/forge/reconcile` ta `GET /api/v1/forge/kanban`.

### Blok 4. OSS & Prototype Promotion Gate with Zero-Internal-Leak Check
1. Otsiny kandydativ na promotsiyu (`prototypes -> oss`, `heritage -> oss`, abo vynesennya u publichnyy OSS, zokrema `{promote_candidates}`).
2. Vykonay **Zero-Internal-Leak Check**:
   - Perevir `LOCAL_ONLY_PRIVATE_SLUGS` (`editorial_corpus-citeguard`, `editorial_corpus-zeigarnik-citation-verifier`, `tqr`, `tqr-engine`, `tqr-core`) — zhoden pryvatnyy slug ne mozhe otrymaty publichnyy remote abo `--public`.
   - Dlya publichnykh OSS-repozytoriyiv (okrim `tqr*`) perevir vidsutnist vnutrishnikh zhadok (`tqr`, `editorial_corpus_bot`, lokalnykh shlyakhiv `${HOME}/`, vnutrishnikh tokeniv) u vidstezhuvanykh faylakh (`git grep`).
3. Pidtverd prokhodzhennya testiv i linteriv pered promotsiyeyu: `pytest`, `ruff check`, `mypy --strict`, `cargo test` (dlya Rust-kreytiv) ta `tqr security-gate`.

### Blok 5. Privacy & `.factory/` Anti-GitHub Firewall
1. Harantuy, shcho `.factory/` ta `.factory` dodani vyklyuchno u lokalnyy `<repo>/.git/info/exclude` v usikh git-repozytoriyakh (`~/src/projects/*`, `~/src/contributor*`, `~/src/Ukrainian-*`, `~/src/tqr-engine`).
2. **Zhorstka zaborona:** `.factory/` NIKOLY ne dodayetsya u publichnyy `.gitignore` i NIKOLY ne vidstezhuyetsya v git. Perevir `git ls-files .factory` u 100% repozytoriyiv — rezultat maye buty porozhnim (`0` fayliv).
3. Perevir spratsyuvannya fail-closed zakhystu u `git_staging.py`, `tqr portfolio` (`cache_leaks`) ta pre-push bar'yera u `~/src/projects/ship.sh`.

### Blok 6. `~/src/projects` Final Commit/Tag/Push Execution
1. Perevir robochi dereva v `~/src/projects/{oss,prototypes,enterprise,heritage}/*`, `~/src/contributor*`, `~/src/Ukrainian-*`, `~/src/tqr-engine`.
2. Sformuy chysti komity (Conventional Commits 1.0.0) ta pidhotuy `SemVer`/`CalVer` tehy.
3. Vykonay `~/src/projects/ship.sh` (abo zupynys u `ONE_WAY_DOOR` -> `WAITING_HUMAN` pered `git push` / `gh release create`, yakshcho `push_gate=WAITING_HUMAN`). Publikuy lyshe pislya uspishnoho prokhodzhennya vsikh pre-push perevirok.

### Blok 7. `contributor/README.md` & `contributor.github.io/#ai-lab` Sync
1. Provedy 4-storonnyu zvirku (4-surface parity): lokalni repozytoriyi <-> `gh repo list` <-> `~/src/contributor/README.md` <-> `~/src/contributor.github.io/assets/js/catalog.js` ta sektsiya `#ai-lab`.
2. Onovy opysy, kilkist proyektiv, posylannya na novi OSS-relizy ta temy GitHub (`gh repo edit`) bez rozkryttya zhodnoho pryvatnoho repozytoriyu z `LOCAL_ONLY_PRIVATE_SLUGS`.
3. Zbery finalnyy zvit iz tochnymy ID (Forge Issues, Jira, Marketplace), rezultatamy testiv i statusom parity.
```

---

## 3. Parameter Table & Customization Variables

| Parameter | Default Value | Allowed Values | Purpose |
| :--- | :--- | :--- | :--- |
| `tracks` | `all` | `all`, `oss`, `prototypes`, `enterprise`, `heritage`, `hub` | Selects repository tracks for `tqr portfolio` and Forge discovery. |
| `api` | `http://<bind_host>:8001` | Loopback URL (`<bind_host>` / `localhost`) | Base URL for Forge, Enterprise Hub, and OpenAPI `/api-reference`. |
| `promote_candidates` | `git-cortex,pulse-spine,undo-fix-gate` | Comma-separated repo slugs | Repositories targeted for `prototypes/internal -> oss` promotion. |
| `private_slugs` | `editorial_corpus-citeguard,editorial_corpus-zeigarnik-citation-verifier,tqr,tqr-engine,tqr-core` | Comma-separated repo slugs | `LOCAL_ONLY_PRIVATE_SLUGS` blocked from public GitHub exposure. |
| `privacy_exclude` | `.git/info/exclude` | `.git/info/exclude` (fixed) | Local-only exclude target for `.factory/` and `.factory`; never `.gitignore`. |
| `mode` | `execute` | `execute`, `audit-only`, `dry-run` | Controls whether commits, tags, and Forge mutations are applied. |
| `push_gate` | `WAITING_HUMAN` | `WAITING_HUMAN`, `SHIP_SH`, `DRY_RUN` | Enforces `ONE_WAY_DOOR` pause before `git push` or runs `ship.sh` directly. |
| `wave_size` | `4` | `1..6` | Maximum parallel Bernstein-disjoint subagents per execution wave. |
| `sync_profile` | `true` | `true`, `false` | Toggles Block 7 parity sync for `contributor/README.md` and `#ai-lab`. |
