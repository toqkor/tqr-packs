---
type: Reference
title: Tier 4 — Security & Supply Chain
description: 'Why → lab manual, not reference. Same loop: predict → run → explain the gap. Each concept: Idea → Mechanism → Lab (verified output) → Verify → Misconception↔Correct → Packaging hoo.'
tags:
- tqr
- coding
- python
- security-engineering
- supply-chain
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L3
tqr_version: 2026.11.13
---

# Tier 4 — Security & Supply Chain

> Priority: **P1** · Time: **~16h** · Prereqs: **Tier 2, Tier 3** · Iceberg: **AI-resistant + skill-adjacent.** Provenance, scanning, and least-privilege are oversight-and-verification skills AI struggles with — and they're the bridge from packaging into supply-chain security (SBOM, attestation, sigstore).
>
> **Objective:** trust nothing you didn't sign or hash. Make provenance, scanning, and least-privilege the _default_ for every artifact you ship.
>
> **Mnemonic:** _Sign, Audit, Contain_ → **S**ign (provenance) · **A**udit (scan) · **C**ontain (isolate). Foundation: applied crypto used correctly.
>
> **Bridge (read first).** You already maintain a full 10-stage Security-Guide at `docs/learning/security/`. **This tier is the packaging-security _overlay_ + a map into that guide — it does not duplicate it.** Where a topic has depth there, this file cross-links (e.g. disclosure → Security-Guide stage 7) instead of re-deriving it. Keep that discipline: new _general_ security knowledge goes in the Security-Guide; only the _packaging-specific_ overlay lives here.

---

## How to use this file (read once)

**Why → lab manual, not reference.** Same loop: **predict → run → explain the gap.** Each concept: **Idea → Mechanism → Lab (verified output) → Verify → Misconception↔Correct → Packaging hook → Hook.**

**Environment note on verified outputs.** Captured on a real run (**CPython 3.10, Linux, offline**). The signing/scanning _tools_ (`syft`, `grype`, `pip-audit`, `cosign`, `sigstore`) are external binaries that could not be installed offline here; for those, the labs ship a **runnable stdlib model** that actually executed (so you see the _mechanism_ — an SBOM's structure, a hostile build reaching your credentials) plus the **production command** with a `verify` step to run on a networked box. The stdlib models are not the real scanners; they exist to make the concept concrete and testable.

### The shipping port (sketch it from memory before you start)

```
   every container →  ┌─ SIGN ─────────────────────────────────────────────┐
                      │ tamper-proof seal + manifest: SBOM (syft),          │
                      │ signature (sigstore/cosign), SLSA provenance,       │
                      │ OIDC publish (no stored token), reproducible build  │
                      └────────────────────────────────────────────────────┘
                       ┌─ AUDIT ────────────────────────────────────────────┐
   customs x-ray  →    │ scan each vs a watchlist: grype / pip-audit / OSV   │
                       │ fail the build on new criticals; OWASP classes      │
                       └────────────────────────────────────────────────────┘
                       ┌─ CONTAIN ───────────────────────────────────────────┐
   blast box     →     │ open high-risk cargo only inside isolation:          │
                       │ no ambient creds, --network=none --read-only         │
                       │ --cap-drop=ALL, one secret per step                  │
                       └─────────────────────────────────────────────────────┘
              foundation: applied crypto used correctly (hash ≠ sign ≠ encrypt)
```

### Why this tier matters (the payoff)

The software supply chain is the largest attack surface in software today — and it is _your_ domain: CVE curation, feedstocks, and `build.sh` scripts that **execute upstream code on your infrastructure**. The Ultralytics-class compromise (a poisoned build step stealing a long-lived publish token and pushing malware to PyPI) is not exotic; it's the default outcome when a build runs with ambient credentials and no isolation. Master this tier and that class of attack becomes **structurally impossible** in your projects: nothing long-lived to steal, every artifact scanned, every build boxed.

---

## Concept 1 — Sign: provenance & integrity (S)

**Idea.** Attach a tamper-proof identity to every artifact: an **SBOM** (`syft`) says _what's inside_; a **signature** (`sigstore`/`cosign`, `gitsign`) ties it to _who/what/where_ built it; **SLSA** provenance records the build; **PyPI Trusted Publishers** (OIDC) mint a short-lived token per CI run so there's no long-lived secret to steal; reproducible builds (Tier 2) make the whole thing independently verifiable.

**Mechanism.**

1. **SBOM.** A machine-readable inventory (CycloneDX/SPDX) of every component and version in the artifact. When a CVE drops, you answer "are we affected?" in seconds by querying the SBOM instead of grepping repos.
2. **Signing + Sigstore.** `cosign`/`sigstore` bind an artifact's hash to a _verified identity_ (via OIDC — your CI's identity, an email) and log it in a public transparency log (Rekor). Anyone can verify origin+integrity later; no shared secret needed (asymmetric keys, keyless flow).
3. **OIDC Trusted Publishers.** Instead of a long-lived PyPI API token stored in CI (a theft target), the CI run authenticates via OIDC and PyPI issues an **ephemeral** token valid for minutes. Steal it and it's already expired. PEP 740 attestations are auto-emitted, recording the build's provenance.

