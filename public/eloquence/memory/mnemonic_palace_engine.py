"""Backward-compatible facade re-exporting v2.0 mnemonic_palace_engine APIs from ../scripts."""

from __future__ import annotations

import sys
from pathlib import Path

_PACK_ROOT = Path(__file__).resolve().parents[1]
if str(_PACK_ROOT) not in sys.path:
    sys.path.insert(0, str(_PACK_ROOT))

from scripts.mnemonic_palace_engine import (  # noqa: E402
    EBBINGHAUS_SCHEDULE,
    ENGINE_VERSION,
    FSRS_V5_DECAY,
    FSRS_V5_DEFAULT_WEIGHTS,
    FSRS_V5_FACTOR,
    MAJOR_MAP_EN,
    MAJOR_MAP_UK,
    FSRSState,
    ImageryAuditReport,
    MemoryPalacePlan,
    audit_imagery,
    build_aivazovsky_drill,
    build_memory_palace,
    compile_mindmap_to_palace,
    compile_palace_to_aaak,
    detect_palace_ghosting,
    encode_major_number,
    export_palace_to_mempalace_spec,
    fsrs_next_interval,
    fsrs_retrievability,
    fsrs_review,
    ingest_memory_pdf,
    main,
    query_locus_by_cue,
    validate_conceptual_transfer,
    verify_memory_resources,
    verify_piphilology,
)

__all__ = [
    "EBBINGHAUS_SCHEDULE",
    "ENGINE_VERSION",
    "FSRS_V5_DECAY",
    "FSRS_V5_DEFAULT_WEIGHTS",
    "FSRS_V5_FACTOR",
    "MAJOR_MAP_EN",
    "MAJOR_MAP_UK",
    "FSRSState",
    "ImageryAuditReport",
    "MemoryPalacePlan",
    "audit_imagery",
    "build_aivazovsky_drill",
    "build_memory_palace",
    "compile_mindmap_to_palace",
    "compile_palace_to_aaak",
    "detect_palace_ghosting",
    "encode_major_number",
    "export_palace_to_mempalace_spec",
    "fsrs_next_interval",
    "fsrs_retrievability",
    "fsrs_review",
    "ingest_memory_pdf",
    "main",
    "query_locus_by_cue",
    "validate_conceptual_transfer",
    "verify_memory_resources",
    "verify_piphilology",
]


if __name__ == "__main__":
    raise SystemExit(main())
