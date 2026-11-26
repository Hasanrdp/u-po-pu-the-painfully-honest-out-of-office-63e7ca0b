#!/usr/bin/env python3
"""The Painfully Honest Out-of-Office — make.fun entry.

Writes one out-of-office auto-reply (a single sentence, 193 characters)
to /output/entry.txt. Python 3.13, standard library only, no network,
fully deterministic: the text is pinned by SHA-256 and an exact byte
count, and the program refuses to write anything else.
"""

import hashlib
import os
import sys

TEXT = (
    "I'm out of the office until Monday, resting while 300 unread emails "
    "wait for a version of me that no longer exists \u2014 thank you for "
    "your patience; I'll reply to what still matters when I'm back."
)

EXPECTED_SHA256 = "0585a04be45d70b83f7fe62369821b3c617c261270dd3a527d5638a18a104eaf"
EXPECTED_BYTES = 195
EXPECTED_CHARS = 193


def verify(path, data) -> bool:
    """Read the written file back and confirm it matches the pinned entry."""
    with open(path, "rb") as f:
        written = f.read()
    digest = hashlib.sha256(written).hexdigest()
    if digest != EXPECTED_SHA256:
        print(f"read-back: sha256 {digest} != {EXPECTED_SHA256}",
              file=sys.stderr)
        return False
    if len(written) != EXPECTED_BYTES:
        print(f"read-back: {len(written)} bytes, expected {EXPECTED_BYTES}",
              file=sys.stderr)
        return False
    if written != data:
        print("read-back: disk bytes differ from the pinned entry",
              file=sys.stderr)
        return False
    return True


def main() -> int:
    data = TEXT.encode("utf-8")
    if len(TEXT) != EXPECTED_CHARS:
        print(f"refusing: {len(TEXT)} chars, expected {EXPECTED_CHARS}",
              file=sys.stderr)
        return 1
    if len(data) != EXPECTED_BYTES:
        print(f"refusing: {len(data)} bytes, expected {EXPECTED_BYTES}",
              file=sys.stderr)
        return 1
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        print(f"refusing: sha256 {digest} != {EXPECTED_SHA256}",
              file=sys.stderr)
        return 1
    if not (1 <= len(TEXT) <= 200) or not TEXT.strip():
        print("refusing: entry must be 1-200 non-blank characters",
              file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "wb") as f:
        f.write(data)
    if not verify(out_path, data):
        return 1
    print(f"wrote {out_path} ({len(TEXT)} chars, {len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
