"""Starter battery for Diataxis classification, ADR rubrics, and ASD-STE100 prose linting."""

from __future__ import annotations

from tqr_battery_doc_publishing.plugin import (
    BATTERY_NAME,
    BATTERY_VERSION,
    DIATAXIS_REGISTERS,
    WORKFLOW_ID,
    DocPublishingBatteryPlugin,
    check_adr_rubric,
    classify_diataxis_register,
    evaluate_doc_publication,
    lint_technical_prose,
)

__version__ = "2.6.0"

__all__ = [
    "BATTERY_NAME",
    "BATTERY_VERSION",
    "DIATAXIS_REGISTERS",
    "WORKFLOW_ID",
    "DocPublishingBatteryPlugin",
    "__version__",
    "check_adr_rubric",
    "classify_diataxis_register",
    "evaluate_doc_publication",
    "lint_technical_prose",
]
