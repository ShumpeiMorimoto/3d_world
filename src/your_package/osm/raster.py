import struct
import zlib
from math import ceil, cos, floor, hypot, pi, sin

from your_package.osm.digits_font import GLYPH_H, GLYPH_W, GLYPHS

Color = tuple[int, int, int]
PxPoint = tuple[float, float]


class Canvas:
    def __init__(self, width: int, height: int, bg: Color) -> None:
        self.w = width
        self.h = height
        self.buf = bytearray(bytes(bg) * (width * height))

    def fill_polygon(self, pts: list[PxPoint], color: Color) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y0 = max(0, ceil(min(ys) - 0.5))
        y1 = min(self.h - 1, floor(max(ys) - 0.5))
        cb = bytes(color)
        n = len(pts)
        for y in range(y0, y1 + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                ax, ay = pts[i]
                bx, by = pts[(i + 1) % n]
                if (ay <= yc < by) or (by <= yc < ay):
                    xs.append(ax + (yc - ay) / (by - ay) * (bx - ax))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, ceil(xs[k] - 0.5))
                xb = min(self.w, ceil(xs[k + 1] - 0.5))
                if xb > xa:
                    off = (y * self.w + xa) * 3
                    self.buf[off : off + (xb - xa) * 3] = cb * (xb - xa)

    def disc(self, c: PxPoint, r: float, color: Color) -> None:
        pts = [(c[0] + r * cos(a * pi / 6), c[1] + r * sin(a * pi / 6)) for a in range(12)]
        self.fill_polygon(pts, color)

    def thick_line(self, pts: list[PxPoint], width_px: float, color: Color) -> None:
        r = max(width_px, 1.0) / 2.0
        for (ax, ay), (bx, by) in zip(pts, pts[1:], strict=False):
            d = hypot(bx - ax, by - ay)
            if d < 1e-9:
                continue
            nx, ny = -(by - ay) / d * r, (bx - ax) / d * r
            self.fill_polygon(
                [(ax + nx, ay + ny), (bx + nx, by + ny), (bx - nx, by - ny), (ax - nx, ay - ny)],
                color,
            )
        if r > 1.5:
            for p in pts:
                self.disc(p, r, color)

    def rect(self, x: int, y: int, w: int, h: int, color: Color) -> None:
        self.fill_polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], color)

    def label(self, x: int, y: int, text: str, scale: int, fg: Color, bg: Color) -> None:
        tw = len(text) * (GLYPH_W + 1) * scale + scale
        self.rect(x - scale, y - scale, tw + scale, GLYPH_H * scale + 2 * scale, bg)
        for i, ch in enumerate(text):
            for gy, row in enumerate(GLYPHS[ch]):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        px = x + (i * (GLYPH_W + 1) + gx) * scale
                        self.rect(px, y + gy * scale, scale, scale, fg)

    def to_png(self) -> bytes:
        raw = b"".join(
            b"\x00" + bytes(self.buf[y * self.w * 3 : (y + 1) * self.w * 3]) for y in range(self.h)
        )

        def chunk(tag: bytes, body: bytes) -> bytes:
            crc = zlib.crc32(tag + body) & 0xFFFFFFFF
            return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", crc)

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 6))
            + chunk(b"IEND", b"")
        )
