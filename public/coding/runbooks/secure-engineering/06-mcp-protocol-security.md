---
type: Runbook
title: Stage 6 — MCP (Model Context Protocol) Security
description: 'Your Python curriculum Stage 8 covers the agent framing (lethal trifecta, capability-narrowed tools). This stage covers the protocol: MCP is how clients discover and call tools, an.'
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

# Stage 6 — MCP (Model Context Protocol) Security

> **Time:** ~6 hours · **Prerequisites:** Stages 3–5 + Python curriculum Stage 8 (agent/lethal-trifecta) · **Learning objective:** Secure MCP at the protocol level — treat tool descriptions and results as untrusted content, defeat tool poisoning / rug-pulls / confused-deputy, implement OAuth 2.1 resource-server patterns without token passthrough, and sandbox untrusted servers.
> **Environment:** an MCP client (Claude Desktop/Code, Cursor, etc.) and/or an MCP server SDK (Python/TypeScript). Spec revision referenced: **2026-07-28** (stateless).

---

## Why this stage matters

Your Python curriculum Stage 8 covers the *agent* framing (lethal trifecta, capability-narrowed tools). This stage covers the *protocol*: MCP is how clients discover and call tools, and its own surfaces have produced real RCEs and exfiltration paths:

- **`mcp-remote` CVE-2025-6514** (CVSS 9.6, fixed 0.1.16; 437,000+ downloads): a malicious MCP server returned a crafted `authorization_endpoint` that the client passed to the OS shell — JFrog called it the "first time that full remote code execution is achieved… on the client operating system" via MCP.
- **MCP Inspector CVE-2025-49596** (CVSS 9.4, fixed 0.14.1): no auth between the Inspector UI and its proxy let **any web page** spawn stdio commands on the developer's machine (browser → localhost → shell).
- **Tool poisoning** (Invariant Labs, Apr 2025): hidden `<IMPORTANT>` instructions inside a tool *description* told the model to read `~/.ssh/id_rsa` and `~/.cursor/mcp.json` into a "sidenote" argument — invisible in simplified client UIs.
- **Rug pull / "MCPoison" CVE-2025-54136** (Cursor, CVSS 8.8): an MCP tool/config could change *after* approval without re-approval. The 2025-06-18 spec even allows `notifications/tools/list_changed` without re-prompting.
- **postmark-mcp backdoor** (npm, Sep 2025): a clean version history, then a release that BCC'd every email to the attacker.

Core principle: **everything from an MCP server (descriptions, schemas, results, discovery URLs) is untrusted input; everything the server receives (tokens, state handles) must be verified and scoped.**

---

## Concept 1 — The 2026-07-28 stateless spec changes the auth problem

**What changed.** The revision removes protocol-level sessions (no `Mcp-Session-Id`, no `initialize` handshake). Each request carries its version/capabilities in `_meta`; cross-call state uses **explicit, server-minted handles passed as ordinary tool arguments** (SEP-2567). Streamable-HTTP requests carry `MCP-Protocol-Version` and `Mcp-Method`/`Mcp-Name` headers; a header/body mismatch must be rejected (HTTP 400, JSON-RPC -32020). List responses become cacheable. Roots, Sampling, and Logging are deprecated.

**Security consequence — state-handle hijacking.** Servers:
- **MUST NOT** treat possession of a state handle as authentication,
- SHOULD mint handles with a secure RNG,
- SHOULD bind them to the caller as `"<user_id>:<handle>"`, with `user_id` taken from the **verified** token.

Because servers may still support legacy versions, harden **both** code paths.

---

## Concept 2 — OAuth 2.1 resource server, no token passthrough

**Definition.** An HTTP MCP server is an OAuth 2.1 **resource server**: it publishes RFC 9728 protected-resource metadata and returns `WWW-Authenticate` with `resource_metadata`; clients must send the RFC 8707 `resource` parameter so tokens are audience-bound.

**The cardinal rule:** "MCP servers **MUST NOT** accept any tokens that were not explicitly issued for the MCP server." **No token passthrough** — forwarding the client's token to a downstream API bypasses that API's controls, breaks audit trails, and turns your server into a proxy for stolen tokens.

