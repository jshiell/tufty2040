import struct
import zlib

from tools import preview


def read_png(path):
    """Return (width, height, RGB rows) of an 8-bit RGB PNG with unfiltered rows."""
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    chunks, offset = {}, 8
    while offset < len(data):
        length, kind = struct.unpack(">I4s", data[offset : offset + 8])
        body = data[offset + 8 : offset + 8 + length]
        (checksum,) = struct.unpack(">I", data[offset + 8 + length : offset + 12 + length])
        assert checksum == zlib.crc32(kind + body)
        chunks[kind] = chunks.get(kind, b"") + body
        offset += 12 + length
    width, height, depth, colour_type = struct.unpack(">IIBB", chunks[b"IHDR"][:10])
    assert (depth, colour_type) == (8, 2)
    raw = zlib.decompress(chunks[b"IDAT"])
    stride = 1 + width * 3
    assert len(raw) == stride * height
    assert not any(raw[::stride])
    return width, height, [raw[y * stride + 1 : (y + 1) * stride] for y in range(height)]


def test_preview_writes_a_320x240_png(tmp_path):
    target = tmp_path / "scene.png"

    preview.main([str(target)])

    width, height, rows = read_png(target)
    assert (width, height) == (320, 240)
    assert tuple(rows[0][:3]) == (10, 16, 44)  # sky_top in the top left corner


def test_preview_includes_santa_when_in_flight(tmp_path):
    skin = bytes((240, 184, 148))  # only Santa and the reindeer use this colour

    def colours(frame):
        target = tmp_path / f"{frame}.png"
        preview.main([str(target), "--frame", str(frame)])
        _, _, rows = read_png(target)
        return {row[i : i + 3] for row in rows for i in range(0, len(row), 3)}

    assert skin not in colours(0)
    assert skin in colours(160)
