# Privacy Firewall & Release Gates (`forge-portfolio-conveyor`)

This reference defines the non-negotiable security, privacy, and release invariants enforced across Blocks 4, 5, and 6.

## 1. Staging Perimeter & `.factory/` Anti-GitHub Firewall (`PF-01..PF-08`)

| Rule | Requirement | Enforcement Point |
| :--- | :--- | :--- |
| **PF-01** | `.factory/` and `.factory` MUST live only in `<repo>/.git/info/exclude`; `create_forge_repository(init_factory=True)` writes `.factory/factory.yaml` on disk and appends to `.git/info/exclude` ONLY (never staged or committed). | `tqr/forge/git_staging.py` + batch exclude script |
| **PF-02** | `.factory/` and perimeter filenames (`RUBRIC.md`, `LIVING_MEMORY.md`, `LOOPS.md`, `AGENTS.md`, `GEMINI.md`, `CLAUDE.md`) MUST NEVER be added to public `.gitignore`. | `tqr.factory.egress_perimeter` + `git diff` review |
| **PF-03** | Zero `.factory/` or `PERIMETER_ONLY_PATHS` files may be tracked in git (`git ls-files` clean). | `tqr.portfolio.manager` (`cache_leaks`) + `ship.sh` |
| **PF-04** | Staging or committing `.factory/` or any `PERIMETER_ONLY_PATHS` (`RUBRIC.md`, `LIVING_MEMORY.md`, `LOOPS.md`, `AGENTS.md`, `GEMINI.md`, `CLAUDE.md`, `scripts/verify_factory.py`, `tests/test_formal_and_loop_factory.py`, `spec/*.tla`, `spec/*.cfg`, `spec/formal_covered_hashes.json`) on non-`local_only` / public repos fails closed. | `tqr/forge/git_staging.py` (`stage_paths`, `commit_staged`) |
| **PF-05** | **Staging Perimeter Relocation:** Internal loop/agent/formal/factory artifacts relocate out of public worktrees into `~/.local/share/tqr/var/factory/staging_perimeter/<slug>/` (`0o700` dirs, `0o600` files) with SHA-256 `PERIMETER_MANIFEST.json`. | `tqr factory egress-gate --relocate-to-perimeter` |
| **PF-06** | **4-Surface Egress PII/Local-Path/History/Artifact Sentinel:** Fail-closed inspection across (1) tracked/untracked source & packaging (`MANIFEST.in`, `pyproject.toml`, `.gitignore`), (2) full Git history (`git rev-list --objects --all`, commit metadata/messages, reachable blobs), (3) build artifacts (`dist/*.whl`, `dist/*.tar.gz`, `*.zip`), and (4) CI/workflow files (`.github/**`, `.pre-commit-config.yaml`, `Makefile`, `Dockerfile`) blocking perimeter leaks, workstation paths (`/home/<user>`, `/mnt/c/Users/`, `C:\Users\`, `host-venv/envs/`), internal brand leaks (`tqr` in non-`tqr*` repos, `public_pack`, `@example.org`), and PII/secrets. | `tqr.factory.egress_perimeter.audit_public_egress` |
| **PF-07** | **Forge & Portfolio Release Gate:** Public Forge `/releases` and `/sync-gh` endpoints, `PortfolioManager.publish_github`, and `verify_repo_runtime` enforce `audit_public_egress(..., check_history=True, check_artifacts=True)` fail-closed, and `_scan_text_hygiene` scans all tracked text files, `.github/workflows/*`, and `MANIFEST.in`. | `tqr/forge/router.py` + `tqr/portfolio/manager.py` |
| **PF-08** | **Outbound CLI & `PreToolUse` Defense-in-Depth:** `ship.sh` executes fast shell guards (`PERIMETER_ONLY_PATHS`, `$HOME` in `git grep` & `git log --all`, `tqr`) plus `tqr factory egress-gate --check-history --check-artifacts` before any GitHub create/push, and `HookGovernor` intercepts `ship.sh`, `twine upload`, `gh release create`, `gh repo create`, and public `github.com` `git push` in `PreToolUse` fail-closed. | `~/src/projects/ship.sh` + `tqr/cortex/hook_governor.py` |

## 2. `LOCAL_ONLY_PRIVATE_SLUGS` Quarantine

Repositories in `LOCAL_ONLY_PRIVATE_SLUGS` (`tqr/forge/contracts.py`) are restricted to local or private remotes and MUST NEVER be promoted to public GitHub or listed in public `#ai-lab` / `pack/README.md` inventories:

- `public-pack`
- `public-pack`
- `tqr`
- `tqr-engine`
- `tqr-core`

## 3. Zero-Internal-Leak Check (OSS Promotion Gate)

Before promoting any repository from `prototypes/`, `heritage/`, or internal tracks to public `oss/`:

1. **Slug Check:** Confirm the target slug is not in `LOCAL_ONLY_PRIVATE_SLUGS`.
2. **Tracked Content Scan:** Run `git grep -i` against tracked files for:
   - `tqr` (allowed only inside `tqr*` repos, forbidden in generic OSS repos)
   - `public_pack` or internal `@example.org` addresses
   - Local filesystem paths (`$HOME/`, `/mnt/c/Users/`)
   - Unredacted tokens, API keys, or private credentials
3. **Quality & Security Gates:** Confirm passing results for `pytest`, `ruff check`, `mypy --strict`, `cargo test` (if Rust), and `tqr security-gate`.

## 4. `ship.sh` & `ONE_WAY_DOOR` Release Gate

- **`ship.sh` Pre-Push Abort (`PF-08`):** Aborts immediately with exit `1` if any of the following fail:
  1. Fast shell check on `git ls-files` for `RUBRIC.md|LIVING_MEMORY.md|LOOPS.md|AGENTS.md|GEMINI.md|CLAUDE.md|\.factory/`.
  2. Non-`tqr*` repository matches `git grep -qi "tqr"` in tracked files.
  3. Any workstation path `$HOME` appears in `git grep` or `git log --all` (commit metadata, messages, or historical diffs).
  4. Authoritative `tqr factory egress-gate --repo-dir "$repo_path" --track "$track_dir" --check-history --check-artifacts` returns non-zero (or binary missing).
- **Skipped/Quarantined Slugs in `ship.sh`:** `public-pack`, `tqr-core`, `oss-template`, and `public-pack` (external upstream).
- **`ONE_WAY_DOOR` Boundary:** Automated agents halt at `WAITING_HUMAN` before executing `git push`, `gh repo edit --visibility public`, or `gh release create` unless the operator explicitly authorizes `push_gate=SHIP_SH`, and `HookGovernor` (`PreToolUse`) audits outbound `ship.sh`, `twine upload`, `gh release create`, `gh repo create`, and `git push` to `github.com` fail-closed before execution.

## 5. Standard `.pre-commit-config.yaml` Gate

All active repositories (`oss/*`, `prototypes/*`, `pack/*`, `heritage/*`, `project-template`, `pack`, `maintainer.github.io`, `tqr-engine`, `.ai`) enforce a standardized, offline-cached `.pre-commit-config.yaml` (`minimum_pre_commit_version: "4.0.0"`, `fail_fast: true`, `default_install_hook_types: [pre-commit, commit-msg, pre-push]`, `default_stages: [pre-commit]`):

- **Privacy & Hygiene:** Public `.pre-commit-config.yaml` files MUST NEVER reference `pack`, `.factory`, or `tqr`, and MUST NEVER depend on external uncached packages.
- **Pre-Cached Hook Revisions (`$HOME/.cache/pre-commit/db.db`):**
  - `pre-commit/pre-commit-hooks` `v6.0.0`: large-file (`--maxkb=1024`), merge-conflict, submodules, `no-commit-to-branch` (`stages: [manual]`), VCS/filesystem/symlink/shebang/test-naming (`--pytest-test-first`), JSON/TOML/YAML (`--allow-multiple-documents`), BOM/EOF/LF/whitespace, `requirements-txt-fixer`, `detect-private-key`.
  - `pre-commit/pygrep-hooks` `v1.10.0`: `text-unicode-replacement-char`.
  - `astral-sh/ruff-pre-commit` `v0.17.7`: `ruff-check` (`--fix`, `--exit-non-zero-on-fix`, no `--preview`), `ruff-format`.
  - `abravalheri/validate-pyproject` `v0.27`: `validate-pyproject`.
  - `python-jsonschema/check-jsonschema` `0.40.0`: `check-dependabot`, `check-github-workflows`.
  - `woodruffw/zizmor-pre-commit` `v1.32.0`: `zizmor` (`--min-severity=medium`, `stages: [pre-push, manual]`).
  - `gitleaks/gitleaks` `v8.30.0`: `gitleaks`.
  - `Yelp/detect-secrets` `v1.5.0`: `detect-secrets` (`stages: [pre-push, manual]`).
  - `PyCQA/bandit` `1.9.4`: `bandit` (`-ll -q`, scoped to `^src/` or `^<pkg_module>/`, excluding `tests/|examples/|benchmarks/`).
  - `semgrep/pre-commit` `v1.188.0`: `semgrep` (`--config=p/python --config=p/secrets --error --metrics=off`, `stages: [pre-push, manual]`).
  - `pre-commit/mirrors-mypy` `v2.4.1`: `mypy` (`--ignore-missing-imports`, scoped to `^src/.*\.py$` or `^<pkg_module>/.*\.py$`, `stages: [pre-push, manual]`).
  - `crate-ci/typos` `v1.53.0`: `typos` (`stages: [manual]`).
  - `commitizen-tools/commitizen` `v4.20.1`: `commitizen` (`stages: [commit-msg]`).
- **Web/Docs Subset (`pack`, `maintainer.github.io`):** Omits Python-specific hooks (`ruff`, `validate-pyproject`, `bandit`, `semgrep`, `mypy`, `name-tests-test`, `requirements-txt-fixer`) and excludes `assets/js/app\.min\.js` and `assets/css/styles\.min\.css` to preserve SHA-384 SRI hashes.
