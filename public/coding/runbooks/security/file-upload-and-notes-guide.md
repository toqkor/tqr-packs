---
type: Runbook
title: "Runbook: Secure File Uploads & Secrets Notes"
description: "Multi-stage file upload verification, MIME sniffing defense, and key management."
tags: [coding, python, file-upload, security-notes]
status: stable
generated: { by: "process:tqr-import-pipeline", at: "2026-10-20T07:40:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-20T07:40:00Z" }
stale_after: "2027-04-20"
ccm_layer: runbooks
domain: coding
subdomain: security
tqr_version: "2026.10.20"
---

# Notes

## Use mandatory security checks scripts

- create a script to check all dependencies with their versions of the project before releasing the package.
- always checksum third-party code.
- USe OWASP security checks and protocols.

## Storing sensitive data

- store env variable in a password manager tool.

## Encoding

- Encode outputs to prevent external attacks


## API keys and passwords policy

- Rotate API Keys and passwords

## Limits

- The maximum message size smtp_service supports is 25MB

```python
# file_upload.py — defense-in-depth secure file upload handler
from __future__ import annotations

import hashlib
import os
import uuid
from pathlib import Path

import magic  # pip install python-magic

# --- Configuration ---
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".png", ".jpg", ".jpeg"}
ALLOWED_MIMES = {
    "application/pdf", "image/png", "image/jpeg",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}
UPLOAD_DIR = Path("/srv/uploads")  # Why: outside webroot


class UploadError(Exception):
    pass


def secure_upload(file_bytes: bytes, original_filename: str) -> Path:
    """Full defense-in-depth file upload handler."""

    # 1. Size limit
    if len(file_bytes) > MAX_FILE_SIZE:
        raise UploadError("File too large")

    # 2. Extension allowlist
    ext = Path(original_filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise UploadError(f"Extension not allowed: {ext}")

    # 3. Double-extension bypass check (e.g., .php.jpg)
    stem = Path(original_filename).stem.lower()
    for dangerous in (".php", ".exe", ".sh", ".bat", ".cmd", ".ps1", ".py", ".pl"):
        if dangerous in stem:
            raise UploadError("Suspicious double extension")

    # 4. Null byte check
    if "\x00" in original_filename:
        raise UploadError("Null byte in filename")

    # 5. MIME type validation via magic bytes (not Content-Type header)
    detected_mime = magic.from_buffer(file_bytes[:2048], mime=True)
    if detected_mime not in ALLOWED_MIMES:
        raise UploadError(f"MIME mismatch: got {detected_mime}")

    # 6. Generate random filename — never use user-provided name
    safe_name = f"{uuid.uuid4().hex}{ext}"
    dest = UPLOAD_DIR / safe_name

    # 7. Store outside webroot with minimal permissions
    dest.write_bytes(file_bytes)
    os.chmod(dest, 0o440)  # Why: read-only, no execute

    return dest
```

## Secure commands

```bash
 IFS= read -r APIKEY < <(grep -s '^APIKEY=' ".env" | cut -d'=' -f2- | tr -d '\r"'"'") && export APIKEY
```
