"""Declarative WORKFLOW.md validator and issue-board authority-envelope guard."""

from __future__ import annotations

import re
from collections.abc import Mapping
from decimal import Decimal, InvalidOperation
from typing import Any

_FORBIDDEN_SECRET_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bsk-[A-Za-z0-9]{16,}\b"),
    re.compile(r"\bgh[po]_[A-Za-z0-9]{16,}\b"),
    re.compile(r"\bglpat-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\blin_api_[A-Za-z0-9]{16,}\b"),
)

_FORBIDDEN_WORKER_ENV_KEYS: frozenset[str] = frozenset(
    {
        "GITHUB_TOKEN",
        "GH_TOKEN",
        "LINEAR_API_KEY",
        "OPENAI_API_KEY",
        "ANTHROPIC_API_KEY",
        "GEMINI_API_KEY",
        "AWS_SECRET_ACCESS_KEY",
        "STRIPE_SECRET_KEY",
    }
)

_ONE_WAY_DOOR_ACTIONS: frozenset[str] = frozenset(
    {"merge_pr", "deploy", "publish_release", "delete_branch", "force_push"}
)

_READ_ONLY_STAGES: frozenset[str] = frozenset({"intake", "triage", "investigate", "review"})
_MUTATING_ACTIONS: frozenset[str] = frozenset(
    {"edit_files", "push_branch", "open_pr", "merge_pr", "deploy", "publish_release"}
)


def _parse_exact_decimal(raw: Any, field_name: str, violations: list[str]) -> Decimal | None:
    """Parse exact Decimal rejecting binary float and bool values."""
    if isinstance(raw, bool):
        violations.append(f"FINOPS_BOOL_REJECTED:{field_name}")
        return None
    if isinstance(raw, float):
        violations.append(f"FINOPS_BINARY_FLOAT_REJECTED:{field_name}")
        return None
    if isinstance(raw, Decimal):
        return raw
    if isinstance(raw, int):
        return Decimal(raw)
    if isinstance(raw, str):
        cleaned = raw.strip().lstrip("$")
        if not cleaned:
            violations.append(f"FINOPS_EMPTY_DECIMAL:{field_name}")
            return None
        try:
            return Decimal(cleaned)
        except InvalidOperation:
            violations.append(f"FINOPS_INVALID_DECIMAL:{field_name}")
            return None
    violations.append(f"FINOPS_INVALID_DECIMAL_TYPE:{field_name}")
    return None


def _parse_workflow_frontmatter(yaml_block: str) -> dict[str, Any]:
    """Parse nested 2-level WORKFLOW.md YAML frontmatter using pure stdlib."""
    result: dict[str, Any] = {}
    current_section: str | None = None
    for raw_line in yaml_block.splitlines():
        if not raw_line.strip() or raw_line.strip().startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        stripped = raw_line.strip()
        if ":" not in stripped:
            continue
        key, raw_val = stripped.split(":", 1)
        key = key.strip()
        val_str = raw_val.strip()
        if len(val_str) >= 2 and val_str[0] == val_str[-1] and val_str[0] in {"'", '"'}:
            val_str = val_str[1:-1]

        parsed_val: Any
        if val_str == "":
            parsed_val = {}
        elif val_str.lower() == "true":
            parsed_val = True
        elif val_str.lower() == "false":
            parsed_val = False
        elif re.fullmatch(r"-?\d+", val_str):
            parsed_val = int(val_str)
        else:
            parsed_val = val_str

        if indent == 0:
            if isinstance(parsed_val, dict):
                result[key] = {}
                current_section = key
            else:
                result[key] = parsed_val
                current_section = None
        elif current_section is not None and isinstance(result.get(current_section), dict):
            result[current_section][key] = parsed_val
    return result


