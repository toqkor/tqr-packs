---
type: Reference
title: SecureGuard (safeconf) — Stage 1 Defensive Python Reference Lab
description: Runnable reference lab illustrating type-driven boundary parsing and safe YAML configuration loading.
tags:
- tqr
- coding
- security
- examples
- safeconf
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

# SecureGuard (`safeconf`) — Defensive Python Reference Lab

Runnable reference implementation paired with `02-stage1-defensive-python.md` demonstrating type-driven boundary parsing (`NewType`, `SecretStr`, `load_config`), safe YAML loading, path traversal guards, and negative security tests.

## Included Files

- `environment.yml`
- `secureguard/__init__.py`
- `secureguard/data/test.yaml`
- `secureguard/data/test_bad.yaml`
- `secureguard/data/test_missing_cert.yaml`
- `secureguard/main.py`
- `secureguard/safe_types.py`
- `secureguard/safeconf/__init__.py`
- `secureguard/safeconf/errors.py`
- `secureguard/safeconf/loader.py`
- `secureguard/safeconf/model.py`
- `secureguard/safeconf/safe_types.py`
- `secureguard/safeconf/typecheck.py`
- `tests/__init__.py`
- `tests/test_safeconf.py`

## Verification Command

```bash
python3 -m pytest tests/test_safeconf.py
```
