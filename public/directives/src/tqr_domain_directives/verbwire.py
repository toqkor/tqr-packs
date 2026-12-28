"""VerbWire typed stdio directive wrapper and content-addressed SPILL/SLICE store.

Compresses verbose subprocess stdout/stderr streams into 1-2 typed uppercase
``@@TOKEN key=val`` control frames at execution time while persisting the raw
stream atomically in a SHA-256 content-addressed store (CAS) for lossless
on-demand line slicing. Pure Python standard library, fail-closed, zero shell.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import tempfile
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from tqr_domain_directives.phrasebook import (
    encode_frame,
    estimate_bpe_tokens,
    slice_spilled_output,
    spill_output_to_frame,
)

ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
SHA256_PREFIX_RE = re.compile(r"^[0-9a-f]{8,64}$")
CONTROL_CHAR_RE = re.compile(r"[\x00-\x1f\x7f]")

_FORBIDDEN_EXECUTABLES: frozenset[str] = frozenset({"eval", "exec"})
_SHELL_EXECUTABLES: frozenset[str] = frozenset({"sh", "bash", "zsh", "dash", "fish", "cmd", "powershell", "pwsh"})
_PYTEST_SUMMARY_RE = re.compile(r"(\d+)\s+passed", re.IGNORECASE)
_PYTEST_FAIL_RE = re.compile(r"(\d+)\s+failed", re.IGNORECASE)
_RUFF_FOUND_RE = re.compile(r"Found\s+(\d+)\s+error", re.IGNORECASE)
_MYPY_FOUND_RE = re.compile(r"Found\s+(\d+)\s+error", re.IGNORECASE)


def _canonical_sha256(payload: Mapping[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def strip_ansi(text: str) -> str:
    """Remove ANSI CSI terminal escape sequences deterministically."""
    return ANSI_ESCAPE_RE.sub("", text)


def screen_verbwire_argv(argv: Sequence[str]) -> tuple[bool, str]:
    """Fail-closed Gate-0 validation of an explicit subprocess argument vector."""
    if not argv:
        return False, "EMPTY_ARGV"
    items = [str(part) for part in argv]
    if not items[0].strip():
        return False, "EMPTY_EXECUTABLE"
    for part in items:
        if CONTROL_CHAR_RE.search(part):
            return False, "CONTROL_BYTE_IN_ARGV"

    exe_name = Path(items[0]).name.lower()
    if exe_name in _FORBIDDEN_EXECUTABLES:
        return False, "FORBIDDEN_EVAL_EXECUTABLE"
    if exe_name in _SHELL_EXECUTABLES and any(flag in ("-c", "-lc", "/c", "-Command") for flag in items[1:]):
        return False, "SHELL_C_INJECTION_BLOCKED"
    if exe_name == "rm" and any(a in ("-rf", "-fr") for a in items[1:]) and "/" in items[1:]:
        return False, "DESTRUCTIVE_RM_ROOT_BLOCKED"
    return True, "ALLOW"


@dataclass(frozen=True, slots=True)
class VerbWireExecutionResult:
    """Typed result of wrapping one subprocess execution with VerbWire."""

    ok: bool
    blocked: bool
    exit_code: int
    elapsed_ms: int
    verdict_token: str
    frames: tuple[str, ...]
    wire_text: str
    spilled: bool
    sha256: str
    total_lines: int
    total_chars: int
    raw_tokens_est: int
    wire_tokens_est: int
    savings_pct: float
    inline_preview: str
    receipt_sha256: str
    reason: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Serialize into a JSON-safe dictionary."""
        return {
            "ok": self.ok,
            "blocked": self.blocked,
            "exit_code": self.exit_code,
            "elapsed_ms": self.elapsed_ms,
            "verdict_token": self.verdict_token,
            "frames": list(self.frames),
            "wire_text": self.wire_text,
            "spilled": self.spilled,
            "sha256": self.sha256,
            "total_lines": self.total_lines,
            "total_chars": self.total_chars,
            "raw_tokens_est": self.raw_tokens_est,
            "wire_tokens_est": self.wire_tokens_est,
            "savings_pct": self.savings_pct,
            "inline_preview": self.inline_preview,
            "receipt_sha256": self.receipt_sha256,
            "reason": self.reason,
        }


