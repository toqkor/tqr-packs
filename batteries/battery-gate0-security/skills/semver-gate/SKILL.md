---
type: Skill
name: semver-gate
title: "Semver Gate"
description: "Hybrid skill bred from package-version-diff-audit x supply-chain-security (Heterosis 3.042x). Checks Python AST API contracts, PEP 562 lazy loaders, __slots__ mock parity, .whl/.tar.gz security, PEP 561 py.typed markers, and Rust C-ABI exports before release."
status: stable
tags: [tqr, skill, battery-gate0-security]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: ["human:maintainer"]
stale_after: "2027-06-28"
---

# semver-gate (Bred Hybrid: `package-version-diff-audit` × `supply-chain-security`)

Cross-breeds AST contract diffing with in-memory wheel/sdist supply-chain checks and Classic TDD Red-witness generation (Heterosis `3.042x`). Promoted to standalone MIT OSS package #21 (`semver-gate`).

## 📐 TQR Concept Contract

```yaml
routing:
  when: [semver-gate, release-gate, wheel-audit, api-contract-gate, abi-diff]
  reads:
    - ../../rules/battery-gate0-security.md
    - ../../SECURITY.md
  never_load:
    - tests/fixtures/
  tools: [run_command, read_file, write_file, call_mcp_tool]
  computations: ["tqr-maintenance semver --json", "tqr gate0 --json"]
  artifact: optional
```

## ⚡ Core Execution & `tqr` Commands

1. Run `semver-gate` through `TQRClient` or the unified CLI before tagging a release:

```python
from tqr import TQRClient

client = TQRClient()
res = client.batteries.invoke(
    "semver-gate",
    {
        "action": "chain",
        "base_files": {"pkg/api.py": "def fetch(url: str, timeout: int = 10) -> str: return url"},
        "target_files": {"pkg/api.py": "def fetch(url: str) -> str: return url"},
        "version_bump": "minor",
    },
)
assert res["passed"] is False
```

```bash
tqr battery run semver-gate --params '{"action": "benchmark"}'
semver-gate diff ./base_src ./target_src --json
semver-gate wheel ./dist/pkg-1.0.0-py3-none-any.whl --json
```

## 🛡️ Six Audited Contract Surfaces

| # | Contract Surface | Blocking Checks |
| :-: | :--- | :--- |
| **1** | **AST Signatures** | Removed functions/methods, removed or reordered parameters, sync/async flips. |
| **2** | **PEP 562 & `__slots__`** | Removed `__getattr__` lazy loaders, `__slots__` without `__dict__`, broken `mock.patch` targets. |
| **3** | **Exception MRO** | Narrowed base classes on `*Error` and `*Exception` classes. |
| **4** | **Wheel & Sdist Security** | Zip-slip `../` entries (`CWE-22`) and leaked `.env`, `.bak`, or AI config files (`CWE-200`). |
| **5** | **PEP 561 & Packaging** | Missing `py.typed` markers, `requires-python` floor bumps, unrequested core dependencies. |
| **6** | **Rust / C-ABI** | Removed `pub extern "C" fn` exports scanned by `semver-gate-rs` (`#![forbid(unsafe_code)]`). |

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and uses `tqr` (`from tqr import TQRClient`, `tqr battery run semver-gate`) and Gate 0 invariants.
