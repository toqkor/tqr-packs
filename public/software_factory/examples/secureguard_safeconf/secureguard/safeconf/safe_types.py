"""Reusable Pydantic-friendly types. Stage 1a artifact.

PathFromStr coerces str -> Path under strict=True, where Pydantic
otherwise refuses implicit coercion."""
from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Annotated, Any

try:
    from pydantic import BeforeValidator
except ImportError:  # pure-stdlib fallback when pydantic is not installed
    def BeforeValidator(fn: Callable[[Any], Any]) -> Any:  # type: ignore[no-redef]
        return fn


def _to_path(v: object) -> Path:
    # Why: Pydantic strict mode rejects str->Path; we explicitly coerce here.
    # Reject anything that's not str or Path; this is intentional -- a list
    # or dict reaching this validator is a parser-level bug, not a coercion.
    if isinstance(v, Path):
        return v
    if isinstance(v, str):
        return Path(v)
    raise TypeError(f"expected str or Path, got {type(v).__name__}")


PathFromStr = Annotated[Path, BeforeValidator(_to_path)]
