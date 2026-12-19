# -*- coding: utf-8 -*-
"""Create the Windows icon with only the Python standard library."""
import math
import struct
import zlib
from pathlib import Path


ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
SIZES = (16, 32, 48, 256)


def _inside_triangle(x, y, a, b, c):
    def sign(p, q, r):
        return (p[0]-r[0])*(q[1]-r[1]) - (q[0]-r[0])*(p[1]-r[1])
    p = (x, y)
    d1, d2, d3 = sign(p, a, b), sign(p, b, c), sign(p, c, a)
    return not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0))


def _sample(x, y):
    # Rounded indigo tile and a pair of clear conversion arrows.
    cx, cy = min(max(x, .15), .85), min(max(y, .15), .85)
    if (x-cx)**2 + (y-cy)**2 > .15**2:
        return (0, 0, 0, 0)
    top = .26 <= x <= .73 and .34 <= y <= .43
    bottom = .27 <= x <= .74 and .57 <= y <= .66
    right = _inside_triangle(x, y, (.70,.27), (.86,.385), (.70,.50))
    left = _inside_triangle(x, y, (.30,.50), (.14,.615), (.30,.73))
    if top or bottom or right or left:
        return (255, 255, 255, 255)
    return (47 + int(15*y), 93 + int(20*x), 198 + int(22*y), 255)


def _chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def _png(size):
    rows = []
    for y in range(size):
        row = bytearray(b"\x00")
        for x in range(size):
            samples = [_sample((x+(sx+.5)/3)/size, (y+(sy+.5)/3)/size)
                       for sy in range(3) for sx in range(3)]
            for channel in range(4):
                row.append(round(sum(sample[channel] for sample in samples)/9))
        rows.append(bytes(row))
    payload = b"".join(rows)
    return (b"\x89PNG\r\n\x1a\n" +
            _chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)) +
            _chunk(b"IDAT", zlib.compress(payload, 9)) + _chunk(b"IEND", b""))


def main():
    ASSETS.mkdir(exist_ok=True)
    images = [_png(size) for size in SIZES]
    (ASSETS / "unit-convert.png").write_bytes(images[-1])
    header = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + 16 * len(images)
    entries = []
    for size, data in zip(SIZES, images):
        entries.append(struct.pack("<BBBBHHII", 0 if size == 256 else size,
                                   0 if size == 256 else size, 0, 0, 1, 32,
                                   len(data), offset))
        offset += len(data)
    (ASSETS / "unit-convert.ico").write_bytes(header + b"".join(entries) + b"".join(images))


if __name__ == "__main__":
    main()
