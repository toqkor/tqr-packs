#!/bin/sh
set -eu

LC_ALL=C
export LC_ALL

usage() {
    printf 'Usage: %s <log_file>\n' "$0" >&2
    exit 64
}

if [ "$#" -ne 1 ]; then
    usage
fi

log_file=$1
if [ ! -r "$log_file" ]; then
    printf 'Error: cannot read log file: %s\n' "$log_file" >&2
    exit 66
fi

awk '
BEGIN {
    total = 0
    errors = 0
    sum_ms = 0
}
/^[[:space:]]*$/ || /^#/ {
    next
}
{
    level = $1
    service = $2
    latency = $3 + 0
    total += 1
    sum_ms += latency
    svc_count[service] += 1
    if (level == "ERROR" || level == "FATAL") {
        errors += 1
        svc_err[service] += 1
    }
}
END {
    avg = (total > 0) ? (sum_ms / total) : 0
    printf "TOTAL=%d ERRORS=%d AVG_MS=%.2f\n", total, errors, avg
    for (s in svc_count) {
        printf "SERVICE=%s COUNT=%d ERRORS=%d\n", s, svc_count[s], (s in svc_err ? svc_err[s] : 0)
    }
}
' "$log_file"
