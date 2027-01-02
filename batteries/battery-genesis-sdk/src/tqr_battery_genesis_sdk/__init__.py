"""Starter battery for HarnessPack v1 scaffolding previews and conformance pre-checks."""

from __future__ import annotations

from tqr_battery_genesis_sdk.plugin import (
    BATTERY_NAME,
    BATTERY_VERSION,
    FORBIDDEN_MODULE_PREFIXES,
    VALID_TIERS,
    GenesisSdkBatteryPlugin,
    check_manifest_conformance,
    scaffold_pack_preview,
)

__version__ = "2.6.0"

__all__ = [
    "BATTERY_NAME",
    "BATTERY_VERSION",
    "FORBIDDEN_MODULE_PREFIXES",
    "VALID_TIERS",
    "GenesisSdkBatteryPlugin",
    "__version__",
    "check_manifest_conformance",
    "scaffold_pack_preview",
]
