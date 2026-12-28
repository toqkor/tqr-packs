---
type: Runbook
title: "Runbook: PEP 561 Typing Marker & Package Exports"
description: "Creating py.typed, typed package distribution, and wheel packaging validation."
tags: [coding, python, typing, pep-561]
status: stable
generated: { by: "process:tqr-import-pipeline", at: "2026-10-20T07:40:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-20T07:40:00Z" }
stale_after: "2027-04-20"
ccm_layer: runbooks
domain: coding
subdomain: engineering
tqr_version: "2026.10.20"
---

## PEP 561 Typing

The `py.typed` marker file tells type checkers this package ships inline types.

**Critical**: Place it inside `src/{package_name}/py.typed`, NOT project root.

```bash
# Create the marker
touch src/{package_name}/py.typed
```

**Why inside the package?** sdist includes everything tracked by git, but wheel only includes
what setuptools is told to package. `py.typed` at root goes in sdist but NOT the wheel.
Users install wheels. The `[tool.setuptools.package-data]` section above ensures it's included.

**Verify after building:**

```bash
python -m build
unzip -l dist/*.whl | grep py.typed
# Should show: src/{package_name}/py.typed
```

---


---

## __init__.py Template

```python
# src/{package_name}/__init__.py
"""Top-level package for {package_name}."""

try:
    from {package_name}._version import (  # type: ignore[import-not-found]
        __version__,
        __version_tuple__,
    )
except ImportError:
    __version__ = "0.0.0.dev0"
    __version_tuple__ = (0, 0, 0, "dev0")
```

The try/except handles the case where the package is imported without being installed
(e.g., in editable mode before first build). setuptools-scm generates `_version.py`
during build.

---
