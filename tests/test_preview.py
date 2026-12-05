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
