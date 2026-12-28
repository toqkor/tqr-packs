---
type: Runbook
title: Stage 4 — Developer-Environment Security
description: This is where 2025–2026 actually hit developers. Every incident below executes code during an ordinary dev action — installing a dependency, running a hook, cloning a repo, opening.
tags:
- tqr
- coding
- security
- secure-engineering
- runbook
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: runbooks
tqr_version: 2026.11.13
---

# Stage 4 — Developer-Environment Security

> **Time:** ~8 hours · **Prerequisites:** Stages 1–3 · **Learning objective:** Close the supply-chain and local-execution gaps in your own dev loop — conda/mamba/pixi channels and lockfiles, pre-commit and GitHub Action pinning, direnv, git config execution surfaces, editor extensions, and dotfiles — so that `clone`, `install`, `commit`, and "open folder" can't run attacker code.
> **Environment:** conda/mamba/pixi, git ≥2.50, pre-commit, direnv ≥2.38, VS Code/Cursor.

---

## Why this stage matters

This is where 2025–2026 actually hit developers. Every incident below executes code during an ordinary dev action — installing a dependency, running a hook, cloning a repo, opening a project, letting an extension auto-update:

- **tj-actions/changed-files (CVE-2025-30066, Mar 2025).** An attacker repointed git **tags v1–v45.0.7** at a malicious commit; CI jobs using the mutable tag leaked secrets to logs. GitHub's advisory counts 23,000+ affected repos. Fix: v46.0.1. Root cause traced to a compromised `reviewdog/action-setup@v1` token (CVE-2025-30154). Both added to CISA KEV. **Tags are mutable.**
- **Shai-Hulud npm worm (Sep 2025; 2.0 Nov 2025).** CISA: a "self-replicating worm… compromised over 500 packages." A `postinstall` (later `preinstall`) hook ran TruffleHog to steal GitHub/cloud tokens, pushed them to a public repo, added a malicious workflow, and republished the victim's other packages. 2.0 persisted via self-hosted runners and, failing to spread, attempted to wipe the home directory. Datadog counted 796 backdoored packages / 20M+ weekly downloads.
- **GlassWorm (Oct 2025).** A self-propagating VS Code extension worm on Open VSX and the MS Marketplace that hid payloads in **invisible Unicode variation selectors**, used Solana for C2, stole npm/GitHub/git/wallet credentials, and spread **with no user interaction because extensions auto-update by default** (35,800+ installs in the first wave).
- **git CVE-2025-48384 (CVSS 8.1, KEV 2025-08-25).** A `.gitmodules` path ending in `\r` plus a symlinked `.git/hooks` gives code execution on `clone --recursive`. Fixed across the 2.43.7–2.50.1 range.

The unifying rule: **pin by immutable identity, disable auto-execution, and treat "install/clone/open" as running untrusted code until proven otherwise.**

---

## Concept 1 — pre-commit: pin hooks by SHA

**Definition.** pre-commit runs third-party hook repos on every commit and in CI, with your full credentials.

**Why it matters.** The docs say pre-commit "assumes that the value of `rev` is an immutable ref." A **tag is not immutable** — a compromised hook maintainer can repoint it and run code on every developer machine and CI runner.

```bash
pre-commit autoupdate --freeze     # rewrites tags to frozen SHAs with a comment
```
```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: 1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b   # frozen: v0.14.0
    hooks: [{id: ruff}, {id: ruff-format}]
  - repo: local                      # prefer local hooks for tools from your lockfile
    hooks:
      - id: ruff
        name: ruff (from uv.lock)
        language: system
        entry: uv run ruff check
        types: [python]
```

**Anti-pattern ↔ Safe-pattern**
```yaml
rev: v0.14.0                    # ANTI: mutable tag
rev: <sha>  # frozen: v0.14.0   # SAFE: immutable, human-readable
```

**Pitfalls.**
- Review `autoupdate` diffs like dependency bumps.
- pre-commit.ci autoupdates **weekly** and keeps the `# frozen:` format; a community report (2026) notes other SHA-pin styles can be reverted to tags, so standardize on `--freeze`.
- Prefer `repo: local` + `language: system` for tools already installed from your lockfile (ruff/shellcheck) — one fewer supply chain.
- Hooks run with all your credentials; run untrusted hook repos only inside a digest-pinned container.
- The same rule applies to **GitHub Actions**: `uses: actions/checkout@<sha> # v4`, enforced by org policy, linted with `zizmor`.

---

## Concept 2 — conda / mamba / pixi

