"""Sans-I/O length-prefixed framing state machine (zero I/O)."""

from __future__ import annotations

import struct
from collections import deque
from dataclasses import dataclass
from enum import StrEnum

_HEADER_STRUCT = struct.Struct(">I")


class DecoderState(StrEnum):
    """Explicit state machine phases for FrameDecoder."""

    READING_HEADER = "reading_header"
    READING_PAYLOAD = "reading_payload"
    CLOSED = "closed"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class FrameReceived:
    """Emitted when a complete frame payload has been parsed."""

    payload: bytes


@dataclass(frozen=True, slots=True)
class FrameClosed:
    """Emitted on clean EOF at a frame boundary."""


@dataclass(frozen=True, slots=True)
class FrameError:
    """Emitted when framing invariants are violated."""

    reason: str


ProtocolEvent = FrameReceived | FrameClosed | FrameError


def encode_frame(payload: bytes, max_frame_size: int = 65536) -> bytes:
    """Encode payload into a 4-byte big-endian length-prefixed frame."""
    if len(payload) > max_frame_size:
        raise ValueError(f"Payload length {len(payload)} exceeds max_frame_size {max_frame_size}")
    return _HEADER_STRUCT.pack(len(payload)) + payload


class FrameDecoder:
    """Pure in-memory Sans-I/O decoder for length-prefixed frames."""

    def __init__(self, max_frame_size: int = 65536) -> None:
        if max_frame_size < 1:
            raise ValueError("max_frame_size must be >= 1")
        self._max_frame_size = max_frame_size
        self._state = DecoderState.READING_HEADER
        self._buffer = bytearray()
        self._expected_len = 0
        self._events: deque[ProtocolEvent] = deque()

    @property
    def state(self) -> DecoderState:
        return self._state

    def receive_bytes(self, data: bytes) -> None:
        """Feed incoming bytes (or empty bytes for EOF) into the state machine."""
        if self._state in (DecoderState.CLOSED, DecoderState.FAILED):
            if data:
                self._events.append(FrameError(f"Received bytes in terminal state {self._state.value}"))
            return

        if not data:
            if len(self._buffer) == 0 and self._state is DecoderState.READING_HEADER:
                self._state = DecoderState.CLOSED
                self._events.append(FrameClosed())
            else:
                self._state = DecoderState.FAILED
                self._events.append(FrameError("Unexpected EOF inside incomplete frame"))
            return

        self._buffer.extend(data)
        self._advance()

    def _advance(self) -> None:
        while self._state not in (DecoderState.CLOSED, DecoderState.FAILED):
            if self._state is DecoderState.READING_HEADER:
                if len(self._buffer) < _HEADER_STRUCT.size:
                    return
                (length,) = _HEADER_STRUCT.unpack_from(self._buffer, 0)
                del self._buffer[: _HEADER_STRUCT.size]
                if length > self._max_frame_size:
                    self._state = DecoderState.FAILED
                    self._events.append(
                        FrameError(f"Frame length {length} exceeds max {self._max_frame_size}")
                    )
                    return
                self._expected_len = length
                self._state = DecoderState.READING_PAYLOAD

            if self._state is DecoderState.READING_PAYLOAD:
                if len(self._buffer) < self._expected_len:
                    return
                payload = bytes(self._buffer[: self._expected_len])
                del self._buffer[: self._expected_len]
                self._expected_len = 0
                self._state = DecoderState.READING_HEADER
                self._events.append(FrameReceived(payload=payload))

    def next_event(self) -> ProtocolEvent | None:
        """Pop the next pending protocol event, if any."""
        if not self._events:
            return None
        return self._events.popleft()
