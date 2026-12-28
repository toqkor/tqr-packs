from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Annotated, Any, ClassVar

from secureguard.safeconf.safe_types import PathFromStr, _to_path

try:
    from pydantic import BaseModel, ConfigDict, Field, model_validator
except ImportError:  # pure-stdlib fallback when pydantic is not installed
    def ConfigDict(**kwargs: Any) -> dict[str, Any]:  # type: ignore[no-redef]
        return dict(kwargs)

    def Field(**kwargs: Any) -> dict[str, Any]:  # type: ignore[no-redef]
        return dict(kwargs)

    def model_validator(*, mode: str = "after") -> Callable[[Callable[..., Any]], Callable[..., Any]]:  # type: ignore[no-redef]
        def _wrap(fn: Callable[..., Any]) -> Callable[..., Any]:
            fn._is_after_validator = mode == "after"
            return fn

        return _wrap

    class BaseModel:  # type: ignore[no-redef]
        model_config: ClassVar[dict[str, Any]] = {}

        def __init__(self, **data: Any) -> None:
            cls_ann = getattr(type(self), "__annotations__", {})
            if self.model_config.get("extra") == "forbid":
                unknown = set(data) - set(cls_ann)
                if unknown:
                    raise ValueError(f"Unexpected fields: {sorted(unknown)}")
            for fname in cls_ann:
                if fname in data:
                    val = data[fname]
                elif hasattr(type(self), fname):
                    val = getattr(type(self), fname)
                else:
                    raise ValueError(f"Missing required field: {fname}")
                if fname in ("cert_path", "key_path") and val is not None and not isinstance(val, Path):
                    val = _to_path(val)
                object.__setattr__(self, fname, val)
            for attr_val in type(self).__dict__.values():
                if callable(attr_val) and getattr(attr_val, "_is_after_validator", False):
                    attr_val(self)

        @classmethod
        def model_validate(cls, raw: Any) -> Any:
            if not isinstance(raw, dict):
                raise TypeError("Expected mapping for model_validate")
            return cls(**raw)


class AppConfig(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    host: str
    port: Annotated[int, Field(ge=1, le=65535)]
    tls: bool = False
    cert_path: PathFromStr | None = None     # was: Path | None = None
    key_path: PathFromStr | None = None      # was: Path | None = None

    @model_validator(mode="after")
    def _tls_requires_cert_and_key(self):
        # Stage 1b invariant: tls=True requires both paths
        if self.tls and (self.cert_path is None or self.key_path is None):
            raise ValueError("tls=True requires both cert_path and key_path")
        return self


class SafeBase(BaseModel):
    model_config = ConfigDict(
        strict=True,        # no string->int coercion; "1" stays "1"
        extra="forbid",     # unknown fields raise, never ignored or accepted
        frozen=True,        # post-construction mutation raises
    )
