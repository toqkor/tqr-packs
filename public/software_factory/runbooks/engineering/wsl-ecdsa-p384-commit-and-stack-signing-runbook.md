---
type: Reference
title: "RB-ENG-12: WSL Native ECDSA P-384 SSH/GPG Commit, Tag & Stacked-PR Signing Runbook"
description: "Cross-repository TQR engineering runbook for native ECDSA P-384 SSH/GPG commit and tag signing on WSL, promoting repo-local GitHub noreply identity to --global, atomic rebase --update-refs -S, and zsh-safe HTTPS origin force-pushing."
tags: [tqr, coding, engineering, runbooks, wsl, ssh, gpg, ecdsa-p384, signing, stacked-pr, zsh, git, github]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-21T05:02:00Z" }
verified: []
stale_after: "2027-06-21"
ccm_layer: runbooks
domain: coding
x-tqr-ccm-layer: runbooks
x-tqr-memory-class: procedural
tqr_version: "2026.12.21"
---

# RB-ENG-12: WSL Native ECDSA P-384 SSH/GPG Commit, Tag & Stacked-PR Signing Runbook

Native commit and tag signing on **WSL / Linux** (`git >= 2.38`, `OpenSSH >= 8.2`, `GnuPG >= 2.4`) eliminates the need to transfer unsigned branches to a separate macOS signing machine.

---

## 1. Promoting Repo-Local GitHub `noreply` Identity to `--global`

`git config --global user.name` and `git config --global user.email` may return empty when the identity is configured only in a repository's local `.git/config`. Check provenance first:

```bash
git config --show-origin --get-regexp '^user\.'
```

Promote the existing repo-local GitHub `noreply` identity globally (from inside the repo), or query it directly from `gh` anywhere:

```bash
# Option A: Copy from current repo's .git/config
git config --global user.name "$(git config --local user.name)"
git config --global user.email "$(git config --local user.email)"

# Option B: Universal via GitHub API (no personal email exposed)
git config --global user.name "$(gh api user -q .login)"
git config --global user.email "$(gh api user -q '"\(.id)+\(.login)@users.noreply.github.com"')"
```

Verify both return non-empty values:

```bash
git config --global user.name
git config --global user.email
```

---

## 2. Option 1 (Recommended on WSL): SSH Commit & Tag Signing with ECDSA P-384 (`ecdsa-sha2-nistp384`)

SSH signing avoids `pinentry`/TTY prompts in headless WSL terminals, supports both commits and release tags (`git tag -s`), and produces GitHub's green **`Verified`** badge.

1. **Generate a dedicated ECDSA P-384 signing key:**
   ```bash
   ssh-keygen -t ecdsa -b 384 -C "wsl-github-signing-p384" -f ~/.ssh/id_ecdsa_p384_signing
   ```
   Creates `~/.ssh/id_ecdsa_p384_signing` and `.pub` with header `ecdsa-sha2-nistp384`.

2. **Register the public key on GitHub specifically as a `Signing Key`:**
   ```bash
   gh auth refresh -h github.com -s admin:ssh_signing_key
   gh ssh-key add ~/.ssh/id_ecdsa_p384_signing.pub --type signing --title "WSL ECDSA P-384 Signing Key"
   ```
   *(Or via UI: **GitHub → Settings → SSH and GPG keys → New SSH key → Key type: `Signing Key`**. Even if a key is already uploaded as an Authentication Key, GitHub requires registering it as a `Signing Key` for commit verification.)*

3. **Configure Git and local signature verification (`allowed_signers`):**
   ```bash
   git config --global gpg.format ssh
   git config --global user.signingkey ~/.ssh/id_ecdsa_p384_signing.pub
   git config --global commit.gpgsign true
   git config --global tag.gpgSign true

   # Use '>' (not '>>') if overwriting an earlier file created with empty user.email
   printf "%s %s\n" "$(git config --global user.email)" "$(cat ~/.ssh/id_ecdsa_p384_signing.pub)" > ~/.ssh/allowed_signers
   chmod 600 ~/.ssh/allowed_signers
   git config --global gpg.ssh.allowedSignersFile ~/.ssh/allowed_signers
   ```

4. **Cache the passphrase across WSL shells (prompt once per boot, not per commit):**
   ```bash
   # Current shell:
   eval "$(ssh-agent -s)"
   ssh-add ~/.ssh/id_ecdsa_p384_signing

   # Persistent across WSL tabs (zsh/bash):
   sudo apt update
   sudo apt install -y keychain
   ```
   Add to `~/.zshrc` (or `~/.bashrc`):
   ```bash
   eval "$(keychain --eval --quiet ~/.ssh/id_ecdsa_p384_signing)"
   ```

