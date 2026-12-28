"""Parallel tripwire guardrails, edge-supervisor handoffs, adversarial review, and isolation tiers."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

WORKSPACE_ISOLATION_TIERS: tuple[str, ...] = (
    "tier_0_shared_readonly",
    "tier_1_git_worktree",
    "tier_2_container_sandbox",
    "tier_3_microvm_ephemeral",
)


def evaluate_parallel_tripwire_guardrails(
    guardrails: Sequence[Mapping[str, Any]],
    *,
    fail_fast: bool = True,
) -> dict[str, Any]:
    """Evaluate parallel input/output tripwire guardrails with instant primary cancellation."""
    if not guardrails:
        return {
            "passed": True,
            "cancel_primary_task": False,
            "triggered_guardrails": [],
            "parallel_latency_ms": 0.0,
            "sequential_latency_ms": 0.0,
            "latency_saved_ms": 0.0,
            "results": [],
        }

    triggered: list[dict[str, Any]] = []
    results: list[dict[str, Any]] = []
    latencies: list[float] = []

    for idx, item in enumerate(guardrails):
        name = str(item.get("name") or f"guardrail-{idx}").strip()
        tripped = bool(item.get("tripwire_triggered", False))
        latency = max(0.0, float(item.get("latency_ms", 0.0)))
        reason = str(item.get("reason", "")).strip()
        latencies.append(latency)
        rec = {
            "name": name,
            "tripwire_triggered": tripped,
            "latency_ms": round(latency, 2),
            "reason": reason,
        }
        results.append(rec)
        if tripped:
            triggered.append(rec)

    seq_ms = round(sum(latencies), 2)
    par_ms = round(max(latencies), 2) if latencies else 0.0
    cancel_primary = bool(triggered) and bool(fail_fast)
    return {
        "passed": len(triggered) == 0,
        "cancel_primary_task": cancel_primary,
        "triggered_guardrails": [t["name"] for t in triggered],
        "parallel_latency_ms": par_ms,
        "sequential_latency_ms": seq_ms,
        "latency_saved_ms": round(max(0.0, seq_ms - par_ms), 2),
        "results": results,
    }


def plan_edge_supervisor_handoff(turn: Mapping[str, Any]) -> dict[str, Any]:
    """Decide low-latency edge direct response versus supervisor escalation packet."""
    requires_tool = bool(turn.get("requires_tool_call", False))
    requires_policy = bool(turn.get("requires_policy_lookup", False))
    high_stakes = bool(turn.get("high_stakes_action", False))
    complexity = str(turn.get("domain_complexity", "low")).strip().lower()
    confidence = float(turn.get("edge_confidence", 1.0))
    threshold = float(turn.get("confidence_threshold", 0.75))

    triggers: list[str] = []
    if requires_tool:
        triggers.append("tool_call_required")
    if requires_policy:
        triggers.append("policy_lookup_required")
    if high_stakes:
        triggers.append("high_stakes_action")
    if complexity == "high":
        triggers.append("high_domain_complexity")
    if confidence < threshold:
        triggers.append("low_edge_confidence")

    escalate = len(triggers) > 0
    return {
        "route": "supervisor_escalation" if escalate else "edge_direct",
        "escalate_to_supervisor": escalate,
        "triggers": triggers,
        "edge_filler_required": escalate,
        "supervisor_packet": (
            {
                "supervisor_tier": str(turn.get("supervisor_tier", "high_reasoning")),
                "allowed_tools": [
                    str(t)
                    for t in (turn.get("allowed_tools") or ())
                    if str(t).strip()
                ],
                "context_summary_budget_tokens": int(
                    turn.get("context_summary_budget_tokens", 1200)
                ),
                "preserve_edge_voice_persona": True,
            }
            if escalate
            else None
        ),
    }


def build_adversarial_review_and_rescue(task: Mapping[str, Any]) -> dict[str, Any]:
    """Build a bounded cross-model adversarial review or isolated rescue dispatch envelope."""
    mode = str(task.get("mode", "adversarial_review")).strip().lower()
    author_id = str(task.get("author_id", "")).strip()
    reviewer_id = str(task.get("reviewer_id", "")).strip()
    author_model = str(task.get("author_model", "")).strip()
    reviewer_model = str(task.get("reviewer_model", "")).strip()
    background = bool(task.get("background", True))
    violations: list[str] = []

    if mode not in {"adversarial_review", "rescue"}:
        violations.append(f"UNSUPPORTED_DISPATCH_MODE:{mode}")
    if not author_id or not reviewer_id:
        violations.append("MISSING_AUTHOR_OR_REVIEWER_ID")
    elif author_id.casefold() == reviewer_id.casefold():
        violations.append("SELF_ADVERSARIAL_REVIEW_FORBIDDEN")

    cross_model_diversity = bool(
        author_model and reviewer_model and author_model.casefold() != reviewer_model.casefold()
    )
    if author_model and reviewer_model and not cross_model_diversity:
        violations.append("SAME_MODEL_ADVERSARIAL_REVIEW_WARNING")

    write_scope = [
        str(p).strip() for p in (task.get("write_scope") or ()) if str(p).strip()
    ]
    if mode == "adversarial_review" and write_scope:
        violations.append("ADVERSARIAL_REVIEW_MUST_BE_READ_ONLY")
    if mode == "rescue":
        if not str(task.get("failure_transcript", "")).strip():
            violations.append("RESCUE_MISSING_FAILURE_TRANSCRIPT")
        if not write_scope:
            violations.append("RESCUE_MISSING_BOUNDED_WRITE_SCOPE")

    return {
        "valid": not any(not v.endswith("_WARNING") for v in violations),
        "mode": mode,
        "read_only": mode == "adversarial_review",
        "background": background,
        "cross_model_diversity": cross_model_diversity,
        "write_scope": [] if mode == "adversarial_review" else write_scope,
        "violations": violations,
    }


def classify_workspace_isolation_tier(workload: Mapping[str, Any]) -> dict[str, Any]:
    """Classify the minimum required workspace isolation tier for an agent workload."""
    mutates_files = bool(workload.get("mutates_files", False))
    runs_untrusted_code = bool(workload.get("runs_untrusted_code", False))
    needs_network = bool(workload.get("needs_network", False))
    parallel_writers = int(workload.get("parallel_writers", 1))
    handles_secrets = bool(workload.get("handles_secrets", False))
    requested_tier = str(workload.get("requested_tier", "")).strip()

    reasons: list[str] = []
    if runs_untrusted_code and (needs_network or handles_secrets):
        required_tier = "tier_3_microvm_ephemeral"
        reasons.append("Untrusted execution with network or secrets requires ephemeral microVM isolation.")
    elif runs_untrusted_code or (mutates_files and needs_network):
        required_tier = "tier_2_container_sandbox"
        reasons.append("Untrusted code or mutating networked builds require container sandbox isolation.")
    elif mutates_files or parallel_writers > 1:
        required_tier = "tier_1_git_worktree"
        reasons.append("Mutating or parallel write workloads require isolated git worktrees.")
    else:
        required_tier = "tier_0_shared_readonly"
        reasons.append("Read-only reconnaissance without network or untrusted execution fits shared read-only tier.")

    tier_rank = {tier: idx for idx, tier in enumerate(WORKSPACE_ISOLATION_TIERS)}
    compliant = True
    if requested_tier:
        if requested_tier not in tier_rank:
            compliant = False
            reasons.append(f"Unknown requested_tier {requested_tier!r}.")
        elif tier_rank[requested_tier] < tier_rank[required_tier]:
            compliant = False
            reasons.append(
                f"Requested {requested_tier} is weaker than required minimum {required_tier}."
            )

    return {
        "required_tier": required_tier,
        "requested_tier": requested_tier or required_tier,
        "compliant": compliant,
        "reasons": reasons,
    }
