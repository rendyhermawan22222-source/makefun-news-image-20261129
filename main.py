#!/usr/bin/env python3
"""Copy the finished front page into /output, byte for byte.

Standard library only: the grader has no Pillow, so this file does no
rendering at all. It validates that entry.png is a well-formed PNG
(signature, chunk structure, CRCs, IHDR first, IEND last) and then copies
it unchanged to /output/entry.png.

Usage: python3 main.py
"""

import os
import struct
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY = HERE / "entry.png"
OUT_DIR = Path("/output")
OUT_PATH = OUT_DIR / "entry.png"

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def check_png(data):
    """Raise ValueError if `data` is not a well-formed PNG."""
    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG: bad 8-byte signature")
    pos = 8
    first = True
    saw_iend = False
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("truncated chunk header at offset %d" % pos)
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        end = pos + 12 + length
        if end > len(data):
            raise ValueError("truncated %s chunk" % ctype.decode("latin-1"))
        payload = data[pos + 8:pos + 8 + length]
        stored_crc = struct.unpack(">I", data[pos + 8 + length:end])[0]
        actual_crc = zlib.crc32(ctype + payload) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise ValueError("bad CRC in %s chunk" % ctype.decode("latin-1"))
        if first:
            if ctype != b"IHDR":
                raise ValueError("first chunk is not IHDR")
            if length != 13:
                raise ValueError("IHDR has wrong length")
            width, height = struct.unpack(">II", payload[:8])
            if width != 1024 or height != 1024:
                raise ValueError("expected 1024x1024, got %dx%d"
                                 % (width, height))
            first = False
        if ctype == b"IEND":
            if end != len(data):
                raise ValueError("data after IEND")
            saw_iend = True
            break
        pos = end
    if not saw_iend:
        raise ValueError("missing IEND chunk")
    return True


def main():
    if not ENTRY.exists():
        print("entry.png not found next to main.py", file=sys.stderr)
        return 1
    data = ENTRY.read_bytes()
    try:
        check_png(data)
    except ValueError as exc:
        print("entry.png failed validation: %s" % exc, file=sys.stderr)
        return 1
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_bytes(data)
    print("copied %d bytes to %s" % (len(data), OUT_PATH))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