---

## 3. Option 2 (Alternative): GnuPG 2.4+ ECDSA NIST P-384 (`nistp384`)

Use this only if OpenPGP signatures are required (`GnuPG 2.4.8` supports `nistp384` natively).

1. **Fix `~/.gnupg` permissions** (silences `WARNING: unsafe permissions on homedir`):
   ```bash
   chmod 700 ~/.gnupg
   find ~/.gnupg -type d -exec chmod 700 {} +
   find ~/.gnupg -type f -exec chmod 600 {} +
   ```

2. **Bind `GPG_TTY` and extend agent cache TTL** (add `export GPG_TTY=$(tty)` to `~/.zshrc`):
   ```bash
   export GPG_TTY=$(tty)
   cat <<'EOF' >> ~/.gnupg/gpg-agent.conf
   default-cache-ttl 28800
   max-cache-ttl 86400
   EOF
   gpgconf --kill gpg-agent
   ```

3. **Generate `nistp384` key and register on GitHub:**
   ```bash
   gpg --quick-generate-key "<handle> <<id>+<login>@users.noreply.github.com>" nistp384 sign 2y
   gpg --list-secret-keys --keyid-format=long
   # Copy <KEY_ID> from the `sec   nistp384/<KEY_ID>` line:
   gh auth refresh -h github.com -s write:gpg_key
   gpg --armor --export <KEY_ID> | gh gpg-key add - --title "WSL GPG ECDSA P-384 Signing Key"
   ```

4. **Configure Git:**
   ```bash
   git config --global gpg.format openpgp
   git config --global user.signingkey <KEY_ID>
   git config --global commit.gpgsign true
   git config --global tag.gpgSign true
   ```

---

## 4. One-Pass Atomic Stacked-PR Re-Signing on WSL

To sign every commit across a linear stacked PR chain and update all intermediate branch refs in one pass:

```bash
git switch <top-branch>
git -c core.hooksPath=/dev/null rebase --force-rebase --update-refs -S origin/master
git --no-pager log --format='%h %G? %D %s' origin/master..HEAD
```

- `--force-rebase`: required even when already up to date with `origin/master`, otherwise Git skips signing.
- `--update-refs`: automatically advances all intermediate stack branches to the newly signed commits.
- `-c core.hooksPath=/dev/null`: bypasses local pre-commit hooks during pure signature rewriting (already verified in CI).
- `--no-pager`: prevents `less` from clearing the commit list off the terminal alternate screen.

---

## 5. Interactive `zsh` & HTTPS `origin` Push Troubleshooting

| Symptom | Root Cause | Fix |
| :--- | :--- | :--- |
| `git: 'credential-gh' is not a git command` | Double quotes `"credential.helper=!gh auth git-credential"` in interactive `zsh` trigger `!gh` history expansion, replacing `!gh` with the last `gh ...` command from history (e.g. `gh auth status`). | Use **single quotes** `'credential.helper=!gh auth git-credential'` or run `gh auth setup-git` once globally. |
| `! [rejected] ... (stale info)` on `--force-with-lease` | Pushing directly to a raw `https://github.com/...` URL instead of the remote name `origin` does **not** update local `refs/remotes/origin/*` tracking refs, leaving `--force-with-lease` comparing against stale SHAs. | Pass `-c 'url.https://github.com/.insteadOf=git@github.com:'` and push to `origin` (updates tracking refs automatically). |
| `git log` prints nothing after pressing `q` | `less` pager opens and closes the terminal alternate screen. | Run `git --no-pager log --format='%h %G? %D %s' origin/master..HEAD`. |
| Local `git verify-commit` shows `U` / `E` despite valid key | `~/.ssh/allowed_signers` is missing or blocked by sandbox / empty `user.email`. | Verify with `printf` + `>` overwrite (Section 2.3) and confirm remotely via GitHub API below. |

### `zsh`-Safe Atomic HTTPS Force-Push Template

```bash
git -c 'credential.helper=!gh auth git-credential' \
    -c 'url.https://github.com/.insteadOf=git@github.com:' \
    push --atomic --force-with-lease origin <branch-1> <branch-2> ... <branch-N>
```

### Verify GitHub `Verified` Badge via API (Source of Truth)

```bash
gh api repos/<owner>/<repo>/commits/<sha> \
  --jq '{sha: .sha[0:7], verified: .commit.verification.verified, reason: .commit.verification.reason}'
```
Expected: `{"reason": "valid", "sha": "<7-char>", "verified": true}`.