class VerbWireCasStore:
    """Content-addressed SHA-256 SPILL/SLICE store (memory or atomic disk directory)."""

    def __init__(self, root_dir: Path | str | None = None) -> None:
        self._root_dir: Path | None = Path(root_dir).resolve() if root_dir is not None else None
        self._blobs: dict[str, str] = {}
        self._meta: dict[str, dict[str, Any]] = {}
        if self._root_dir is not None:
            self._root_dir.mkdir(parents=True, exist_ok=True)

    def _atomic_write(self, path: Path, text: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix=".vw-", dir=str(path.parent))
        tmp_path = Path(tmp_name)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(text)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(tmp_path, path)
        except Exception:
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
            raise

    def spill(
        self,
        content: str,
        *,
        verdict_token: str = "OK",
        target: str = "stdio",
        exit_code: int = 0,
        duration_ms: int = 0,
        max_inline_lines: int = 12,
    ) -> dict[str, Any]:
        """Store raw stream losslessly by SHA-256 and emit compact @@SPILL frame."""
        cleaned = strip_ansi(content)
        framed = spill_output_to_frame(
            cleaned,
            verdict_token=verdict_token,
            target=target,
            exit_code=exit_code,
            duration_ms=duration_ms,
        )
        full_sha = str(framed["sha256"])
        short_sha = str(framed["short_sha256"])
        self._blobs[full_sha] = cleaned
        self._blobs[short_sha] = cleaned
        meta = {
            "sha256": full_sha,
            "short_sha256": short_sha,
            "target": target,
            "verdict_token": verdict_token,
            "exit_code": int(exit_code),
            "duration_ms": int(duration_ms),
            "lines": int(framed["lines"]),
            "chars": int(framed["chars"]),
            "spilled": int(framed["lines"]) > max_inline_lines,
        }
        self._meta[full_sha] = meta
        self._meta[short_sha] = meta
        if self._root_dir is not None:
            self._atomic_write(self._root_dir / f"{short_sha}.log", cleaned)
            self._atomic_write(
                self._root_dir / f"{short_sha}.meta.json",
                json.dumps(meta, indent=2, sort_keys=True, ensure_ascii=True) + "\n",
            )
        return {
            **framed,
            "spilled": meta["spilled"],
            "persisted": self._root_dir is not None,
        }

    def _resolve_blob(self, sha256_prefix: str) -> tuple[str, str] | None:
        key = sha256_prefix.strip().lower()
        if not SHA256_PREFIX_RE.match(key):
            raise ValueError(f"Invalid SHA-256 prefix: {sha256_prefix!r}")
        if key in self._blobs:
            return key[:12], self._blobs[key]
        for stored_key, blob in self._blobs.items():
            if stored_key.startswith(key):
                return stored_key[:12], blob
        if self._root_dir is not None:
            direct = self._root_dir / f"{key[:12]}.log"
            if direct.is_file():
                return key[:12], direct.read_text(encoding="utf-8")
            for candidate in sorted(self._root_dir.glob("*.log")):
                if candidate.stem.startswith(key):
                    return candidate.stem, candidate.read_text(encoding="utf-8")
        return None

    def slice(
        self,
        sha256_prefix: str,
        *,
        start: int = 1,
        end: int = 40,
    ) -> dict[str, Any]:
        """Retrieve an exact 1-indexed lossless line window with @@CHUNK framing."""
        resolved = self._resolve_blob(sha256_prefix)
        if resolved is None:
            missing_frame = encode_frame("MISSING", {"target": sha256_prefix[:12]})
            return {
                "found": False,
                "sha256": sha256_prefix[:12],
                "frame": missing_frame,
                "content": "",
            }
        short_sha, raw_text = resolved
        sliced = slice_spilled_output(raw_text, start_line=start, end_line=end)
        return {
            "found": True,
            "sha256": short_sha,
            **sliced,
        }

    def status(self) -> dict[str, Any]:
        """Return bounded CAS store inventory statistics."""
        disk_count = 0
        if self._root_dir is not None and self._root_dir.is_dir():
            disk_count = len(list(self._root_dir.glob("*.log")))
        unique_mem = len({k[:12] for k in self._blobs})
        return {
            "ok": True,
            "persistent": self._root_dir is not None,
            "memory_blobs": unique_mem,
            "disk_blobs": disk_count,
        }