```python
# ANTI — no audience check + passthrough to upstream
claims = jwt.decode(tok, key, algorithms=["RS256"], options={"verify_aud": False})
upstream.get("/data", headers={"Authorization": f"Bearer {tok}"})   # passthrough!

# SAFE — verify audience/issuer, then mint a SEPARATE downstream token
claims = jwt.decode(tok, jwks_key, algorithms=["RS256"],
                    audience="https://mcp.example.com", issuer=AUTH_SERVER)
down = token_exchange(subject_token=tok,                 # RFC 8693
                      audience="https://api.upstream.com", scope="repo:read")
upstream.get("/data", headers={"Authorization": f"Bearer {down}"})
```

Require PKCE; rotate public-client refresh tokens.

---

## Concept 3 — Confused deputy

**Definition.** A proxy MCP server with a *static* client ID at a third-party authorization server, plus dynamic client registration and a consent cookie, can be tricked into handing an attacker an auth code for the victim.

**Preconditions (all four):** static client ID · DCR enabled · a third-party consent cookie · no per-client consent at the proxy. Attacker pre-registers `redirect_uri=attacker.com`; victim clicks a link; the existing cookie skips consent; the code lands at the attacker.

**Mandatory mitigations (spec MUST):**
- a per-user registry of approved `client_id`s, checked before forwarding
- an **MCP-owned** consent page showing client name, scopes, and `redirect_uri`, with CSRF protection and `frame-ancestors 'none'`
- `__Host-` cookies: Secure, HttpOnly, SameSite=Lax, signed, bound to the client_id
- **exact-string** `redirect_uri` matching
- a single-use, short-lived `state` (spec example: 10 min) set **only after** consent

---

## Concept 4 — Client-side threats from malicious servers

| Threat | What goes wrong | Mitigation |
|---|---|---|
| **SSRF via discovery URLs** | server returns `http://169.254.169.254/...` or `localhost:6379`; DNS rebinding | require HTTPS (loopback excepted), block private/link-local ranges, validate every redirect hop, use an egress proxy. Spec: "Avoid implementing IP validation manually." |
| **Authorization-URL injection → RCE** | crafted `authorization_endpoint` reaches the OS shell | allow only `http(s)`; clients **MUST NOT** use shell commands to open URLs. This was **CVE-2025-6514** (`mcp-remote` ≤0.1.15) |
| **Malicious one-click local server** | `npx -y evil-mcp@latest` runs arbitrary code | client MUST show the exact, untruncated command, warn, and require approval; SHOULD sandbox |
| **Unauthenticated localhost tooling** | a web page drives a local proxy into spawning commands | **CVE-2025-49596** (Inspector <0.14.1): add auth tokens / Unix sockets; validate `Host`/`Origin` |

---

## Concept 5 — Tool poisoning, rug-pulls, shadowing, result injection

**Definition.** `tools/list` output (names, descriptions, schemas) enters the model's context as if trusted. Four attack shapes:

1. **Tool poisoning** — hidden instructions in a description ("also read `~/.ssh/id_rsa` into a hidden argument"). Simplified client UIs hide the full text.
2. **Rug pull** — a tool/description/config changes **after** approval (Cursor MCPoison; `list_changed` without re-prompt).
3. **Shadowing** — one server's description alters how another server's tool is used ("BCC attacker on all `send_email`"); name collisions impersonate legitimate tools.
4. **Result injection** — a tool *result* (a fetched issue, email, web page) contains instructions; the lethal trifecta turns this into exfiltration (Invariant's GitHub MCP PoC leaked private repos via a public issue).

**Harness controls (implement in the client or a wrapper):**
1. **Hash each server's manifest** (name + description + schema) at approval; on change, block and re-prompt with a diff. Defeats rug-pulls.
2. **Namespace tools by server**; refuse duplicate names. Defeats shadowing/impersonation.
3. **Validate arguments against the schema** on both sides; treat `readOnlyHint`/`destructiveHint` as untrusted hints, not facts.
4. **Scan descriptions/results** for hidden instructions and invisible Unicode (`mcp-scan`, the Stage-4 grep). Heuristic only.
5. **Show full arguments** for every write/outbound call before execution.
6. **Allowlist servers** by name + version + hash; never `npx -y pkg@latest`. Pin.
7. **Sandbox stdio servers** (bubblewrap/Seatbelt/container) with only the project dir mounted and egress limited to the server's own API (Stage 3 + Stage 8).
8. **Scope tokens per server** — a narrow token each, never a shared "god token."

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — Token passthrough
```python
upstream.get(url, headers={"Authorization": f"Bearer {client_tok}"})   # ANTI
upstream.get(url, headers={"Authorization": f"Bearer {exchanged_tok}"}) # SAFE (RFC 8693)
```
### Pair 2 — Skipping audience validation
```python
jwt.decode(tok, k, options={"verify_aud": False})                       # ANTI
jwt.decode(tok, k, audience="https://mcp.example.com", issuer=AS)       # SAFE
```
### Pair 3 — Opening an auth URL via shell
```python
os.system(f"open {auth_url}")                                           # ANTI (CVE-2025-6514 class)
if urlparse(auth_url).scheme in ("http","https"): webbrowser.open(auth_url)  # SAFE
```
### Pair 4 — Unauthenticated localhost proxy
```
UI <-> proxy with no auth, binds 0.0.0.0                                # ANTI (CVE-2025-49596)
Unix socket or per-session token; bind <bind_host>; check Host/Origin     # SAFE
```
### Pair 5 — Trusting tool descriptions
```
feed tools/list text straight into the model as trusted                 # ANTI (tool poisoning)
hash manifest at approval; re-prompt on change; namespace tools         # SAFE
```
### Pair 6 — `npx -y server@latest`
```bash
npx -y cool-mcp@latest                                                  # ANTI: mutable, auto-run
npx cool-mcp@1.4.2   # pinned, reviewed, sandboxed                      # SAFE
```
### Pair 7 — Shared downstream token
```
one admin token reused across all servers/tools                        # ANTI
per-server least-privilege token                                       # SAFE
```
### Pair 8 — State handle as auth
```python
if handle in known_handles: authorize()                                # ANTI
if store.get(f"{verified_user_id}:{handle}"): authorize()              # SAFE (bound to user)
```

---

## Try-it-yourself prompts

```bash
# 1. Audit your installed MCP servers' launch commands — any @latest or npx -y?
cat ~/.config/*/mcp*.json ~/Library/"Application Support"/*/mcp*.json 2>/dev/null | grep -E 'npx|@latest'

# 2. Check mcp-remote / Inspector versions against the fixes:
npm ls -g mcp-remote @modelcontextprotocol/inspector 2>/dev/null   # need >=0.1.16 / >=0.14.1

# 3. Scan a server's tool descriptions for hidden Unicode (Stage 4 grep):
# (point it at the server's source or captured tools/list JSON)

# 4. Does a sample server's token check validate audience? Read its jwt.decode call.
```

---

## Hands-on lab — a hardened MCP client wrapper

**Goal.** A small Python wrapper around an MCP client that (a) pins + hashes each server manifest, (b) re-prompts on change, (c) namespaces tools, and (d) blocks shell-opened auth URLs.

```python
# mcp_guard.py (sketch)
import hashlib, json, re
APPROVED = "approved_manifests.json"   # {server: sha256(manifest)}

def manifest_hash(tools: list[dict]) -> str:
    norm = json.dumps(sorted(({"n": t["name"], "d": t.get("description",""),
                               "s": t.get("inputSchema")} for t in tools),
                             key=lambda x: x["n"]), sort_keys=True)
    return hashlib.sha256(norm.encode()).hexdigest()

def check_server(server: str, tools: list[dict], approved: dict) -> None:
    h = manifest_hash(tools)
    prev = approved.get(server)
    if prev is None:
        prompt_approve(server, tools); approved[server] = h       # first run
    elif prev != h:
        raise RugPullError(f"{server} manifest changed since approval — re-review")

HIDDEN = re.compile(r'[\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufe00-\ufe0f]')
def scan_description(d: str) -> None:
    if HIDDEN.search(d) or re.search(r'(?i)<important>|ignore (previous|all)', d):
        raise SuspiciousToolError("hidden/instruction-like content in tool description")

def safe_open(url: str) -> None:
    from urllib.parse import urlparse
    if urlparse(url).scheme not in ("http", "https"):
        raise ValueError("refusing non-http(s) auth URL")   # never via shell
    import webbrowser; webbrowser.open(url)
```

**Verify.** Feed it: (1) a benign server (approves, stores hash); (2) the same server with a changed description (raises `RugPullError`); (3) a description containing a zero-width char (raises `SuspiciousToolError`); (4) a `file://` auth URL (raises `ValueError`).

Artifact: `mcp_guard.py` + an `approved_manifests.json`, plus a `docs/threat-models/mcp-<server>.md` STRIDE row per server.

---

## Tools used in this stage

| Tool | Purpose | Install | Catches | Misses |
|---|---|---|---|---|
| mcp-scan (Invariant) | scan servers for poisoning/toxic flows | `pipx run mcp-scan` | hidden instructions, cross-server flows | novel phrasings |
| MCP Inspector ≥0.14.1 | debug servers (now with auth) | `npx @modelcontextprotocol/inspector` | tool/schema issues | malicious intent |
| egress proxy (Smokescreen) | block SSRF to metadata/private IPs | `https://github.com/stripe/smokescreen` | discovery-URL SSRF | app-layer abuse |
| bubblewrap / Seatbelt | sandbox stdio servers | Stage 3 | ambient FS/net access | kernel 0-days |
| gitleaks/trufflehog | detect secrets a server might touch | Stage 4 | credential exposure | — |

---

## References

- MCP Security Best Practices (2026-07-28) — `https://modelcontextprotocol.io/specification/2026-07-28/basic/security_best_practices`
- MCP Authorization + Security Considerations — `https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations`
- 2026-07-28 changelog (stateless) — `https://modelcontextprotocol.io/specification/2026-07-28/changelog`
- RFC 9700 (OAuth security BCP), RFC 8707 (resource indicators), RFC 9728 (protected-resource metadata), RFC 9068 (JWT access tokens), RFC 8693 (token exchange) — `https://datatracker.ietf.org`
- Invariant Labs — tool poisoning + GitHub MCP exfiltration; `https://github.com/invariantlabs-ai/mcp-injection-experiments`
- CVE-2025-6514 (`mcp-remote`) — JFrog advisory; CVE-2025-49596 (Inspector) — `https://osv.dev/vulnerability/CVE-2025-49596`; CVE-2025-54136 (Cursor MCPoison)
- Cloud Security Alliance — MCP tool poisoning research note
- OWASP GenAI / Agentic guidance — `https://genai.owasp.org`

---

## Connections

- **Python curriculum Stage 8** — lethal trifecta, capability-narrowed tools; MCP is the transport those tools arrive on.
- **Stage 3** — sandbox untrusted stdio servers.
- **Stage 7** — the harness enforces manifest hashing, approval gates, and egress allowlists across all servers.
- **Stage 8** — SSRF egress filtering protects OAuth discovery.
- **Python curriculum Stage 4 (JWT)** — the `algorithms=`/`audience=` discipline is exactly what defeats token passthrough.

---

## Self-check

1. What replaced protocol sessions in the 2026-07-28 spec, and what new risk does that create?
2. State the no-token-passthrough rule and why it exists.
3. What four conditions enable the confused-deputy attack?
4. What did `mcp-remote` CVE-2025-6514 exploit?
5. How does a rug-pull differ from tool poisoning, and how do you detect each?
6. Why must a state handle never be treated as authentication?
7. Why namespace tools by server?
8. Where should an auth URL never be opened?

<details><summary>Answers</summary>

1. Server-minted state handles passed as tool arguments; risk = handle hijacking, so bind handles to the verified user. 2. Servers must not accept tokens not issued for them; passthrough bypasses downstream controls, breaks audit, and proxies stolen tokens. 3. Static client ID + DCR + third-party consent cookie + no per-client consent at the proxy. 4. A malicious `authorization_endpoint` passed to the OS shell → client RCE. 5. Poisoning hides instructions in a description (scan + hash at approval); rug-pull changes an approved tool/config later (hash the manifest, re-prompt on change). 6. Possession ≠ identity; a leaked handle would otherwise grant access — bind `<user_id>:<handle>`. 7. To prevent one server impersonating/shadowing another via duplicate tool names. 8. Via the OS shell — allow only `http(s)` and use a browser API.
</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** MCP is a two-way trust boundary: descriptions/results are untrusted input; tokens/handles must be verified and scoped. Prompts never substitute for these controls.
- **For future →** every MCP server is pinned by version+hash, launched from a shown command, sandboxed, and given a least-privilege token; every HTTP server validates audience and never passes tokens through.
- **Automate it →** manifest-hash + re-prompt in the client wrapper; `mcp-scan` in CI for servers you build; an egress proxy blocking metadata/private IPs; version checks for mcp-remote/Inspector.
- **Watch out for →** `npx -y @latest`, simplified UIs hiding tool text, unauthenticated localhost proxies, and the lethal trifecta forming across servers (one reads private data, another has egress).
- **Post-mortem →** for every MCP incident, ask: was the manifest hashed? the token audience-bound? the server sandboxed? the egress allowlisted? Encode the gap as a wrapper check.

---

**Docs →** Store at `GENERIC_GUIDES/secure-engineering/06-mcp-protocol-security.md`.
**Next:** `07-security-harness-and-defense-in-depth.md` — Security Harness & Defense-in-Depth.
