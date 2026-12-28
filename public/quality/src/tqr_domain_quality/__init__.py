"""Public harness-pack/v1 domain pack for deterministic quality engineering."""

from __future__ import annotations

from tqr_domain_quality.plugin import (
    PACK_NAME,
    PACK_PROTOCOL,
    PACK_VERSION,
    QualityPackPlugin,
    StandardEditionGuard,
    check_standard_edition,
    compute_coq_paf,
    compute_flow_metrics,
    compute_fmea_ap,
    compute_msa,
    compute_spc,
    compute_spc_with_bridge,
    create_plugin,
    probe_quality_bridge,
    query_quality_vault,
)

__all__ = [
    "PACK_NAME",
    "PACK_PROTOCOL",
    "PACK_VERSION",
    "QualityPackPlugin",
    "StandardEditionGuard",
    "check_standard_edition",
    "compute_coq_paf",
    "compute_flow_metrics",
    "compute_fmea_ap",
    "compute_msa",
    "compute_spc",
    "compute_spc_with_bridge",
    "create_plugin",
    "probe_quality_bridge",
    "query_quality_vault",
]