```bash
conda config --set channel_priority strict          # required when mixing channels
conda create -n x --override-channels -c conda-forge python=3.13
conda config --set safety_checks enabled
conda config --set extra_safety_checks true
# Reproducible installs:
conda list --explicit --md5 > spec.txt              # exact URLs + md5
conda create --name env --file spec.txt             # bypass the solver
pixi install --locked                                # CI: fail if pixi.lock is stale
```

**Why it matters.**
- `flexible` channel priority lets a *lower*-priority channel shadow a package name — a dependency-confusion vector. Use `strict` + `--override-channels` in CI, and pin internal packages to their channel: `mychannel::pkg`.
- conda/mamba packages run **`post-link`/`pre-unlink` scripts** = arbitrary shell at install time. Only conda-forge reviews recipes; treat arbitrary channels as untrusted.
- **pixi gap:** PyPI packages may be locked **without sha256** when the upstream index omits a per-file hash (pixi issue #7099) — verify critical PyPI deps separately.
- Never `conda config --set ssl_verify false`; point it at a CA bundle instead.

**Anti-pattern ↔ Safe-pattern**
```bash
conda install -c some-random-channel pkg            # ANTI: unreviewed post-link scripts
conda install -c conda-forge --override-channels pkg # SAFE: reviewed channel, strict priority
```

---

## Concept 3 — direnv

**Definition.** direnv auto-loads `.envrc` when you `cd` into a directory — but only after an explicit `direnv allow`. Approvals live in `$XDG_DATA_HOME/direnv/allow`; editing `.envrc` revokes the approval.

**Residual risks & fixes.**
- `git pull` + an un-reviewed `direnv allow` = running remote code. Read the diff first.
- Files that `.envrc` *sources* weren't re-checked by older direnv. **direnv ≥2.38.0** adds `require_allowed`, recommended "where you execute code from the lockfile (for example pixi's activation scripts or npm postinstall scripts)".

```bash
# .envrc
require_allowed pixi.lock pyproject.toml     # re-prompt if these change
layout pixi                                   # auto-watches pixi.toml/pixi.lock
export API_TOKEN="$(security find-generic-password -s api-token -w)"   # Keychain, not a literal
```
Never commit secrets in `.envrc`; load them from Keychain/age at eval time. Add `.envrc` to `.gitignore` if it contains anything local, and ship a reviewed `.envrc.example`.

---

## Concept 4 — git as an execution surface

**Definition.** Repo-local git config and files can execute commands during ordinary operations.

**Execution vectors to know:**
- `core.hooksPath`, `core.fsmonitor`, `core.sshCommand`, `core.pager`, `diff.external`, `filter.*` (clean/smudge), `include.path` — all can run commands. **Never run git inside an untrusted tarball's `.git`.**
- `.gitmodules` + `clone --recursive` was the CVE-2025-48384 path; patch git and set:
```bash
git config --global transfer.fsckObjects true
git config --global fetch.fsckObjects true
git config --global receive.fsckObjects true
git config --global protocol.file.allow user
```
- `safe.directory` (git 2.35.2, CVE-2022-24765) makes git refuse repos owned by another user. Don't set it to `'*'` globally — that re-opens the hole on shared/multi-user machines.
- Share hooks via a reviewed `.githooks/` directory and `core.hooksPath=.githooks`, not ad-hoc `.git/hooks`.

**Anti-pattern ↔ Safe-pattern**
```bash
cd downloaded-repo && git log                     # ANTI: may trigger repo-local config execution
git -c core.hooksPath=/dev/null -c core.fsmonitor= log   # SAFE-ish: neutralize vectors
# Best: inspect files before any git command; patch git to a fixed version
```

---

## Concept 5 — Editors, extensions, dotfiles, lockfiles

**Editor extensions run with full user privileges, unsandboxed.** On any machine that can publish packages or hold prod creds:
```jsonc
// settings.json
{
  "extensions.autoUpdate": false,          // GlassWorm spread via auto-update
  "security.workspace.trust.enabled": true,
  "extensions.allowed": { /* VS Code 1.96+ allowlist */ }
}
```
- Workspace Trust gates `.vscode/tasks.json`, interpreter paths, and `.devcontainer/` — keep it on; open untrusted repos in Dev Containers.
- Beware Open VSX forks (Cursor, VSCodium) — GlassWorm targeted Open VSX.

**Detect invisible-Unicode payloads** (GlassWorm technique) across a repo:
```bash
grep -rnP '[\x{FE00}-\x{FE0F}\x{E0100}-\x{E01EF}\x{200B}-\x{200F}\x{202A}-\x{202E}\x{2066}-\x{2069}]' . \
  || echo "no hidden Unicode found"
```

