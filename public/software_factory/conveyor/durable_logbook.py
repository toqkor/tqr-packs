"""Crash-recoverable SQLite durable logbook and OpenSpec brownfield delta validator."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if _SRC_DIR.is_dir() and str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from tqr_domain_software_factory.runtime_helpers import (  # noqa: E402
    BudgetExceededError,
    DurableLogbook,
    RunStatus,
    SubtaskState,
)


class OpenSpecDeltaError(ValueError):
    """Raised when a brownfield change (>= 3 files) lacks a valid OpenSpec delta."""


_DELTA_SECTION_RE = re.compile(
    r"(?im)^(?:#{1,4}\s*|\*\*)?(ADDED|MODIFIED|REMOVED)\b[:*\s]*"
)


def validate_openspec_delta(
    changed_files: list[str],
    delta_markdown: str,
    min_files: int = 3,
) -> dict[str, Any]:
    """Validate that brownfield changes touching >= min_files include ADDED/MODIFIED/REMOVED sections."""
    required = len(changed_files) >= min_files
    if not required:
        return {
            "required": False,
            "valid": True,
            "file_count": len(changed_files),
            "sections_found": [],
            "reason": "Below brownfield delta threshold.",
        }
    found = sorted({m.group(1).upper() for m in _DELTA_SECTION_RE.finditer(delta_markdown or "")})
    has_body = len((delta_markdown or "").strip()) >= 20
    valid = bool(found) and has_body
    return {
        "required": True,
        "valid": valid,
        "file_count": len(changed_files),
        "sections_found": found,
        "reason": "OK" if valid else "Brownfield change >= 3 files requires non-empty ADDED/MODIFIED/REMOVED delta.",
    }


def require_openspec_delta(
    changed_files: list[str],
    delta_markdown: str,
    min_files: int = 3,
) -> dict[str, Any]:
    """Raise OpenSpecDeltaError when a brownfield delta is required but invalid."""
    res = validate_openspec_delta(changed_files, delta_markdown, min_files=min_files)
    if not res["valid"]:
        raise OpenSpecDeltaError(res["reason"])
    return res


__all__ = [
    "BudgetExceededError",
    "DurableLogbook",
    "OpenSpecDeltaError",
    "RunStatus",
    "SubtaskState",
    "require_openspec_delta",
    "validate_openspec_delta",
]