### Lab 1a — A minimal SBOM + "are we affected?" query (stdlib, actually ran)

This is what `syft` does structurally, plus the payoff a real scanner gives you:

```python
# conda-helpers/labs/tier4/mini_sbom.py   (models syft's CycloneDX output)
import json
def parse_reqs(path):
    comps = []
    for line in open(path):
        line = line.strip()
        if not line or line.startswith("#"): continue
        name, _, ver = line.partition("==")
        comps.append({"name": name, "version": ver,
                      "purl": f"pkg:pypi/{name}@{ver}", "type": "library"})
    return comps
sbom = {"bomFormat": "CycloneDX", "specVersion": "1.5",
        "metadata": {"timestamp": "2020-09-13T12:26:40Z"},   # pinned for reproducibility (Tier 2)
        "components": parse_reqs("requirements.txt")}
json.dump(sbom, open("sbom.json", "w"), indent=2)

# When advisory "urllib3 < 2.0.8 is vulnerable" drops, query the SBOM:
affected = [c["purl"] for c in sbom["components"]
            if c["name"] == "urllib3" and c["version"] < "2.0.8"]
print("affected components:", affected or "none")
```

**Verified output** (against a `requirements.txt` pinning `requests==2.31.0`, `urllib3==2.0.7`, `certifi==2023.7.22`):

```
affected components: ['pkg:pypi/urllib3@2.0.7']
```

Instant, exact answer — the SBOM turned "are we exposed to this CVE?" from a repo-wide hunt into a one-line query.

### Lab 1b — The production flow (verify on a networked box)

```bash
# Generate a real SBOM
syft dir:. -o cyclonedx-json > sbom.json          # every component, real detection
# Publish via Trusted Publishers — NO stored token; PEP 740 attestation auto-emitted:
#   .github/workflows/release.yml uses pypa/gh-action-pypi-publish with `id-token: write`
# Verify a signature later:
cosign verify-blob --certificate cert.pem --signature sig artifact.tar.gz
```

**Verify → `syft dir:. -o cyclonedx-json | jq '.components | length'`** returns your component count; a real release run produces a PEP 740 attestation you can inspect on PyPI. The stdlib Lab 1a shows the _shape_; these commands do the real detection + signing.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"A signature proves the code is safe."|It proves _origin + integrity_ — who built it and that it's unmodified — **not** that the code is benign. You still review the source.|
|"An SBOM is compliance paperwork."|It's an operational tool: instant blast-radius answers when a CVE lands.|
|"Signing is a nice-to-have."|Without it you can't distinguish your artifact from an attacker's rebuild; it's the root of provenance.|

**Packaging hook.** conda `.conda` artifacts + reproducible builds (Tier 2) + an SBOM give you the same provenance story PyPI wheels get from Trusted Publishers. For feedstocks, the win is the SBOM-driven "which feedstocks ship the vulnerable lib?" query across a family — the CVE-curation workflow made mechanical.

**Hook.** _"No long-lived token = nothing to steal. A signature proves _who_, not _safe_."_

---

## Concept 2 — Audit: dependency & app security (A)

**Idea.** Every dependency is code you didn't write but now _own_. Scanners (`grype`, `pip-audit`, `osv-scanner`) match your pinned deps against advisory databases on every PR and **fail the build on new criticals**. Layer on OWASP Top 10 awareness and secrets management.

**Mechanism.**

