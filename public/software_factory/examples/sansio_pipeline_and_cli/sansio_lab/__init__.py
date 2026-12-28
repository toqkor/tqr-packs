"""Sans-I/O Pipeline & CLI reference package."""

from .cli import EX_DATAERR, EX_NOINPUT, EX_OK, EX_SOFTWARE, EX_USAGE, main
from .pipeline import (
    MetricEvent,
    ServiceSummary,
    aggregate_stream,
    iter_decoded_frames,
    parse_metric_events,
)
from .protocol import (
    DecoderState,
    FrameClosed,
    FrameDecoder,
    FrameError,
    FrameReceived,
    ProtocolEvent,
    encode_frame,
)

__all__ = [
    "EX_DATAERR",
    "EX_NOINPUT",
    "EX_OK",
    "EX_SOFTWARE",
    "EX_USAGE",
    "DecoderState",
    "FrameClosed",
    "FrameDecoder",
    "FrameError",
    "FrameReceived",
    "MetricEvent",
    "ProtocolEvent",
    "ServiceSummary",
    "aggregate_stream",
    "encode_frame",
    "iter_decoded_frames",
    "main",
    "parse_metric_events",
]