def summarize_tool_output(
    argv: Sequence[str],
    returncode: int,
    stdout: str,
    stderr: str,
    elapsed_ms: int,
) -> tuple[str, dict[str, Any]]:
    """Map raw CLI exit code and output into a canonical verdict token and typed slots."""
    exe = Path(argv[0]).name.lower() if argv else "cmd"
    combined = strip_ansi(f"{stdout}\n{stderr}").strip()
    ms = max(0, int(elapsed_ms))

    if exe in ("pytest", "py.test") or ("pytest" in argv[:3]):
        if returncode == 0:
            m_pass = _PYTEST_SUMMARY_RE.search(combined)
            params: dict[str, Any] = {"target": "pytest", "ms": ms}
            if m_pass:
                params["count"] = int(m_pass.group(1))
            return "PASS", params
        m_fail = _PYTEST_FAIL_RE.search(combined)
        params = {"target": "pytest", "rc": returncode, "ms": ms}
        if m_fail:
            params["count"] = int(m_fail.group(1))
        return "FAIL", params

    if exe == "ruff":
        if returncode == 0:
            return "PASS", {"target": "ruff", "count": 0, "ms": ms}
        m_err = _RUFF_FOUND_RE.search(combined)
        params = {"target": "ruff", "rc": returncode, "ms": ms}
        if m_err:
            params["count"] = int(m_err.group(1))
        return "FAIL", params

    if exe == "mypy":
        if returncode == 0:
            return "PASS", {"target": "mypy", "count": 0, "ms": ms}
        m_err = _MYPY_FOUND_RE.search(combined)
        params = {"target": "mypy", "rc": returncode, "ms": ms}
        if m_err:
            params["count"] = int(m_err.group(1))
        return "FAIL", params

    safe_target = re.sub(r"[^A-Za-z0-9._/-]+", "_", exe)[:48] or "cmd"
    if returncode == 0:
        return "PASS", {"target": safe_target, "ms": ms}
    if returncode == 124:
        return "TIMEOUT", {"target": safe_target, "ms": ms}
    return "FAIL", {"target": safe_target, "rc": returncode, "ms": ms}