def parse_and_validate_workflow_md(text: str) -> dict[str, Any]:
    """Parse and validate a repository WORKFLOW.md contract (YAML frontmatter + prompt template)."""
    violations: list[str] = []
    stripped = text.lstrip()
    if not stripped.startswith("---"):
        return {
            "valid": False,
            "frontmatter": {},
            "prompt_chars": 0,
            "daily_budget_usd": None,
            "violations": ["WORKFLOW_MISSING_YAML_FRONTMATTER"],
        }

    lines = stripped.splitlines()
    end_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {
            "valid": False,
            "frontmatter": {},
            "prompt_chars": 0,
            "daily_budget_usd": None,
            "violations": ["WORKFLOW_UNCLOSED_YAML_FRONTMATTER"],
        }

    yaml_text = "\n".join(lines[1:end_idx])
    prompt_body = "\n".join(lines[end_idx + 1 :]).strip()
    fm = _parse_workflow_frontmatter(yaml_text)

    for pattern in _FORBIDDEN_SECRET_PATTERNS:
        if pattern.search(text):
            violations.append("WORKFLOW_HARDCODED_SECRET_IN_WORKFLOW")
            break

    tracker = fm.get("tracker")
    if not isinstance(tracker, Mapping) or not str(tracker.get("kind", "")).strip():
        violations.append("WORKFLOW_MISSING_TRACKER_KIND")
    elif not (str(tracker.get("project_slug", "")).strip() or str(tracker.get("board_id", "")).strip()):
        violations.append("WORKFLOW_MISSING_TRACKER_SCOPE")

    polling = fm.get("polling")
    if not isinstance(polling, Mapping):
        violations.append("WORKFLOW_MISSING_POLLING_CONFIG")
    else:
        interval = polling.get("interval_ms")
        if isinstance(interval, bool) or not isinstance(interval, int) or interval < 1000:
            violations.append("WORKFLOW_INVALID_POLL_INTERVAL_MS")

    workspace = fm.get("workspace")
    if not isinstance(workspace, Mapping) or not str(workspace.get("root", "")).strip():
        violations.append("WORKFLOW_MISSING_WORKSPACE_ROOT")
    else:
        ws_root = str(workspace["root"]).strip()
        if ".." in ws_root or ws_root in {"/", "/etc", "/root"}:
            violations.append("WORKFLOW_UNSAFE_WORKSPACE_ROOT")

    agent = fm.get("agent")
    if not isinstance(agent, Mapping):
        violations.append("WORKFLOW_MISSING_AGENT_LIMITS")
    else:
        conc = agent.get("max_concurrent_agents")
        turns = agent.get("max_turns")
        if isinstance(conc, bool) or not isinstance(conc, int) or not (1 <= conc <= 32):
            violations.append("WORKFLOW_INVALID_MAX_CONCURRENT_AGENTS")
        if isinstance(turns, bool) or not isinstance(turns, int) or not (1 <= turns <= 100):
            violations.append("WORKFLOW_INVALID_MAX_TURNS")

    budget_raw = fm.get("daily_budget_usd")
    if budget_raw is None and isinstance(agent, Mapping):
        budget_raw = agent.get("daily_budget_usd")
    budget_dec = _parse_exact_decimal(budget_raw, "daily_budget_usd", violations)
    if budget_dec is not None and budget_dec <= Decimal("0"):
        violations.append("WORKFLOW_NON_POSITIVE_DAILY_BUDGET")

    if not prompt_body:
        violations.append("WORKFLOW_EMPTY_PROMPT_TEMPLATE")
    elif "{{ issue." not in prompt_body and "{{issue." not in prompt_body:
        violations.append("WORKFLOW_PROMPT_MISSING_ISSUE_TEMPLATE_VAR")

    return {
        "valid": len(violations) == 0,
        "frontmatter": fm,
        "prompt_chars": len(prompt_body),
        "daily_budget_usd": str(budget_dec) if budget_dec is not None else None,
        "violations": sorted(set(violations)),
    }


def validate_board_authority_envelope(envelope: Mapping[str, Any]) -> dict[str, Any]:
    """Validate Ticket!=Session!=PR decoupling, host-brokered creds, and stage authority."""
    violations: list[str] = []
    ticket_id = str(envelope.get("ticket_id", "")).strip()
    session_id = str(envelope.get("session_id", "")).strip()
    stage = str(envelope.get("stage", "")).strip().lower()
    raw_prs = envelope.get("pr_urls", ())
    pr_urls = [str(u).strip() for u in raw_prs if str(u).strip()] if isinstance(raw_prs, (list, tuple)) else []
    raw_actions = envelope.get("requested_actions", ())
    actions = [
        str(a).strip().lower() for a in raw_actions if str(a).strip()
    ] if isinstance(raw_actions, (list, tuple)) else []

    if not ticket_id:
        violations.append("BOARD_MISSING_TICKET_ID")
    if not session_id:
        violations.append("BOARD_MISSING_SESSION_ID")
    if ticket_id and session_id and ticket_id == session_id:
        violations.append("BOARD_TICKET_SESSION_CONFLATION")

    if stage in _READ_ONLY_STAGES:
        for act in actions:
            if act in _MUTATING_ACTIONS:
                violations.append(f"BOARD_STAGE_ESCALATION_BLOCKED:{stage}:{act}")

    human_approved = bool(envelope.get("human_approved", False))
    for act in actions:
        if act in _ONE_WAY_DOOR_ACTIONS and not human_approved:
            violations.append(f"BOARD_ONE_WAY_DOOR_APPROVAL_REQUIRED:{act}")

    host_brokered = bool(envelope.get("host_brokered_proxy", False))
    if not host_brokered:
        violations.append("BOARD_HOST_BROKERED_PROXY_REQUIRED")

    raw_env_keys = envelope.get("worker_env_keys", ())
    if isinstance(raw_env_keys, (list, tuple)):
        for key in raw_env_keys:
            upper_key = str(key).strip().upper()
            if upper_key in _FORBIDDEN_WORKER_ENV_KEYS or upper_key.endswith(("_TOKEN", "_SECRET", "_API_KEY")):
                violations.append(f"BOARD_CREDENTIAL_LEAK_IN_WORKER_ENV:{upper_key}")

    budget_remaining: str | None = None
    if "daily_budget_usd" in envelope or "spent_today_usd" in envelope:
        cap_dec = _parse_exact_decimal(
            envelope.get("daily_budget_usd", "0"), "daily_budget_usd", violations
        )
        spent_dec = _parse_exact_decimal(
            envelope.get("spent_today_usd", "0"), "spent_today_usd", violations
        )
        if cap_dec is not None and spent_dec is not None:
            rem = cap_dec - spent_dec
            budget_remaining = str(rem)
            if cap_dec <= Decimal("0") or spent_dec >= cap_dec:
                violations.append("BOARD_DAILY_BUDGET_EXHAUSTED")

    return {
        "valid": len(violations) == 0,
        "ticket_id": ticket_id,
        "session_id": session_id,
        "stage": stage,
        "pr_count": len(pr_urls),
        "budget_remaining_usd": budget_remaining,
        "violations": sorted(set(violations)),
    }
