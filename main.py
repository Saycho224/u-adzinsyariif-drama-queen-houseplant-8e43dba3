#!/usr/bin/env python3
"""Drama Queen Houseplant — one-line entry writer.

Writes the single entry line to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output/entry.txt), validates it against the competition
gate (UTF-8 text, 1-140 characters, single line, not only
whitespace, no control characters), then verifies the written
file byte-for-byte by size and SHA-256 and fails loudly on any
mismatch.

Python 3 standard library only. No network access.
"""

import hashlib
import os
import sys

ENTRY = (
    "I fainted dramatically at noon, revived at the first drop, "
    "and I am still billing you for the emotional labour."
)

MIN_CHARS = 1
MAX_CHARS = 140


def validate(text):
    """Check the entry line against the gate. Raises ValueError."""
    if not isinstance(text, str):
        raise ValueError("entry is not text")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise ValueError("entry contains control characters")
    if text != text.strip():
        raise ValueError("entry must not start or end with whitespace")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    n = len(text)
    if n < MIN_CHARS or n > MAX_CHARS:
        raise ValueError(
            "entry is %d characters, gate requires %d-%d"
            % (n, MIN_CHARS, MAX_CHARS)
        )
    text.encode("utf-8")  # raises UnicodeEncodeError if not encodable
    return text


def main():
    line = validate(ENTRY)
    data = line.encode("utf-8")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output/entry.txt")
    out_path = out_dir if out_dir.endswith("entry.txt") else os.path.join(out_dir, "entry.txt")
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)

    with open(out_path, "wb") as fh:
        fh.write(data)

    with open(out_path, "rb") as fh:
        written = fh.read()

    if written != data:
        sys.stderr.write(
            "MISMATCH: wrote %d bytes, read back %d bytes\n"
            % (len(data), len(written))
        )
        sys.exit(1)
    if hashlib.sha256(written).hexdigest() != hashlib.sha256(data).hexdigest():
        sys.stderr.write("MISMATCH: sha256 of written file differs\n")
        sys.exit(1)

    print("entry.txt: %d bytes, sha256 %s" % (len(written), hashlib.sha256(written).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
