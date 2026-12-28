---
type: Skill
name: rest-api-testing
title: "Rest Api Testing"
description: "Systematic OpenAPI-contract, loopback TLS 1.2+, release-drift, and multi-step live REST API integration testing methodology for Python SDKs under TQR."
status: draft
tags: [tqr, skill, battery-coding-tdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

## 📐 TQR Concept Contract

```yaml
routing:
  when:
    [
      api-testing,
      rest-api-testing,
      openapi-contract,
      integration-tests,
      release-drift,
      endpoint-coverage,
      deprecation-check,
      loopback-tls,
    ]
  reads:
    - okf/standards/classic-tdd.md
    - okf/standards/proposal-rationale.md
    - okf/standards/skill-contract.md
    - domains/coding/runbooks/engineering/how-to-use-coding-and-security-skills.md
  never_load:
    - okf/ccm-playbook.md
  tools: [call_mcp_tool, run_command, read_file, write_file, edit_file]
  artifact: optional
```

# Skill: REST API Contract, Loopback TLS & Live Release-Drift Testing

Synthesizes OpenAPI contract validation, loopback TLS 1.2+ offline integration harnesses, Roy Mor's 5-action / 5-category / 3-flow strategy (`JSON` schema + status codes + headers + latency), release deprecation/retirement drift detection, and remote-token coverage monotonicity under TQR governance.

## ⚡ Core Workflow & `tqr` Package Usage (First-100-Lines Core)

1. **Reconcile Spec vs SDK Registry:** Compare all OpenAPI paths and HTTP verbs (`v1`, `v3`, `v3.1`, `v4`) against the SDK's static `ROUTE_MAP` and `DEPRECATION_ADVISORY`, exporting a self-contained JSON operations manifest under `tests/integration/fixtures/`.
2. **Offline Loopback TLS 1.2+ Contract Harness (`test_local_*.py`):** Execute every route, HTTP verb, header variant (`Content-Type`, `Idempotency-Key`, `Authorization`, CRLF guards), pagination `.stream()`, retry budget, and sample helper unconditionally over real loopback sockets with a self-signed certificate so local runs already achieve target branch coverage (`>= 93%`) even without remote credentials.
3. **3-Tier Live Endpoint Classification (Token-Gated):**
   - **Tier A (`A_active`):** Active collection and resource endpoints; fail on unexpected `DeprecationWarning`, non-200, missing `Data` envelope, wrong `Content-Type`, excessive latency, or `405`/`410`/`5xx`.
   - **Tier B (`B_deprecated_active`):** Legacy routes in `DEPRECATION_ADVISORY`; verify `DeprecationWarning` emission AND assert **`RELEASE DRIFT DETECTED`** if an upstream server update turns the route into `410 Gone`, `405 Method Not Allowed`, `501`, or `"Unknown resource"`.
   - **Tier C (`C_server_retired`):** Already retired server aliases (`webhook`, `messagesentstatistics`); assert client advisory warnings and expected `400`/`404`/`410` error mapping.
4. **Safe Multi-Step CRUD & Non-Accumulating Probes:** Use `try/finally` resource teardown for disposable resources (`contact`, `contactslist`, `contactfilter`, `template`, `labels`, `parseroute`) and sentinel non-existent IDs (`999_999_999_999`) for irreversible/non-deletable or email-sending endpoints (`campaigndraft_send`, `sender_validate`, `dns_check`, `tokens.update`).

```python
from tqr import TQRClient

client = TQRClient()
gate0 = client.gate0.inspect(
    "pytest --cov=domain_rest --cov-report=term-missing tests/integration -q -W error"
)
rationale_report = client.pdd.verify_rationale(
    markdown_text, proposal_type="architecture"
)
tdd_template = client.pdd.tdd_template(
    "REST API Contract & Release Drift Suite",
    findings=["#1 OpenAPI manifest parity", "#2 89-route loopback + live drift"],
)
```

```bash
# Mandatory TQR CLI & MCP verification gates:
tqr pdd rationale docs/api_testing_report.md --json
tqr pdd tdd --template --title "API Integration Suite" --findings "OpenAPI parity,Release drift"
tqr battery run classic-tdd --text path/to/tdd_report.md --json
# MCP tools: tqr_gate0_inspect, tqr_security_gate, tqr_proposal_rationale, tqr_decision_crucible
```

---

## 🎯 5-Action / 5-Category / 3-Flow Matrix

| Dimension | Verification Target | Implementation Pattern |
| :--- | :--- | :--- |
| **5 Response Actions** | Status, JSON schema, Headers, Latency, Side effects | Verify `status_code`, JSON `Data`/`Messages` keys, `Content-Type` header, wall-clock SLA `< 30s`, and DB/GET confirmation |
| **Positive + Filters** | Happy-path collections & queries | Respect OpenAPI parameter rules (`Limit` only on collection routes, required `CounterSource`/`CampaignID`/`Scale`) |
| **Negative Valid (`404`)** | Non-existent resource lookup | Probe `_NONEXISTENT_ID = 999_999_999_999` asserting `DoesNotExistError`/`ValidationError` (`400`/`404`), never `410`/`5xx` |
| **Negative Invalid (`400`)** | Schema & content-type rejections | Empty/malformed payloads (`send_v31.create({"InvalidKey": True})`, `sender.create({})`) assert `ValidationError(400)` |
| **Security & Auth (`401`/`403`)** | Auth, TLS 1.2+, injection blocks | Invalid Basic/Bearer creds (`domain(401)`), CRLF header blocks, CWE-22 path traversal rejection, wrong-CA closed failure |

---

## 📊 Coverage Monotonicity & Complementary Antigravity Ecosystem

- **Coverage Monotonicity Proof:** Offline integration suites (`tests/integration/test_local_*.py` and `test_openapi_and_routes_contract_integration.py`) run unconditionally on developer and CI machines without secrets; remote live suites (`test_live_*.py`, skipped cleanly via `pytestmark` when `MJ_APIKEY_*` env vars are absent) only add live executions over the identical line/branch denominator, guaranteeing `remote_cov >= offline_cov >= target` (`93%+`).
- **Companion External Skills & MCP Tools:** `@qaskills/cli` (`api-testing-rest`, `contract-testing-pact`, `api-pagination-testing`, `api-rate-limiting-test`), `NeverSight/skills_feed --skill api-testing`, Speakeasy OpenAPI skill, Postman MCP, and SmartBear/PactFlow MCP.

---

## 🛡️ TQR Compliance & Safety Invariants

- Strictly uses `tqr` Python SDK (`TQRClient`), `tqr` CLI, and MCP (`tqr_gate0_inspect`, `tqr_security_gate`, `tqr_proposal_rationale`).
- Never prints or stores raw API tokens, Bearer secrets, or customer emails in fixtures/docs (Rule 7).
- Never sends live non-sandboxed emails or leaves uncleaned mutable entities on test accounts; passes `SandboxMode=True` for email delivery verification and `try/finally` deletion for CRUD lifecycle tests.
