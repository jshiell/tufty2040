"""Render the scene on the desktop to a PNG: uv run python -m tools.preview [file.png]"""

import argparse
import struct
import zlib
from pathlib import Path

import christmas
from tests.fake_display import HEIGHT, WIDTH, FakeDisplay


def render():
    display = FakeDisplay()
    christmas.draw_landscape(display, christmas.make_pens(display))
    return display


def png_bytes(display):
    rows = bytearray()
    for y in range(HEIGHT):
        rows.append(0)  # no row filter
        for x in range(WIDTH):
            rows.extend(display.palette[display.pixel(x, y)])
    header = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", header)
        + _chunk(b"IDAT", zlib.compress(bytes(rows)))
        + _chunk(b"IEND", b"")
    )


def _chunk(kind, body):
    return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", default="preview.png", type=Path)
    args = parser.parse_args(argv)
    args.target.write_bytes(png_bytes(render()))


if __name__ == "__main__":
    main()
