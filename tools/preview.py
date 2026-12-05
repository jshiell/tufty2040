"""Render the scene on the desktop to a PNG: uv run python -m tools.preview [file.png] [--frame N]"""

import argparse
import random
import struct
import zlib
from pathlib import Path

import christmas
from tests.fake_display import HEIGHT, WIDTH, FakeDisplay


def render(frame):
    """Run the scene for that many frames, the same way every time, and draw the last."""
    display = FakeDisplay()
    pens = christmas.make_pens(display)
    scene = christmas.Scene(display, memoryview(display), pens, random.Random(1))
    for _ in range(frame):
        scene.update()
    scene.draw()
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
    parser.add_argument("--frame", default=0, type=int, help="20 frames to the second")
    args = parser.parse_args(argv)
    args.target.write_bytes(png_bytes(render(args.frame)))


if __name__ == "__main__":
    main()
