# safe_types.py
"""Reusable Pydantic-friendly constrained types for boundary inputs."""
from __future__ import annotations

from typing import Annotated, Any, Literal, NewType

try:
    from pydantic import Field
except ImportError:  # pure-stdlib fallback when pydantic is not installed
    def Field(**kwargs: Any) -> Any:  # type: ignore[no-redef]
        return kwargs

# Identifiers
UserId = NewType("UserId", int)
OrderId = NewType("OrderId", int)
TenantId = NewType("TenantId", str)

# Primitives
NonEmptyStr = Annotated[str, Field(min_length=1, max_length=256, strip_whitespace=True)]
SmallInt = Annotated[int, Field(ge=0, le=10_000)]
Port = Annotated[int, Field(ge=1, le=65535)]
Probability = Annotated[float, Field(ge=0.0, le=1.0)]

# Closed sets
LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
Env = Literal["dev", "staging", "prod"]
HttpMethod = Literal["GET", "POST", "PUT", "PATCH", "DELETE"]

# Patterns
Slug = Annotated[str, Field(pattern=r"^[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?$")]
Hex64 = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]   # SHA-256 hex digest
SemVer = Annotated[str, Field(pattern=r"^\d+\.\d+\.\d+(?:-[\w.]+)?(?:\+[\w.]+)?$")]