**Dotfiles:** scan with `gitleaks`; load secrets lazily from Keychain/age (never literals in `.zshrc`); keep no writable dir early in `PATH` and no `.`; set `HISTCONTROL=ignorespace` so space-prefixed secret commands aren't logged.

**Lockfiles (the durable control):**
- commit them
- install frozen: `uv sync --frozen`, `pip install --require-hashes`, `cargo build --locked`, `npm ci`, `pixi install --locked`
- treat a **hash change without a version change** as a red flag
- block dependency lifecycle scripts: `npm config set ignore-scripts true` (pnpm 10 blocks them by default)

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — Mutable pins everywhere
```yaml
rev: v4 / uses: actions/checkout@v4      # ANTI
rev: <sha> # frozen: v4 / @<sha> # v4    # SAFE
```
### Pair 2 — Loose conda channels
```bash
conda install pkg                                   # ANTI: defaults + flexible priority
conda install -c conda-forge --override-channels pkg # SAFE: strict + override
```
### Pair 3 — Auto-running install hooks
```bash
npm install                                          # ANTI: runs postinstall
npm ci --ignore-scripts                              # SAFE
```
### Pair 4 — `git clone --recursive` of untrusted repo on old git
```bash
git clone --recursive https://x/repo                 # ANTI (CVE-2025-48384 if unpatched)
# SAFE: patch git; clone without --recursive; inspect .gitmodules; then submodule update
```
### Pair 5 — Secret literal in `.envrc`/dotfile
```bash
export AWS_SECRET=AKIA...                             # ANTI
export AWS_SECRET="$(security find-generic-password -s aws -w)"   # SAFE
```
### Pair 6 — Extension auto-update on a publishing box
```jsonc
"extensions.autoUpdate": true                        // ANTI (GlassWorm)
"extensions.autoUpdate": false                       // SAFE: review updates
```
### Pair 7 — `safe.directory=*`
```bash
git config --global safe.directory '*'               # ANTI: reopens CVE-2022-24765
git config --global --add safe.directory /path/to/repo   # SAFE: specific paths
```
### Pair 8 — Trusting a hash-only version bump
```
dep 1.2.3 (hash changed, version same) merged silently   # ANTI
# SAFE: investigate — could be a republished/backdoored artifact (Shai-Hulud pattern)
```

---

## Try-it-yourself prompts

```bash
# 1. Freeze your pre-commit pins and read the diff:
pre-commit autoupdate --freeze && git diff .pre-commit-config.yaml

# 2. Is channel priority strict?
conda config --show channel_priority

# 3. Does your repo contain hidden Unicode?
grep -rnP '[\x{200B}-\x{200F}\x{E0100}-\x{E01EF}]' . && echo "FOUND" || echo "clean"

# 4. Which git version are you on vs the CVE-2025-48384 fixes?
git --version    # need >= 2.50.1 (or the backport for your minor line)
```

---

## Hands-on lab — lock down one repo's dev loop

**Goal.** Make `clone`, `install`, `commit`, and "open folder" safe for one real repo.

**Steps.**
1. `pre-commit autoupdate --freeze`; convert ruff/shellcheck/mypy to `repo: local`, `language: system` from your lockfile.
2. Pin every GitHub Action by SHA; add `zizmor` to CI.
3. conda/pixi: set `channel_priority strict`, commit a lockfile, add `pixi install --locked` to CI.
4. Add `require_allowed` + `layout pixi` to `.envrc`; move any secret to Keychain.
5. git: patch to a fixed version; set the `*.fsckObjects` and `protocol.file.allow` configs; move hooks to `.githooks/`.
6. Add a `gitleaks` pre-commit hook and a hidden-Unicode grep check.
7. Add `.vscode/extensions.json` recommendations and turn off extension auto-update on your publishing machine.

**Verify.**
```bash
grep -c 'frozen:' .pre-commit-config.yaml            # all hooks frozen
zizmor .github/workflows                              # no unpinned actions
pixi install --locked                                 # succeeds (lock is current)
gitleaks detect --no-banner                           # no secrets
```
Artifact: a committed `.pre-commit-config.yaml` (frozen), `.envrc.example`, `.githooks/`, and a `SECURITY-devenv.md` noting the pins and versions.

---

## Tools used in this stage

| Tool | Purpose | Install | Catches | Misses |
|---|---|---|---|---|
| pre-commit (`--freeze`) | pin + run hooks | `pipx install pre-commit` | mutable pins (when frozen) | malicious pinned code |
| zizmor | audit GitHub Actions | `pipx install zizmor` | unpinned/injectable workflows | logic bugs |
| gitleaks | secret scanning | `brew install gitleaks` | committed secrets | encrypted/novel formats |
| conda-lock / pixi | reproducible envs | `pixi`/`pip install conda-lock` | drift, unpinned installs | missing upstream hashes |
| Socket / OSV-Scanner | dependency risk | `brew install osv-scanner` | known-malicious/vuln deps | zero-day packages |
| trufflehog / gitleaks | repo secret history | `brew install trufflehog` | leaked creds in history | — |

