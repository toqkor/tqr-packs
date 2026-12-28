---
type: Skill
name: agent-ready-cloudflare
title: "Agent Ready Cloudflare"
description: "Audit and improve website readiness for AI agents using the Cloudflare \"Is It Agent Ready?\" scanner (isitagentready.com). Covers scanning via API, interpreting results, generating implementation prompts, and fixing every check. Use when the user mentions \"agent ready\", \"isit"
status: draft
tags: [tqr, skill, battery-os-dashboard]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Agent Ready — Cloudflare Scanner & Web Readiness

Audit websites and portals for AI agent discovery and autonomous consumption readiness. Generates actionable implementation plans and verification checks across 15+ modern specifications.

---

## 🧭 Comprehensive Agent Readiness Specifications (EXP-024)

1. **RFC 9727 (API Catalog):**
   - Served at `/.well-known/api-catalog` with `application/linkset+json`.
   - Links to service-desc, service-doc, and OpenAPI specifications.

2. **RFC 8288 (Link Response Headers):**
   - Injected on origin root responses via Nginx `add_header Link ... always;`.
   - Relationships: `api-catalog`, `service-desc`, `service-doc`, `describedby`.

3. **RFC 9728 (OAuth Protected Resource Metadata):**
   - Served at `/.well-known/oauth-protected-resource`.
   - **Crucial Invariant:** Scanners request path-specific metadata (`/.well-known/oauth-protected-resource/<path>`).
   - Nginx configuration must use `try_files /.well-known/oauth-protected-resource =404;` instead of `alias`.
   - The `"resource"` field must match the exact canonical URL queried by the scanner (e.g. `https://example.org/_`).

4. **RFC 8414 (OAuth 2.0 Authorization Server):**
   - Served at `/.well-known/oauth-authorization-server` with `agent_auth` metadata.

5. **Auth.md (Bot Registration Instructions):**
   - Plain Markdown served at `/auth.md` (`text/markdown`) declaring ID-JAG, email, and anonymous bot workflows.

6. **SEP-1649 (MCP Server Card):**
   - Served at `/.well-known/mcp/server-card.json`.
   - Contains `serverInfo`, `transport: "http"`, `capabilities`, and `tools` array with JSON schemas.

7. **A2A Protocol (Agent Card v1.0):**
   - Served at `/.well-known/agent-card.json`.
   - Contains `supportedInterfaces` (HTTP+JSON / JSONRPC), `capabilities`, and granular `skills`.

8. **Agent Skills Discovery RFC v0.2.0:**
   - Index served at `/.well-known/agent-skills/index.json`.
   - Contains `$schema`, `skills` array with `sha256` digest and URL to `SKILL.md`.

9. **Web Bot Auth (IETF WG):**
   - Served at `/.well-known/http-message-signatures-directory` as JWKS (Ed25519) with RFC 7638 `kid` thumbprints.

10. **ARD (Agentic Resource Discovery) ai-catalog:**
    - Served at `/.well-known/ai-catalog.json`.
    - Declares `host`, `entries` using `urn:air:<domain>:<namespace>:<name>`, and 2–5 `representativeQueries`.
    - Referenced in `robots.txt` via `Agentmap: https://<domain>/.well-known/ai-catalog.json`.

11. **WebMCP (In-browser Agent Tools):**
    - Browser API exposing functions to agents on page load.
    - Script must invoke `document.modelContext.registerTool()` or `navigator.modelContext.registerTool()` synchronously or on `DOMContentLoaded`.

12. **DNS-AID (DNS for AI Discovery):**
    - Published under `_agents.<domain>` (e.g. `_a2a._agents`, `_mcp._agents`, `_index._agents`) via `HTTPS` or `SVCB` records in DNS (Cloudflare DNS).

---

## 🛠️ Audit Flow

Scan target domain via API:

```bash
curl -s -X POST 'https://isitagentready.com/api/scan' \
  -H 'Content-Type: application/json' \
  -d '{"url":"https://example.org"}'
```

Inspect output across categories: `discoverability`, `botAccessControl`, `discovery`, `contentAccessibility`.

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TQRClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run agent-ready-cloudflare`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