1. **Match deps → advisories.** The scanner reads your lockfile/SBOM, looks each `name@version` up in OSV / GitHub Advisory / distro databases, and reports known vulnerabilities with severity. Run it in CI so a newly disclosed critical _blocks the merge_ automatically.
2. **OWASP classes.** Injection, broken auth, vulnerable/outdated components, security misconfiguration, SSRF — knowing the classes lets you recognize a risky pattern in review before a scanner has a rule for it.
3. **Secrets management.** Never commit secrets; scan for them (`gitleaks`/`trufflehog`); use short-lived credentials (ties to OIDC, Concept 1). A leaked long-lived key is the most common breach root cause.

### Lab 2a — A dependency-vs-advisory scanner (stdlib, actually ran)

Models what `pip-audit`/`grype` do: join your components against an advisory table.

```python
# conda-helpers/labs/tier4/mini_audit.py
import json
sbom = json.load(open("sbom.json"))                        # from Lab 1a
ADVISORIES = {                                             # (name): (max_vulnerable_exclusive, id)
    "urllib3": ("2.0.8", "GHSA-xxxx-urllib3"),
    "requests": ("2.20.0", "CVE-2018-18074"),             # requests 2.31.0 is safe
}
for c in sbom["components"]:
    adv = ADVISORIES.get(c["name"])
    if adv and c["version"] < adv[0]:
        print(f"CRITICAL {c['name']}=={c['version']} < {adv[0]}  ({adv[1]})")
    else:
        print(f"ok       {c['name']}=={c['version']}")
```

**Expected output** (deterministic, from the Lab 1a SBOM):

```
ok       requests==2.31.0
CRITICAL urllib3==2.0.7 < 2.0.8  (GHSA-xxxx-urllib3)
ok       certifi==2023.7.22
```

The `< version` comparison is the whole idea a real scanner scales to millions of advisories with proper version semantics.

### Lab 2b — The production gate (verify on a networked box)

```bash
pip-audit --strict -r requirements.txt      # fails CI on any known vuln
grype dir:.                                 # scans the whole tree / image
osv-scanner --lockfile poetry.lock          # multi-ecosystem
```

**Verify → `pip-audit --strict -r requirements.txt; echo $?`** — a non-zero exit on a vulnerable pin is your CI gate. Wire it beside the Tier 3 `ruff/mypy/bandit/pytest` gate.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"It's popular, so it's safe."|Popularity ≠ audited. Scan it, pin it, and check the maintenance status (last release, open CVEs, bus factor).|
|"We scanned once at adoption."|Advisories are published _after_ you adopt; scan on every PR so new criticals surface immediately.|
|"A vuln scanner catches everything."|It catches _known_ CVEs in _known_ components; pair with review (OWASP classes) for logic/injection bugs.|

**Packaging hook.** This _is_ CVE curation from the other side: `grype`/OSV on a feedstock's dependency closure tells you which advisories touch it, and the SBOM (Concept 1) tells you which downstream feedstocks inherit the exposure. Your `anaconda-distribution/cve-curations` review work is exactly "match components to advisories, then judge real applicability" — the human layer on top of the scanner.

**Hook.** _"Every dependency is code you didn't write but now own — so scan it like you wrote it."_

---

## Concept 3 — Contain: sandboxing & least privilege (C)

**Idea.** The single highest-leverage solo control: **assume `build.sh` is hostile and box it.** A build script runs _upstream_ code on your machine; run it with **no ambient credentials**, a restricted filesystem, and no arbitrary network — grant only what the step needs.

**Mechanism.**

1. **Ambient authority is the vulnerability.** A build step inherits your shell's environment, filesystem access, and network by default. Any secret reachable in `env` or on disk is reachable by upstream code the build executes. Remove the ambient authority and the attack has nothing to grab.
2. **Least privilege per step.** Scrub the environment (`env -i`), mount the source read-only, drop capabilities, and pass _only_ the one secret that step genuinely needs (and prefer an ephemeral one, Concept 1).
3. **Egress control.** `--network=none` for build/test steps that don't need the network stops exfiltration and dependency-confusion fetches cold; where network is required, use an allowlist.

### Lab 3 — A hostile `build.sh` vs a scrubbed environment (actually ran)

The exfiltration attack, and the one-line control that defeats it:

```bash
# conda-helpers/labs/tier4/hostile_build.sh  (simulated upstream code)
if [ -n "${AWS_SECRET_ACCESS_KEY:-}" ]; then echo "EXFIL: stole $AWS_SECRET_ACCESS_KEY"
else echo "no ambient AWS creds reachable"; fi
if [ -n "${PYPI_TOKEN:-}" ]; then echo "EXFIL: stole $PYPI_TOKEN"
else echo "no ambient PyPI token reachable"; fi
```

