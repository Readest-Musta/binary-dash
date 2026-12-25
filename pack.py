#!/usr/bin/env python3
"""Pack a pure binary (0s and 1s) source file into a runnable executable.

Supports read-only '# @at 0xXXXX' offset assertions (never emits bytes).
Enforces 8-bit tokens so a single missing/extra bit fails immediately.
"""

from pathlib import Path
import os
import re
import sys

SCRIPT_DIR = Path(__file__).parent
AT_RE = re.compile(r"@at\s+(0x[0-9a-fA-F]+|\d+)")

def pack(src_path: str | Path | None = None, out_path: str | Path | None = None) -> None:
    src = Path(src_path) if src_path else SCRIPT_DIR / "game.bits"
    out = Path(out_path) if out_path else SCRIPT_DIR / "game"
    text = src.read_text(encoding="utf-8")

    data = bytearray()
    for lineno, line in enumerate(text.splitlines(), 1):
        parts = line.split("#", 1)
        code = parts[0]
        comment = parts[1] if len(parts) > 1 else ""

        m = AT_RE.search(comment)
        if m:
            expected = int(m.group(1), 0)
            if len(data) != expected:
                raise ValueError(
                    f"Line {lineno}: offset mismatch — expected 0x{expected:X}, got 0x{len(data):X}"
                )

        for token in code.split():
            if len(token) != 8 or any(ch not in ("0", "1") for ch in token):
                raise ValueError(
                    f"Line {lineno}: invalid byte token {token!r} (expected exactly 8 binary digits)"
                )
            data.append(int(token, 2))

    if not data:
        raise ValueError("Source file contains no bits.")

    tmp = out.with_suffix(out.suffix + ".tmp")
    tmp.write_bytes(data)
    os.chmod(tmp, 0o755)
    os.replace(tmp, out)
    print(f"Packed {len(data) * 8} bits -> {len(data)} bytes (0x{len(data):X}) -> {out}")

if __name__ == "__main__":
    if len(sys.argv) > 3:
        raise SystemExit("Usage: pack.py [src.bits] [output]")
    s = sys.argv[1] if len(sys.argv) >= 2 else None
    d = sys.argv[2] if len(sys.argv) == 3 else None
    pack(s, d)
