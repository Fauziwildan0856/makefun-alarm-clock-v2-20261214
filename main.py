#!/usr/bin/env python3
"""Signed by the Pillow — one-line alarm clock excuse entry.

Writes the entry to $MAKEFUN_OUTPUT_DIR/entry.txt (default /output),
then reads it back and verifies every gate before exiting 0.
Stdlib only.
"""

import os
import sys

ENTRY = (
    "Delivery receipt, 7:00 a.m.: one wake-up call delivered, "
    "signature required. Your pillow signed for it in drool, "
    "so I marked the parcel received and left you unopened."
)

# Concrete artifact details that must appear, in this order.
REQUIRED_PHRASES = (
    "Delivery receipt",
    "7:00 a.m.",
    "signature required",
    "pillow signed",
    "unopened",
)

MIN_CHARS = 1
MAX_CHARS = 200


def verify(text):
    """Return a list of gate failures; empty means the entry passes."""
    failures = []

    if text != ENTRY:
        failures.append("read-back text does not exactly match the entry")
    if "\n" in text or "\r" in text:
        failures.append("entry is not a single line")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        failures.append(
            "entry length %d outside %d-%d characters"
            % (len(text), MIN_CHARS, MAX_CHARS)
        )
    if text != text.strip():
        failures.append("entry has leading or trailing whitespace")
    if "  " in text:
        failures.append("entry contains a double space")
    if any(ord(char) < 32 or ord(char) > 126 for char in text):
        failures.append("entry contains control or non-ASCII characters")
    if not text or text[-1] not in ".!?":
        failures.append("entry does not end with terminal punctuation")

    position = 0
    for phrase in REQUIRED_PHRASES:
        found = text.find(phrase, position)
        if found < 0:
            failures.append("required phrase missing or out of order: %r" % phrase)
            break
        position = found + len(phrase)

    return failures


def main():
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    entry_path = os.path.join(output_dir, "entry.txt")

    with open(entry_path, "w", encoding="utf-8", newline="") as handle:
        handle.write(ENTRY)

    with open(entry_path, "r", encoding="utf-8", newline="") as handle:
        read_back = handle.read()

    failures = verify(read_back)
    if failures:
        for failure in failures:
            print("FAIL: " + failure, file=sys.stderr)
        return 1

    print("OK: %s (%d characters)" % (entry_path, len(read_back)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