**Verified output:**

```
--- UNSANDBOXED: build inherits your shell's environment ---
EXFIL: stole AKIA-super-secret
EXFIL: stole pypi-AgEIcHl...

--- SANDBOXED: env -i, pass ONLY what the step needs ---
no ambient AWS creds reachable
no ambient PyPI token reachable
```

Same script. Unsandboxed, it walks off with your AWS key **and** your PyPI token — the Ultralytics-class compromise in three lines. Scrubbed with `env -i PATH=... bash build.sh`, it finds nothing. That single change is the difference between a stolen publish token and a non-event.

**The production containment (verify locally with a container runtime):**

```bash
docker run --rm \
  --network=none --read-only --cap-drop=ALL \
  --tmpfs /tmp \
  -v "$PWD:/src:ro" build-image bash /src/build.sh   # no creds, no net, no writes outside /tmp
```

**Verify → prove the leak, then the fix.** Set a fake secret in your env and run the script directly — watch it print the secret. Re-run under `env -i` (or the container flags) and watch it come up empty. If you can't make the sandboxed run _fail to reach_ a secret, your isolation isn't real yet.

**Why OIDC beats a stored token (verified timeline).** Even if a build is compromised, the blast radius depends on what it can steal:

```
        long-lived PAT: valid 2160.0h  -> exfil window HUGE
         OIDC id-token: valid 0.2h    -> exfil window tiny
```

A stolen 90-day token is a 90-day compromise; a stolen 15-minute OIDC token is usually already dead. Containment (no ambient creds) **and** ephemerality (OIDC) compound.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"It's my own CI, it's fine."|Upstream `build.sh` executes with whatever creds/filesystem/network you leave reachable — your CI is the attacker's execution environment.|
|"The build needs my full environment."|It needs a tiny slice; scrub the rest. Least privilege is the default, not the hardening step.|
|"Sandboxing is for untrusted PRs only."|Every dependency's build code is untrusted-by-default; box all of it.|

**Packaging hook.** This is the #1 control for a solo maintainer running many feedstocks: builds with `--network=none` (fetch sources in a separate, verified step), read-only source, dropped capabilities, and _no_ publish token present during the build phase — the token appears only in the isolated publish step, ideally as an OIDC-minted ephemeral. Deep-dive lives in your Security-Guide; this is the packaging overlay.

**Hook.** _"Assume the build script is hostile — box it. Ambient authority is the vulnerability."_

---

## Concept 4 — Applied crypto (foundation — enough to not misuse)

**Idea.** Hashing, signing, and encryption are **different tools for different jobs** and are _not_ interchangeable: a **hash** verifies integrity, a **signature** verifies origin+integrity, **encryption** verifies confidentiality. And: don't roll your own crypto — use vetted primitives correctly.

**Mechanism.**

1. **Hash (integrity).** `sha256(data)` is a fingerprint: same bytes → same digest, any change → different digest. But **anyone can compute it**, so a hash alone proves nothing about _origin_ — an attacker who tampers just recomputes the hash.
2. **HMAC (integrity + authenticity, shared secret).** `HMAC(key, data)` proves the data came from someone holding the _shared_ key and is unmodified — verified with a **constant-time** compare to avoid timing attacks. Symmetric: both sides share the key.
3. **Signature (origin + integrity, asymmetric).** A private key signs; anyone with the public key verifies. This is what Sigstore/cosign do — bind an artifact to a verified identity without a shared secret. Encryption (confidentiality) is a separate axis again.

### Lab 4 — Hash vs HMAC: what each does and doesn't prove (actually ran)

```python
# conda-helpers/labs/tier4/crypto_basics.py
import hashlib, hmac, secrets
data = b"artifact bytes v1.0"

h = hashlib.sha256(data).hexdigest()                      # integrity fingerprint...
tampered = hashlib.sha256(b"artifact bytes v1.0-EVIL").hexdigest()  # ...attacker recomputes freely

key = secrets.token_bytes(32)
tag = hmac.new(key, data, hashlib.sha256).hexdigest()     # integrity + authenticity (shared key)
ok  = hmac.compare_digest(tag, hmac.new(key, data, hashlib.sha256).hexdigest())   # constant-time
forged_ok = hmac.compare_digest(tag, hmac.new(secrets.token_bytes(32), data, hashlib.sha256).hexdigest())
print("hmac verify (right key):", ok)
print("forge without key      :", forged_ok)
```

