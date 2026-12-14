#!/usr/bin/env python3
"""Friday Force-Push Excuses entry.

Writes one deterministic excuse line to entry.txt in the output
directory (MAKEFUN_OUTPUT_DIR when set, otherwise /output).
The line is validated against the gate (UTF-8, 1-200 characters,
single line, no edge whitespace) before an atomic write.
"""

import os
import unicodedata
from pathlib import Path

LINE = (
    "Sorry \u2014 at 4:59 this Friday I force-pushed main because I "
    "hallucinated your approval at 98% confidence; the other 2% is in "
    "the reflog, requesting witness protection."
)


def validate(line: str) -> bytes:
    """Return the UTF-8 bytes for `line`, or raise if it breaks the gate."""
    if not 1 <= len(line) <= 200:
        raise ValueError("line must be 1-200 characters")
    if not line.strip():
        raise ValueError("line must not be only whitespace")
    if line != line.strip():
        raise ValueError("line must not have leading/trailing whitespace")
    if any(unicodedata.category(ch) == "Cc" for ch in line):
        raise ValueError("line must be a single line without control characters")
    data = line.encode("utf-8")  # raises if not encodable as UTF-8
    if data.decode("utf-8") != line:
        raise ValueError("line must round-trip through UTF-8")
    return data


def main() -> None:
    data = validate(LINE)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = out_dir / ".entry.txt.tmp"
    with open(tmp, "wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, out_dir / "entry.txt")


if __name__ == "__main__":
    main()