---

## References

- pre-commit `autoupdate --freeze` — `https://pre-commit.com/#pre-commit-autoupdate`; pre-commit.ci — `https://pre-commit.ci/`
- tj-actions CVE-2025-30066 / reviewdog CVE-2025-30154 — GitHub Advisory GHSA-mrrh-fwg8-r2c3; CISA KEV
- Shai-Hulud — CISA Alert (2025-09-23) `https://www.cisa.gov/news-events/alerts/2025/09/23/widespread-supply-chain-compromise-impacting-npm-ecosystem`; ReversingLabs / Datadog write-ups
- GlassWorm — Koi Security / Veracode / Truesec write-ups (Oct–Nov 2025)
- git CVE-2025-48384 — `https://github.com/git/git/security/advisories`; CISA KEV
- git CVE-2022-24765 (`safe.directory`) — git release notes 2.35.2
- conda channels/priority — `https://docs.conda.io/projects/conda/en/stable/user-guide/`
- pixi locking — `https://pixi.sh/latest/`; issue #7099 (missing sha256)
- direnv — `https://direnv.net/man/direnv.1.html`; `require_allowed` in `direnv-stdlib`
- VS Code extension runtime / Workspace Trust — `https://code.visualstudio.com/docs/editor/workspace-trust`

---

## Connections

- **Python curriculum Stage 6** — supply-chain security (pip-audit, SBOM, Trusted Publishers); this stage is the *local* half (conda, pre-commit, git, editors).
- **Stage 1** — install/activation hooks are shell; apply those rules.
- **Stage 3** — run untrusted hook repos / clones inside hardened containers.
- **Stage 5** — Rust's `Cargo.lock`/`cargo deny` are the same lockfile+policy discipline.

---

## Self-check

1. Why are pre-commit `rev:` tags unsafe, and what does `--freeze` do?
2. Why pin GitHub Actions by SHA? Cite the 2025 incident.
3. What runs arbitrary code during `conda install`, and which channel has review?
4. What does `channel_priority strict` prevent?
5. What new direnv feature re-checks sourced lockfiles, and why?
6. Name three git config keys that can execute commands.
7. Why was GlassWorm able to spread with no user interaction?
8. Why is a hash-only version bump a red flag?

<details><summary>Answers</summary>

1. Tags are mutable and can be repointed at malicious commits; `--freeze` rewrites them to immutable SHAs with a `# frozen: <tag>` comment. 2. Same mutability; tj-actions (CVE-2025-30066) tags v1–v45.0.7 were repointed, leaking CI secrets. 3. `post-link`/`pre-unlink` scripts; conda-forge reviews recipes, arbitrary channels don't. 4. A lower-priority channel shadowing a package name (dependency confusion). 5. `require_allowed` (direnv ≥2.38) re-prompts when watched files change, so a poisoned lockfile/activation script isn't silently executed. 6. `core.hooksPath`, `core.fsmonitor`, `core.sshCommand`, `diff.external`, `filter.*`, `include.path` (any three). 7. VS Code extensions auto-update by default and run unsandboxed, so a poisoned update executed on every machine that had the extension. 8. The version pin didn't change but the artifact did — a hallmark of a republished/backdoored package (Shai-Hulud).
</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** the dev loop is an execution surface. `install`, `clone`, `commit`, and "open folder" all run code; pin by immutable identity and disable auto-execution.
- **For future →** every new repo gets frozen pre-commit + SHA-pinned Actions + strict conda channels + committed lockfiles + `.githooks/` + a reviewed `.envrc.example` on day one.
- **Automate it →** one shared `pre-commit` config (frozen), `zizmor` + `gitleaks` + `osv-scanner` in CI, Renovate to bump pins through review, and a monthly hidden-Unicode / dubious-dependency scan.
- **Watch out for →** mutable tags sneaking back in via autoupdate; extension auto-update on a machine that can publish; secrets on `.envrc`/dotfiles; and running git inside untrusted repos.
- **Post-mortem →** for every dependency/tooling incident, ask: was it pinned by immutable identity? did a hook/script run unreviewed? Add the missing pin or the missing `--ignore-scripts`/sandbox.

---

**Docs →** Store at `GENERIC_GUIDES/secure-engineering/04-developer-environment-security.md`.
**Next:** `05-rust-security.md` — Rust Security.
