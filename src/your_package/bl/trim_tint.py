import struct
import zlib
from functools import cache
from pathlib import Path

from your_package.bl.coded.palette import PAL, TEX_SIZE

Rgb = tuple[float, float, float]
WHITE: Rgb = (1.0, 1.0, 1.0)
GLASS_TINTS: dict[str, Rgb] = {
    "glass_blue": WHITE,
    "glass_green": (0.74, 0.96, 0.80),
    "glass_deep": (0.60, 0.68, 0.88),
}
LIFT_PREFIX = "lift:"
LIFT_GAIN = 2.0
CHANNELS = {2: 3, 6: 4}


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    return a if pa <= pb and pa <= pc else (b if pb <= pc else c)


def read_png(data: bytes) -> tuple[int, int, int, bytes]:
    """Decode an 8-bit non-interlaced RGB or RGBA PNG -> (width, height, channels, pixels)."""
    pos, idat = 8, b""
    width = height = ctype = 0
    while pos < len(data):
        (n,) = struct.unpack(">I", data[pos : pos + 4])
        tag, body = data[pos + 4 : pos + 8], data[pos + 8 : pos + 8 + n]
        if tag == b"IHDR":
            width, height, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
            if depth != 8 or interlace or ctype not in CHANNELS:
                raise ValueError("unsupported PNG layout")
        elif tag == b"IDAT":
            idat += body
        pos += 12 + n
    ch = CHANNELS[ctype]
    stride = width * ch
    raw = zlib.decompress(idat)
    out = bytearray()
    prev = bytearray(stride)
    for y in range(height):
        ft = raw[y * (stride + 1)]
        line = bytearray(raw[y * (stride + 1) + 1 : (y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - ch] if i >= ch else 0
            b = prev[i]
            c = prev[i - ch] if i >= ch else 0
            add = (0, a, b, (a + b) // 2, _paeth(a, b, c))[ft]
            line[i] = (line[i] + add) & 255
        out += line
        prev = line
    return width, height, ch, bytes(out)


def _linear(v: int) -> float:
    c = v / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


@cache
def _swatches(colormap: Path) -> tuple[int, int, bytes]:
    w, _, ch, px = read_png(colormap.read_bytes())
    return w, ch, px


def tint_rgb(name: str | None, colormap: Path) -> Rgb:
    if name is None:
        return WHITE
    if name in GLASS_TINTS:
        return GLASS_TINTS[name]
    if name.startswith(LIFT_PREFIX):
        r, g, b = tint_rgb(name[len(LIFT_PREFIX) :], colormap)
        return min(1.0, r * LIFT_GAIN), min(1.0, g * LIFT_GAIN), min(1.0, b * LIFT_GAIN)
    w, ch, px = _swatches(colormap)
    x, y = PAL[name]
    sx, sy = x * w // TEX_SIZE, y * w // TEX_SIZE
    i = (sy * w + sx) * ch
    return _linear(px[i]), _linear(px[i + 1]), _linear(px[i + 2])
