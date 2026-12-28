"""Quickstart demo for the artifacts public domain pack (zero host mutations)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PACK_SRC = Path(__file__).resolve().parents[1] / "src"
if str(PACK_SRC) not in sys.path:
    sys.path.insert(0, str(PACK_SRC))

from tqr_domain_artifacts.plugin import (  # noqa: E402
    ArtifactsPackPlugin,
    build_artifact_ledger,
    validate_artifact_bundle,
    verify_ledger_integrity,
)

SAMPLE_BUNDLE: dict[str, str] = {
    "spec.md": (
        "---\n"
        "type: Specification\n"
        "title: Sample Feature Spec\n"
        "status: stable\n"
        'generated: { by: "agent:spec-author", at: "2026-12-24T15:00:00Z" }\n'
        'verified: [{ by: "agent:independent-verifier", at: "2026-12-24T15:10:00Z" }]\n'
        'stale_after: "2027-06-24"\n'
        "---\n\n"
        "# Sample Feature Spec\n\n"
        "The system validates incoming bundle checksums before release.\n"
    ),
    "plan.md": (
        "---\n"
        "type: Plan\n"
        "title: Sample Implementation Plan\n"
        "status: stable\n"
        'generated: { by: "agent:spec-author", at: "2026-12-24T15:02:00Z" }\n'
        "verified: []\n"
        "---\n\n"
        "# Sample Implementation Plan\n\n"
        "Build deterministic pure-stdlib validators and Merkle indexing.\n"
    ),
    "tasks.md": (
        "---\n"
        "type: Tasks\n"
        "title: Sample Execution Checklist\n"
        "status: review\n"
        'generated: { by: "agent:spec-author", at: "2026-12-24T15:05:00Z" }\n'
        "verified: []\n"
        "---\n\n"
        "# Sample Execution Checklist\n\n"
        "- Index all artifact files into a SHA-256 ledger.\n"
        "- Verify Merkle root stability before handoff.\n"
    ),
}


def main() -> int:
    """Validate an in-memory SDD bundle and verify its SHA-256 ledger integrity."""
    report = validate_artifact_bundle(SAMPLE_BUNDLE)
    assert report.valid is True, f"Bundle failed validation: {report.errors}"

    ledger = build_artifact_ledger(SAMPLE_BUNDLE)
    integrity = verify_ledger_integrity(ledger, SAMPLE_BUNDLE)
    assert integrity["valid"] is True

    plugin = ArtifactsPackPlugin()
    mcp_tool = plugin.register_mcp_tools()[0]
    mcp_result = mcp_tool["handler"]({"documents": SAMPLE_BUNDLE})
    assert mcp_result["valid"] is True
    assert mcp_result["merkle_root"] == report.merkle_root

    print(
        json.dumps(
            {
                "pack": "artifacts",
                "valid": report.valid,
                "artifact_count": report.artifact_count,
                "merkle_root": report.merkle_root,
                "stages_present": list(report.stages_present),
                "integrity_valid": integrity["valid"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
