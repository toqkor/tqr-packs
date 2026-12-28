#!/usr/bin/env bash
set -euo pipefail

LC_ALL=C
export LC_ALL

if (($# != 2)); then
    printf 'Usage: %s <input_dir> <output_manifest>\n' "$0" >&2
    exit 64
fi

INPUT_DIR=$1
OUTPUT_MANIFEST=$2

if [[ ! -d "$INPUT_DIR" ]]; then
    printf 'Error: input directory does not exist: %s\n' "$INPUT_DIR" >&2
    exit 66
fi

WORK_DIR=$(mktemp -d)
LOCK_FILE="${OUTPUT_MANIFEST}.lock"

cleanup() {
    if [[ -n "${WORK_DIR:-}" && -d "$WORK_DIR" ]]; then
        rm -r -- "$WORK_DIR"
    fi
}
trap cleanup EXIT INT TERM

STAGED_MANIFEST="${WORK_DIR}/manifest.tmp"

{
    flock -x 9
    : > "$STAGED_MANIFEST"
    while IFS= read -r -d '' file_path; do
        rel_name=${file_path#"$INPUT_DIR"/}
        byte_count=$(wc -c < "$file_path")
        printf '%s\t%s\n' "$rel_name" "$byte_count" >> "$STAGED_MANIFEST"
    done < <(find "$INPUT_DIR" -maxdepth 1 -type f -print0 | LC_ALL=C sort -z)

    mv -- "$STAGED_MANIFEST" "$OUTPUT_MANIFEST"
} 9>"$LOCK_FILE"
