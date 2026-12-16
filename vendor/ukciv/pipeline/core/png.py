"""A minimal PNG decoder (standard library only): 8-bit greyscale, RGB, RGBA or palette, non-interlaced.

Enough for classified raster maps served by WMS (one colour per class). Rows are returned unfiltered, as
bytes of `channels` samples per pixel (palette images: one index byte per pixel, plus the palette).
"""

from __future__ import annotations

import struct
import zlib
from pathlib import Path

CHANNELS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def unfilter_row(ftype: int, row: bytearray, prior: bytes, bpp: int) -> bytearray:
    """Undo one scanline's PNG filter in place (filter types 0-4)."""
    n = len(row)
    if ftype == 0:
        return row
    if ftype == 1:
        for i in range(bpp, n):
            row[i] = (row[i] + row[i - bpp]) & 0xFF
    elif ftype == 2:
        for i in range(n):
            row[i] = (row[i] + prior[i]) & 0xFF
    elif ftype == 3:
        for i in range(n):
            left = row[i - bpp] if i >= bpp else 0
            row[i] = (row[i] + ((left + prior[i]) >> 1)) & 0xFF
    elif ftype == 4:
        for i in range(n):
            a = row[i - bpp] if i >= bpp else 0
            c = prior[i - bpp] if i >= bpp else 0
            row[i] = (row[i] + _paeth(a, prior[i], c)) & 0xFF
    else:
        raise ValueError(f"unknown PNG filter type {ftype}")
    return row


def decode(path: Path | str) -> dict:
    """{width, height, channels, color_type, palette (list of RGB tuples or None), rows: [bytes]}."""
    data = Path(path).read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path}: not a PNG file")
    pos, idat, ihdr, palette = 8, [], None, None
    while pos < len(data):
        (n,) = struct.unpack(">I", data[pos:pos + 4])
        kind, body = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + n]
        pos += 12 + n
        if kind == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", body)
        elif kind == b"PLTE":
            palette = [tuple(body[i:i + 3]) for i in range(0, len(body), 3)]
        elif kind == b"IDAT":
            idat.append(body)
        elif kind == b"IEND":
            break
    if ihdr is None:
        raise ValueError(f"{path}: no IHDR chunk")
    width, height, depth, ctype, _, _, interlace = ihdr
    if depth != 8 or interlace or ctype not in CHANNELS:
        raise ValueError(f"{path}: unsupported PNG (bit depth {depth}, colour type {ctype}, interlace {interlace})")
    ch = CHANNELS[ctype]
    stride = width * ch
    raw = zlib.decompress(b"".join(idat))
    if len(raw) != height * (stride + 1):
        raise ValueError(f"{path}: {len(raw)} bytes of pixel data, expected {height * (stride + 1)}")
    rows, prior = [], bytes(stride)
    for r in range(height):
        start = r * (stride + 1)
        row = unfilter_row(raw[start], bytearray(raw[start + 1:start + 1 + stride]), prior, ch)
        prior = bytes(row)
        rows.append(prior)
    return {"width": width, "height": height, "channels": ch, "color_type": ctype, "palette": palette, "rows": rows}
