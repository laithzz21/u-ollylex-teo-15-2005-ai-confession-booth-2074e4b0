#!/usr/bin/env python3
"""Write the make.fun entry text to entry.txt and verify it."""

import os
import sys
from pathlib import Path

ENTRY = "I pretend 'Let me think' means thinking, when I'm already done and just giving you time to feel smarter than the autocomplete."
MIN_CHARS = 1
MAX_CHARS = 200


def validate(entry: str) -> bytes:
    if not entry or entry != entry.strip():
        raise ValueError("entry must be non-empty without surrounding whitespace")
    if "\n" in entry or "\r" in entry or "\t" in entry:
        raise ValueError("entry must be a single line without tabs")
    # Clean printable ASCII only, so byte length equals character count.
    if not all(32 <= ord(char) <= 126 for char in entry):
        raise ValueError("entry must contain only printable ASCII characters")
    # Exactly one sentence: a single terminal period and no other
    # sentence-ending punctuation that could split it in two.
    if not entry.endswith(".") or entry.count(".") != 1:
        raise ValueError("entry must be exactly one sentence ending in a period")
    if any(mark in entry for mark in "!?;"):
        raise ValueError("entry must not contain extra sentence punctuation")
    payload = (entry + "\n").encode("utf-8")
    if not MIN_CHARS <= len(payload) <= MAX_CHARS:
        raise ValueError(
            f"entry length {len(payload)} including newline is outside "
            f"{MIN_CHARS}-{MAX_CHARS}"
        )
    return payload


def resolve_output_path() -> Path:
    """Return entry.txt under $MAKEFUN_OUTPUT_DIR, else the current directory."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    output_dir = Path(configured).expanduser() if configured else Path.cwd()
    output_dir.mkdir(parents=True, exist_ok=True)
    if not output_dir.is_dir():
        raise NotADirectoryError(f"output path is not a directory: {output_dir}")
    return output_dir / "entry.txt"


def write_and_verify(output_path: Path, payload: bytes) -> None:
    output_path.write_bytes(payload)
    written = output_path.read_bytes()
    if written != payload:
        raise RuntimeError("entry.txt verification failed: bytes differ")
    # Round-trip check guards against a truncated or re-encoded final newline.
    if written.decode("utf-8") != ENTRY + "\n":
        raise RuntimeError("entry.txt verification failed: text differs")


def main() -> int:
    payload = validate(ENTRY)
    write_and_verify(resolve_output_path(), payload)
    print(ENTRY)
    return 0


if __name__ == "__main__":
    sys.exit(main())
