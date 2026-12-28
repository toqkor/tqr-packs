"""CLI wrapper for the TQR Prompt Prism skill (uses tqr Gate-0 + decision_making door classification with stdlib fallback)."""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_PACK_SRC = Path(__file__).resolve().parents[3] / "src"
if _PACK_SRC.is_dir() and str(_PACK_SRC) not in sys.path:
    sys.path.insert(0, str(_PACK_SRC))

try:
    from tqr.protocols import gate0 as _gate0
except ImportError:
    _gate0 = None

try:
    from tqr_domain_decision_making.plugin import classify_door_reversibility as _classify_door
except ImportError:
    _classify_door = None

_ONE_WAY_CUES = re.compile(
    r"\b(?:drop\s+table|rm\s+-rf|git\s+push|force-push|delete\s+prod|publish|deploy\s+production|revoke)\b",
    re.IGNORECASE,
)
_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+|\n+")


@dataclass(frozen=True, slots=True)
class PromptPrismResult:
    """Structured prompt-harmonization result compatible with CLI and hook modes."""

    raw_prompt: str
    objective: str
    constraints: tuple[str, ...]
    door_type: str
    gate0_clean: bool
    hook_message: str
    diff_report: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "objective": self.objective,
            "constraints": list(self.constraints),
            "door_type": self.door_type,
            "gate0_clean": self.gate0_clean,
            "hook_message": self.hook_message,
            "diff_report": self.diff_report,
        }


def _bound_hook(text: str, max_chars: int = 8000) -> str:
    if _gate0 is not None:
        return str(_gate0.enforce_hook_budget(text, max_chars=max_chars))
    return text if len(text) <= max_chars else text[: max_chars - 16] + "\n...[truncated]"


def harmonize_prompt(raw_prompt: str) -> PromptPrismResult:
    """Decompose a raw prompt into explicit objective, constraints, and reversibility tier."""
    cleaned = " ".join((raw_prompt or "").strip().split())
    clauses = [c.strip() for c in _SENTENCE_RE.split((raw_prompt or "").strip()) if c.strip()]
    objective = clauses[0] if clauses else "(empty prompt)"
    constraints = tuple(
        c for c in clauses[1:] if any(k in c.lower() for k in ("must", "never", "only", "do not", "don't", "without", "limit", "strict"))
    ) or ("Preserve existing tests and repository boundaries.",)

    one_way = bool(_ONE_WAY_CUES.search(cleaned))
    if _classify_door is not None:
        door_info = _classify_door(
            objective[:160],
            reversible=not one_way,
            affects_external_state=one_way,
            blast_radius="external" if one_way else "local",
        )
        door_type = str(door_info.get("door_type", "ONE_WAY_DOOR" if one_way else "TWO_WAY_DOOR"))
    else:
        door_type = "ONE_WAY_DOOR" if one_way else "TWO_WAY_DOOR"

    gate0_clean = True
    if _gate0 is not None and raw_prompt:
        gate0_clean = len(_gate0.scan_text(raw_prompt)) == 0
    elif "\x00" in (raw_prompt or ""):
        gate0_clean = False

    constraint_lines = "\n".join(f"- {c}" for c in constraints)
    structured = (
        f"## Prompt Prism Harmonization\n"
        f"- **Objective:** {objective}\n"
        f"- **Reversibility Tier:** `{door_type}`\n"
        f"- **Gate-0 Clean:** `{gate0_clean}`\n"
        f"### Constraints\n{constraint_lines}"
    )
    hook_msg = _bound_hook(structured)
    diff_lines = list(
        difflib.unified_diff(
            (raw_prompt or "").splitlines(),
            hook_msg.splitlines(),
            fromfile="raw_prompt",
            tofile="harmonized_prompt",
            lineterm="",
        )
    )
    diff_report = "\n".join(diff_lines) if diff_lines else hook_msg
    return PromptPrismResult(
        raw_prompt=raw_prompt,
        objective=objective,
        constraints=constraints,
        door_type=door_type,
        gate0_clean=gate0_clean,
        hook_message=hook_msg,
        diff_report=diff_report,
    )


def evaluate_prompt_prism_hook(
    payload: dict[str, Any],
    *,
    state_path: Path | None = None,
) -> dict[str, Any]:
    """Evaluate a UserPromptSubmit hook payload with deduplication state."""
    conv_id = str(payload.get("conversationId", "default"))
    raw = str(payload.get("lastUserInput", ""))
    digest = hashlib.sha256(f"{conv_id}:{raw}".encode()).hexdigest()[:16]

    seen: list[str] = []
    if state_path is not None and state_path.is_file():
        try:
            loaded = json.loads(state_path.read_text(encoding="utf-8"))
            if isinstance(loaded, list):
                seen = [str(x) for x in loaded]
        except (OSError, json.JSONDecodeError):
            seen = []

    if digest in seen:
        return {"decision": "allow", "deduplicated": True, "additionalContext": ""}

    res = harmonize_prompt(raw)
    if state_path is not None:
        state_path.parent.mkdir(parents=True, exist_ok=True)
        state_path.write_text(json.dumps([*seen[-63:], digest]), encoding="utf-8")

    return {
        "decision": "allow" if res.gate0_clean else "block",
        "deduplicated": False,
        "door_type": res.door_type,
        "additionalContext": res.hook_message,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministically harmonize a raw prompt using TQR Prompt Prism."
    )
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--text", help="Raw prompt text.")
    source.add_argument("--file", type=Path, help="Path to file containing raw prompt.")
    source.add_argument("--stdin", action="store_true", help="Read raw prompt from stdin.")
    parser.add_argument(
        "--format",
        choices=("markdown", "diff", "json", "hook"),
        default="diff",
        help="Output format (default: diff).",
    )
    parser.add_argument(
        "--benchmark",
        type=int,
        default=1,
        help="Number of warm iterations to benchmark (default: 1).",
    )
    args = parser.parse_args(argv)

    if args.text is not None:
        raw_prompt = args.text
    elif args.file is not None:
        raw_prompt = args.file.read_text(encoding="utf-8")
    else:
        raw_prompt = sys.stdin.read()

    if args.format == "hook":
        payload = {"conversationId": "cli-preview", "lastUserInput": raw_prompt}
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_state = Path(tmp_dir) / "preview_seen.json"
            out = evaluate_prompt_prism_hook(payload, state_path=tmp_state)
        sys.stdout.write(json.dumps(out, ensure_ascii=True, indent=2) + "\n")
        return 0

    result = harmonize_prompt(raw_prompt)
    if args.benchmark > 1:
        timings: list[float] = []
        for _ in range(args.benchmark):
            t0 = time.perf_counter()
            result = harmonize_prompt(raw_prompt)
            timings.append((time.perf_counter() - t0) * 1000.0)
        avg_ms = sum(timings) / len(timings)
        min_ms = min(timings)
        max_ms = max(timings)
        sys.stderr.write(
            f"[benchmark] runs={args.benchmark} avg={avg_ms:.2f}ms min={min_ms:.2f}ms max={max_ms:.2f}ms\n"
        )

    if args.format == "markdown":
        sys.stdout.write(result.hook_message + "\n")
    elif args.format == "diff":
        sys.stdout.write(result.diff_report + "\n")
    else:
        sys.stdout.write(json.dumps(result.to_dict(), ensure_ascii=True, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
