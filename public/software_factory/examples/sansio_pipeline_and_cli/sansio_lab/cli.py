"""Argparse CLI with POSIX sysexits codes and safe argument-list execution."""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections.abc import Iterator, Sequence
from dataclasses import asdict
from pathlib import Path

from .pipeline import aggregate_stream

# Standard <sysexits.h> exit codes
EX_OK = getattr(os, "EX_OK", 0)
EX_USAGE = getattr(os, "EX_USAGE", 64)
EX_DATAERR = getattr(os, "EX_DATAERR", 65)
EX_NOINPUT = getattr(os, "EX_NOINPUT", 66)
EX_SOFTWARE = getattr(os, "EX_SOFTWARE", 70)


def _iter_file_chunks(path: Path, chunk_size: int = 4096) -> Iterator[bytes]:
    with path.open("rb") as fh:
        while chunk := fh.read(chunk_size):
            yield chunk


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sansio-pipeline",
        description="Decode length-prefixed telemetry frames and emit per-service summaries.",
    )
    parser.add_argument("input_file", type=Path, help="Path to framed binary telemetry file")
    parser.add_argument("--limit", type=int, default=None, help="Maximum events to aggregate")
    parser.add_argument("--chunk-size", type=int, default=4096, help="Read chunk size in bytes")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return EX_OK if exc.code == 0 else EX_USAGE

    if args.chunk_size < 1 or (args.limit is not None and args.limit < 0):
        print("Invalid numeric argument", file=sys.stderr)
        return EX_USAGE

    if not args.input_file.is_file():
        print(f"Input file not found: {args.input_file}", file=sys.stderr)
        return EX_NOINPUT

    try:
        summaries = aggregate_stream(
            _iter_file_chunks(args.input_file, chunk_size=args.chunk_size),
            limit=args.limit,
        )
    except (ValueError, KeyError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        print(f"Malformed telemetry stream: {exc}", file=sys.stderr)
        return EX_DATAERR
    except OSError as exc:
        print(f"I/O failure: {exc}", file=sys.stderr)
        return EX_SOFTWARE

    print(json.dumps([asdict(s) for s in summaries], indent=2))
    return EX_OK


if __name__ == "__main__":
    raise SystemExit(main())
