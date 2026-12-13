"""Generate a simple replaceable PNG launcher icon using only the standard library."""
import struct
import zlib
from pathlib import Path

SIZE = 256


def pixel(x, y):
    # A blue tile with two white conversion arrows.
    background = (23, 58, 112)
    if min(x, y, SIZE - 1 - x, SIZE - 1 - y) < 20:
        cx = min(max(x, 20), SIZE - 21)
        cy = min(max(y, 20), SIZE - 21)
        if (x - cx) ** 2 + (y - cy) ** 2 > 20 ** 2:
            return (0, 0, 0, 0)
    top = 105 <= y <= 119 and 57 <= x <= 187
    bottom = 139 <= y <= 153 and 69 <= x <= 199
    right_arrow = 176 <= x <= 205 and abs(y - 112) <= (205 - x) // 2 + 2
    left_arrow = 51 <= x <= 80 and abs(y - 146) <= (x - 51) // 2 + 2
    return (255, 255, 255, 255) if top or bottom or right_arrow or left_arrow else (*background, 255)


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def main():
    rows = b"".join(b"\x00" + b"".join(bytes(pixel(x, y)) for x in range(SIZE)) for y in range(SIZE))
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(rows, 9))
    png += chunk(b"IEND", b"")
    Path(__file__).with_name("android_icon.png").write_bytes(png)


if __name__ == "__main__":
    main()

