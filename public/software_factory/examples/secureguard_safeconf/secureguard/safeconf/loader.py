from __future__ import annotations

import json
import logging
import tomllib
from pathlib import Path
from typing import Any

from secureguard.safeconf.errors import (
    ConfigParserError,
    ConfigValidationError,
)
from secureguard.safeconf.model import AppConfig

try:
    import structlog
except ImportError:  # pure-stdlib fallback when structlog is not installed
    class _StdlibStructLogger:
        def __init__(self, name: str) -> None:
            self._logger = logging.getLogger(name)

        def info(self, event: str, **kw: Any) -> None:
            self._logger.info("%s %s", event, kw)

        def warning(self, event: str, **kw: Any) -> None:
            self._logger.warning("%s %s", event, kw)

    class _StructlogShim:
        @staticmethod
        def get_logger(name: str = "safeconf") -> _StdlibStructLogger:
            return _StdlibStructLogger(name)

    structlog = _StructlogShim()  # type: ignore[assignment]

log = structlog.get_logger("safeconf")

def _parse(path: Path) -> dict:
    suffix = path.suffix.lower()
    if suffix == ".toml":
        with path.open("rb") as f:
            return tomllib.load(f)

    if suffix == ".json":
        with path.open("rb") as f:
            return json.load(f)

    if suffix in (".yaml", ".yml"):
        try:
            import yaml
        except ImportError as e:
            raise ConfigParserError("PyYAML or ruamel.yaml for .yaml/.yml") from e

        with path.open("rb") as f:
            return yaml.safe_load(f) or {}

def load(path: str | Path) -> AppConfig:
    p = Path(path)
    try:
        raw = _parse(p)
    except (OSError, ValueError, ConfigParserError) as e:
        log.warning("config_load_failed", path=str(p), stage="parse", error=type(e).__name__)
        raise ConfigParserError(str(e)) from e

    try:
        cfg = AppConfig.model_validate(raw)
    except Exception as e:
        log.warning("config_load_failed", path=str(p), stage="validate", error=type(e).__name__)
        raise ConfigValidationError(str(e)) from e

    log.info("config_loaded", path=str(p), kind=p.suffix.lower())
    return cfg
