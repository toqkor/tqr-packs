"""Lazy generator and itertools aggregation pipeline."""

from __future__ import annotations

import itertools
import json
from collections.abc import Iterable, Iterator
from dataclasses import dataclass

from .protocol import FrameClosed, FrameDecoder, FrameError, FrameReceived


@dataclass(frozen=True, slots=True)
class MetricEvent:
    """Parsed telemetry event from a decoded frame."""

    service: str
    latency_ms: float
    ok: bool


@dataclass(frozen=True, slots=True)
class ServiceSummary:
    """Aggregated statistics for a single service."""

    service: str
    count: int
    errors: int
    avg_latency_ms: float
    max_latency_ms: float


def iter_decoded_frames(
    chunks: Iterable[bytes],
    *,
    max_frame_size: int = 65536,
) -> Iterator[bytes]:
    """Lazily feed byte chunks through FrameDecoder and yield payloads."""
    decoder = FrameDecoder(max_frame_size=max_frame_size)
    for chunk in chunks:
        if not chunk:
            continue
        decoder.receive_bytes(chunk)
        while (ev := decoder.next_event()) is not None:
            if isinstance(ev, FrameReceived):
                yield ev.payload
            elif isinstance(ev, FrameError):
                raise ValueError(ev.reason)

    decoder.receive_bytes(b"")
    while (ev := decoder.next_event()) is not None:
        if isinstance(ev, FrameError):
            raise ValueError(ev.reason)
        if isinstance(ev, FrameClosed):
            return


def parse_metric_events(frames: Iterable[bytes]) -> Iterator[MetricEvent]:
    """Lazily parse UTF-8 JSON payloads into MetricEvent values."""
    for raw in frames:
        obj = json.loads(raw.decode("utf-8"))
        if not isinstance(obj, dict):
            raise ValueError("Frame JSON must be an object")
        service = str(obj["service"])
        latency_ms = float(obj["latency_ms"])
        ok = bool(obj.get("ok", True))
        if latency_ms < 0:
            raise ValueError("latency_ms must be non-negative")
        yield MetricEvent(service=service, latency_ms=latency_ms, ok=ok)


def aggregate_stream(
    chunks: Iterable[bytes],
    *,
    limit: int | None = None,
    max_frame_size: int = 65536,
) -> list[ServiceSummary]:
    """Aggregate streamed frames lazily using generators and itertools.groupby."""
    frames = iter_decoded_frames(chunks, max_frame_size=max_frame_size)
    events: Iterable[MetricEvent] = parse_metric_events(frames)
    if limit is not None:
        events = itertools.islice(events, limit)

    ordered = sorted(events, key=lambda e: e.service)
    summaries: list[ServiceSummary] = []
    for service, group in itertools.groupby(ordered, key=lambda e: e.service):
        count = 0
        errors = 0
        total_latency = 0.0
        max_latency = 0.0
        for item in group:
            count += 1
            if not item.ok:
                errors += 1
            total_latency += item.latency_ms
            if item.latency_ms > max_latency:
                max_latency = item.latency_ms
        summaries.append(
            ServiceSummary(
                service=service,
                count=count,
                errors=errors,
                avg_latency_ms=round(total_latency / count, 3),
                max_latency_ms=max_latency,
            )
        )
    return summaries
