"""Lab 02: Pure-stdlib Sans-I/O protocol state machine lab."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class SansIOLineFramer:
    """Deterministic Sans-I/O byte-stream line framer with zero socket or disk I/O."""

    max_line_bytes: int = 1024
    _buffer: bytearray = field(default_factory=bytearray)
    closed: bool = False

    def feed(self, chunk: bytes) -> list[str]:
        if self.closed:
            raise RuntimeError("Cannot feed a closed framer.")
        if len(self._buffer) + len(chunk) > self.max_line_bytes * 4:
            raise ValueError("Input buffer overflow.")
        self._buffer.extend(chunk)
        lines: list[str] = []
        while True:
            idx = self._buffer.find(b"\n")
            if idx == -1:
                break
            if idx > self.max_line_bytes:
                raise ValueError("Line exceeds max_line_bytes.")
            raw = bytes(self._buffer[:idx]).rstrip(b"\r")
            del self._buffer[: idx + 1]
            lines.append(raw.decode("utf-8"))
        return lines

    def finish(self) -> list[str]:
        self.closed = True
        if not self._buffer:
            return []
        tail = bytes(self._buffer).decode("utf-8")
        self._buffer.clear()
        return [tail]


def main() -> int:
    framer = SansIOLineFramer(max_line_bytes=64)
    assert framer.feed(b"PING\r\nPO") == ["PING"]
    assert framer.feed(b"NG\nOK") == ["PONG"]
    assert framer.finish() == ["OK"]
    print("lab02_sans_io_state_machine: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