def run_verbwire_command(
    argv: Sequence[str],
    *,
    cas_store: VerbWireCasStore | None = None,
    cwd: Path | str | None = None,
    timeout_sec: float = 30.0,
    max_inline_lines: int = 12,
) -> VerbWireExecutionResult:
    """Execute one explicit subprocess with shell=False and emit typed VerbWire frames."""
    allowed, reason = screen_verbwire_argv(argv)
    if not allowed:
        block_frame = encode_frame("BLOCK", {"target": "argv", "reason": reason})
        receipt = _canonical_sha256({"blocked": True, "reason": reason, "frame": block_frame})
        return VerbWireExecutionResult(
            ok=False,
            blocked=True,
            exit_code=126,
            elapsed_ms=0,
            verdict_token="BLOCK",
            frames=(block_frame,),
            wire_text=block_frame,
            spilled=False,
            sha256="",
            total_lines=0,
            total_chars=0,
            raw_tokens_est=0,
            wire_tokens_est=estimate_bpe_tokens(block_frame),
            savings_pct=0.0,
            inline_preview="",
            receipt_sha256=receipt,
            reason=reason,
        )

    store = cas_store if cas_store is not None else VerbWireCasStore()
    started = time.monotonic()
    cmd_list = [str(item) for item in argv]
    try:
        proc = subprocess.run(
            cmd_list,
            cwd=str(cwd) if cwd is not None else None,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=max(0.5, float(timeout_sec)),
            shell=False,
            check=False,
        )
        rc = int(proc.returncode)
        stdout = proc.stdout or ""
        stderr = proc.stderr or ""
    except subprocess.TimeoutExpired as exc:
        rc = 124
        stdout = str(exc.stdout or "")
        stderr = str(exc.stderr or "Command timed out")
    except OSError as exc:
        elapsed_ms = int((time.monotonic() - started) * 1000)
        err_frame = encode_frame("IO_ERR", {"target": Path(cmd_list[0]).name, "reason": type(exc).__name__})
        receipt = _canonical_sha256({"io_err": type(exc).__name__, "frame": err_frame})
        return VerbWireExecutionResult(
            ok=False,
            blocked=False,
            exit_code=127,
            elapsed_ms=elapsed_ms,
            verdict_token="IO_ERR",
            frames=(err_frame,),
            wire_text=err_frame,
            spilled=False,
            sha256="",
            total_lines=0,
            total_chars=0,
            raw_tokens_est=0,
            wire_tokens_est=estimate_bpe_tokens(err_frame),
            savings_pct=0.0,
            inline_preview="",
            receipt_sha256=receipt,
            reason=str(exc),
        )

    elapsed_ms = int((time.monotonic() - started) * 1000)
    combined = strip_ansi(stdout + ("\n" + stderr if stderr else "")).strip("\n")
    verdict_token, verdict_params = summarize_tool_output(cmd_list, rc, stdout, stderr, elapsed_ms)
    primary_frame = encode_frame(verdict_token, verdict_params)

    lines = combined.splitlines() if combined else []
    total_lines = len(lines)
    total_chars = len(combined)
    raw_tokens = estimate_bpe_tokens(combined) if combined else 0
    spill_res = store.spill(
        combined,
        verdict_token=verdict_token,
        target=str(verdict_params.get("target", "stdio")),
        exit_code=rc,
        duration_ms=elapsed_ms,
        max_inline_lines=max_inline_lines,
    )
    sha_short = str(spill_res["short_sha256"])
    spilled = total_lines > max_inline_lines

    frames: list[str] = [primary_frame]
    if spilled:
        spill_frame = encode_frame(
            "SPILL",
            {
                "target": str(verdict_params.get("target", "stdio")),
                "sha256": sha_short,
                "lines": total_lines,
                "chars": total_chars,
            },
        )
        frames.append(spill_frame)
        inline_preview = ""
    else:
        inline_preview = combined

    wire_text = "\n".join(frames)
    wire_tokens = estimate_bpe_tokens(wire_text)
    savings_pct = (
        round((1.0 - (wire_tokens / raw_tokens)) * 100.0, 2)
        if raw_tokens > 0 and wire_tokens < raw_tokens
        else 0.0
    )
    receipt = _canonical_sha256(
        {
            "exit_code": rc,
            "frames": frames,
            "sha256": sha_short,
            "total_lines": total_lines,
            "total_chars": total_chars,
        }
    )
    return VerbWireExecutionResult(
        ok=(rc == 0),
        blocked=False,
        exit_code=rc,
        elapsed_ms=elapsed_ms,
        verdict_token=verdict_token,
        frames=tuple(frames),
        wire_text=wire_text,
        spilled=spilled,
        sha256=sha_short,
        total_lines=total_lines,
        total_chars=total_chars,
        raw_tokens_est=raw_tokens,
        wire_tokens_est=wire_tokens,
        savings_pct=savings_pct,
        inline_preview=inline_preview,
        receipt_sha256=receipt,
    )


__all__ = [
    "ANSI_ESCAPE_RE",
    "SHA256_PREFIX_RE",
    "VerbWireCasStore",
    "VerbWireExecutionResult",
    "run_verbwire_command",
    "screen_verbwire_argv",
    "strip_ansi",
    "summarize_tool_output",
]