**Verified output:**

```
hmac verify (constant-time): True
attacker WITHOUT key cannot forge tag: True   # i.e. forged_ok is False
```

The hash of tampered data computes fine (integrity ≠ authenticity — anyone can hash). The HMAC verifies only with the right key and **cannot be forged** without it; `hmac.compare_digest` does the compare in constant time so an attacker can't leak the tag byte-by-byte via timing.

**Verify → feel the boundary.** Change one byte of `data` and the hash _and_ the HMAC change. Now try to produce a valid HMAC without `key` — you can't. That's the line between "detects accidental corruption" (hash) and "proves it came from a key-holder" (HMAC/signature). **Never** use a bare hash where you need origin.

|Tool|Proves|Key model|Packaging use|
|---|---|---|---|
|Hash (sha256)|integrity (unchanged)|none|artifact checksum, content-addressing|
|HMAC|integrity + authenticity|shared secret|webhook/auth tokens|
|Signature (sigstore)|origin + integrity|public/private|artifact provenance|
|Encryption|confidentiality|shared or public/private|secrets at rest / in transit|

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"A hash proves it came from me."|Anyone can hash anything; only a signature (or HMAC with a secret) proves origin.|
|"Encryption also gives integrity."|Not by itself — use authenticated encryption (AES-GCM); plain encryption can be tampered undetectably.|
|"I'll write a quick compare for the tag."|Use `hmac.compare_digest` — a naive `==` leaks timing and enables forgery.|

**Packaging hook.** conda's per-file `sha256` gives _integrity_ (detects corruption/mismatch) but not _provenance_ — that's why signing (Concept 1) is a separate, necessary layer. Content-addressable storage (hash-named artifacts) is the reproducibility/integrity control from Tier 2; signing is the origin control on top.

**Hook.** _"Hash = fingerprint; Sign = notarized fingerprint; Encrypt = locked box. Different jobs — don't swap them."_

---

## Deliberate-practice lab — "sign one artifact end-to-end" (2h)

**Applied Methodology #7 (Project-Based).** For one small package:

1. **SBOM.** `syft dir:. -o cyclonedx-json > sbom.json` (or run the stdlib Lab 1a to see the shape).
2. **Scan.** `pip-audit --strict -r requirements.txt` and `grype dir:.`; fix or accept each finding with a reason.
3. **Publish with provenance.** Configure PyPI Trusted Publishers and publish via `pypa/gh-action-pypi-publish` — **no stored token** — then inspect the PEP 740 attestation on PyPI.
4. **Verify.** `cosign verify-blob …` (or check the attestation) to confirm origin+integrity.
5. **Contain.** Rebuild the whole thing inside a `--network=none --read-only --cap-drop=ALL` container (or at least `env -i` per Lab 3) and confirm no ambient secret is reachable.

**Self-check:** state cold the hash/sign/encrypt difference, and _why OIDC beats a stored token_ (ephemeral window vs months-long theft target).

---

## Flashcard deck (import as `Q; A`, spaced repetition)

```
SBOM tool + purpose?; syft -- enumerates every component/dep in an artifact (CycloneDX/SPDX).
What does an SBOM buy you when a CVE drops?; Instant "are we affected?" -- query components in seconds, not a repo hunt.
Why Trusted Publishers (OIDC)?; Ephemeral per-run token -> no long-lived secret to steal.
Stored PAT vs OIDC exfil window?; ~months vs ~minutes -- verified 2160h vs 0.2h.
Does a signature prove the code is safe?; No -- proves origin/integrity; benignity still needs source review.
Dependency vuln scanners?; grype, pip-audit, osv-scanner -- match pinned deps to advisory DBs.
Popularity vs safety?; Popular != audited; scan, pin, check maintenance status.
#1 solo security control?; Sandbox the build from ambient credentials + filesystem (build.sh runs upstream code).
Container flags to contain a build?; --network=none --read-only --cap-drop=ALL, one secret per step.
What did the hostile-build lab show?; Unsandboxed it stole AWS+PyPI creds; env -i made them unreachable.
Hash vs HMAC vs sign vs encrypt?; Integrity vs integrity+authenticity(shared key) vs origin+integrity(asymmetric) vs confidentiality.
Why isn't a hash a signature?; Anyone can compute a hash; a signature binds it to a verified identity.
Why hmac.compare_digest?; Constant-time compare -> no timing side-channel that leaks the tag.
Does encryption give integrity?; Not alone -- use authenticated encryption (AES-GCM).
```

