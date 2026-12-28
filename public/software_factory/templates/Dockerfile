# Domain-agnostic reference multi-stage Dockerfile for TQR microkernel & public packs.
FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /build

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    git \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml README.md /build/
COPY src /build/src

RUN python -m venv /opt/tqr-venv \
    && /opt/tqr-venv/bin/pip install --upgrade pip \
    && /opt/tqr-venv/bin/pip install --no-deps .

FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/tqr-venv/bin:${PATH}" \
    XDG_CONFIG_HOME="/var/lib/tqr/config" \
    XDG_DATA_HOME="/var/lib/tqr/data" \
    XDG_STATE_HOME="/var/lib/tqr/state"

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd -r tqr \
    && useradd -r -g tqr -m -d /home/tqr tqr \
    && mkdir -p /var/lib/tqr/config /var/lib/tqr/data /var/lib/tqr/state \
    && chown -R tqr:tqr /var/lib/tqr /home/tqr

COPY --from=builder /opt/tqr-venv /opt/tqr-venv

WORKDIR /app
USER tqr

EXPOSE 8010

HEALTHCHECK --interval=15s --timeout=5s --start-period=10s --retries=3 \
    CMD ["curl", "-fsS", "http://localhost:8010/health"]

CMD ["tqr", "serve", "--host", "0.0.0.0", "--port", "8010"]