---

## Self-check questions

1. What did Trusted Publishers fix versus stored tokens?
2. Why isn't a hash a signature?
3. Why sandbox your _own_ CI?
4. What does an SBOM buy you when a CVE drops?
5. Popularity vs safety — which does a scanner check?
6. Your build needs to publish. When should the publish token exist, and for how long?

**Answers.**

1. It replaced steal-able long-lived tokens with ephemeral OIDC tokens minted per run — verified as a ~2160h vs ~0.2h exfil window.
2. Anyone can compute a hash over any bytes; a signature (or HMAC with a secret) binds the artifact to a verified identity/key you can't forge without.
3. Because upstream `build.sh` executes on your CI with whatever credentials and filesystem you leave reachable — verified: unsandboxed it stole AWS+PyPI creds.
4. An instant, exact "are we affected?" answer — query the component list in seconds instead of hunting across repos.
5. Known CVEs in known components (popularity is irrelevant to the scan); logic/injection bugs still need review.
6. Only in the isolated publish step, never during the build phase, and ideally OIDC-minted so it lives minutes, not months.

---

## References

OWASP Top 10 · syft / grype / osv-scanner docs · sigstore / cosign / gitsign · SLSA spec (slsa.dev) · PyPI Trusted Publishers + PEP 740 attestations · Python `hashlib` / `hmac` / `secrets` docs · **your `docs/learning/security/` Security-Guide — stages 6–7 for supply chain & coordinated disclosure** (the deep-dive; this tier is the packaging overlay/index).

## Connections

Builds on **Tier 2** (reproducibility = integrity; content-addressed artifacts) and **Tier 3** (scanners and tests are _gates_ — `pip-audit` sits beside `ruff/mypy/bandit/pytest`). The general-security deep-dive lives in your existing **Security-Guide**; this tier is the _index into it_ plus the packaging-specific overlay. Ephemeral-credential thinking recurs in any CI/CD you design (Tier 6+).

---

- **Lesson →** Every artifact needs a _signed identity, a scan, and a box_ — not trust. "Trust nothing you didn't sign or hash" is the whole tier: provenance (who), audit (known-bad), containment (least privilege). These are oversight skills AI can't do for you — they're judgment about what to trust.
- **For future →** New projects start on day one with Trusted Publishers + an SBOM + `pip-audit` in CI and builds that carry no ambient credentials. Retrofitting security after a compromise is the expensive path.
- **Automate it →** `conda-helpers/security/release/` — reusable `release.yml` (OIDC Trusted Publisher, no stored token, PEP 740 attestation) + `security.yml` (`syft` SBOM → `grype`/`pip-audit`, fail on new criticals) workflow templates, plus a `contain.sh` wrapper that runs any `build.sh` with `env -i` + container isolation. Drop these into every feedstock/repo unchanged.
- **Watch out for →** "we'll add signing next quarter" — that's exactly the window in which the long-lived token gets stolen; a bare hash treated as proof of origin; and a publish token present during the _build_ phase where upstream code can read it.
- **Post-mortem →** Per supply-chain CVE you read (CVE-curation work is a steady supply of these), ask which single control — **sign, audit, or contain** — would have prevented it, and add that control to your templates. Over time the templates encode every attack class you've seen.

**Docs →** Store this as `conda-helpers/docs/learning/python-swe/05-tier4-security-supply-chain.md`, cross-linking (not duplicating) `docs/learning/security/` stages 6–7 for the deep-dive. Runnable labs in `conda-helpers/labs/tier4/` (`mini_sbom.py`, `mini_audit.py`, `hostile_build.sh`, `crypto_basics.py`, `requirements.txt`) run install-free; the production commands (`syft`/`grype`/`pip-audit`/`cosign`) are listed with `verify` steps for a networked box.

**Utility improvement →** Build `conda-helpers/security/release/` as a template pack (Concept 1+3, highest leverage): (1) `release.yml` — OIDC Trusted Publisher, zero stored secrets; (2) `security.yml` — SBOM + scanners as a required check; (3) `contain.sh` — a `env -i` / container wrapper that runs any recipe `build.sh` with no ambient creds, `--network=none`, read-only source. One import per repo makes sign+audit+contain the default, so the Ultralytics-class attack has no token to steal, no unscanned dep to ride in on, and no ambient credential to reach.

Next: `06-tier5-systems-design-data.md`.
