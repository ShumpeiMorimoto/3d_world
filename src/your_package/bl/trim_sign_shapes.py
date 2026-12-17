from math import cos, pi, sin

from your_package.bl.trim_pixels import PxPoint, RowCanvas, shade
from your_package.osm.raster import Color

GROUND: Color = (255, 255, 255)
MID: Color = (170, 170, 170)
INK: Color = (40, 40, 40)
TONES: dict[str, Color] = {"ink": INK, "mid": MID}
EDGE_PX = 2

Unit = list[PxPoint]


def _ellipse(cx: float, cy: float, rx: float, ry: float, n: int = 28) -> Unit:
    return [(cx + rx * cos(2 * pi * k / n), cy + ry * sin(2 * pi * k / n)) for k in range(n)]


def _star() -> Unit:
    pts: Unit = []
    for k in range(10):
        r = 0.5 if k % 2 == 0 else 0.21
        a = -pi / 2 + k * pi / 5
        pts.append((0.5 + r * cos(a), 0.54 + r * sin(a)))
    return pts


def _heart() -> Unit:
    raw = []
    for k in range(32):
        t = 2 * pi * k / 32
        raw.append(
            (
                16 * sin(t) ** 3,
                -(13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)),
            )
        )
    xs, ys = [p[0] for p in raw], [p[1] for p in raw]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    return [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in raw]


def _transpose(poly: Unit) -> Unit:
    return [(y, x) for x, y in poly]


ARROW: Unit = [(0, 0.34), (0.56, 0.34), (0.56, 0), (1, 0.5), (0.56, 1), (0.56, 0.66), (0, 0.66)]
SHAPES: dict[str, list[Unit]] = {
    "disc": [_ellipse(0.5, 0.5, 0.5, 0.5)],
    "star": [_star()],
    "heart": [_heart()],
    "tri_up": [[(0.5, 0), (1, 1), (0, 1)]],
    "tri_down": [[(0, 0), (1, 0), (0.5, 1)]],
    "arrow_r": [ARROW],
    "arrow_d": [_transpose(ARROW)],
    "diamond": [[(0.5, 0), (1, 0.5), (0.5, 1), (0, 0.5)]],
    "cup": [
        [(0.08, 0.22), (0.74, 0.22), (0.64, 0.86), (0.18, 0.86)],
        [
            (0.72, 0.3),
            (0.98, 0.3),
            (0.98, 0.7),
            (0.66, 0.7),
            (0.68, 0.58),
            (0.86, 0.58),
            (0.86, 0.42),
            (0.72, 0.42),
        ],
        [(0.0, 0.9), (0.82, 0.9), (0.82, 1.0), (0.0, 1.0)],
    ],
    "fork": [
        [(0.16, 0), (0.28, 0), (0.28, 0.44), (0.16, 0.44)],
        [(0.44, 0), (0.56, 0), (0.56, 0.44), (0.44, 0.44)],
        [(0.72, 0), (0.84, 0), (0.84, 0.44), (0.72, 0.44)],
        [(0.16, 0.34), (0.84, 0.34), (0.84, 0.46), (0.62, 0.62), (0.38, 0.62), (0.16, 0.46)],
        [(0.42, 0.6), (0.58, 0.6), (0.58, 1), (0.42, 1)],
    ],
    "note": [
        _ellipse(0.28, 0.8, 0.26, 0.17),
        [(0.46, 0.06), (0.58, 0.06), (0.58, 0.8), (0.46, 0.8)],
        [(0.58, 0.06), (0.96, 0.36), (0.96, 0.54), (0.58, 0.26)],
    ],
    "scissors": [
        [(0.14, 0.0), (0.3, 0.0), (0.86, 0.66), (0.7, 0.66)],
        [(0.7, 0.0), (0.86, 0.0), (0.3, 0.66), (0.14, 0.66)],
        _ellipse(0.2, 0.84, 0.18, 0.16),
        _ellipse(0.8, 0.84, 0.18, 0.16),
    ],
}
HOLES: dict[str, list[Unit]] = {
    "scissors": [_ellipse(0.2, 0.84, 0.08, 0.07, 16), _ellipse(0.8, 0.84, 0.08, 0.07, 16)],
}


def _poly(rc: RowCanvas, pts: Unit, x: float, y: float, w: float, h: float, color: Color) -> None:
    rc.poly([(x + px * w, y + py * h) for px, py in pts], color)


def shape(rc: RowCanvas, name: str, x: int, y: int, w: int, h: int, color: Color) -> None:
    for pts in SHAPES[name]:
        _poly(rc, pts, x, y, w, h, color)
    for pts in HOLES.get(name, ()):
        _poly(rc, pts, x, y, w, h, GROUND)


def ring(rc: RowCanvas, x: int, y: int, w: int, h: int, color: Color, thick: int) -> None:
    _poly(rc, SHAPES["disc"][0], x, y, w, h, color)
    _poly(rc, SHAPES["disc"][0], x + thick, y + thick, w - 2 * thick, h - 2 * thick, GROUND)


def bars(rc: RowCanvas, x: int, y: int, w: int, h: int, color: Color, seed: int, rows: int) -> None:
    pitch = h / rows
    bar_h = max(3, round(pitch * 0.58))
    unit = max(4, round(h / rows * 0.9))
    for r in range(rows):
        cx = x
        by = round(y + r * pitch + (pitch - bar_h) / 2)
        k = 0
        while cx < x + w - unit:
            seg = unit * (1 + shade(seed + r * 5, k, 4))
            seg = min(seg, x + w - cx)
            if seg >= unit:
                rc.rect(cx, by, seg, bar_h, color)
            cx += seg + unit
            k += 1


def stripes(
    rc: RowCanvas, x: int, y: int, w: int, h: int, color: Color, period: int, vertical: bool
) -> None:
    thick = max(2, period // 2)
    if vertical:
        for sx in range(x, x + w - thick + 1, period):
            rc.rect(sx, y, thick, h, color)
    else:
        for sy in range(y, y + h - thick + 1, period):
            rc.rect(x, sy, w, thick, color)


def diagonals(rc: RowCanvas, x: int, y: int, w: int, h: int, color: Color, period: int) -> None:
    thick = max(2, period // 2)
    slant = h // 2
    for sx in range(x, x + w - thick - slant + 1, period):
        rc.poly([(sx, y + h), (sx + thick, y + h), (sx + thick + slant, y), (sx + slant, y)], color)


def checker(rc: RowCanvas, x: int, y: int, w: int, h: int, color: Color, size: int) -> None:
    for j in range(h // size):
        for i in range(w // size):
            if (i + j) % 2 == 0:
                rc.rect(x + i * size, y + j * size, size, size, color)


def dots(rc: RowCanvas, x: int, y: int, w: int, h: int, color: Color, size: int) -> None:
    for j in range(h // (2 * size)):
        for i in range(w // (2 * size)):
            shape(rc, "disc", x + 2 * i * size, y + 2 * j * size, size, size, color)


def frame(rc: RowCanvas, x: int, y: int, w: int, h: int, color: Color, thick: int) -> None:
    rc.rect(x, y, w, thick, color)
    rc.rect(x, y + h - thick, w, thick, color)
    rc.rect(x, y, thick, h, color)
    rc.rect(x + w - thick, y, thick, h, color)


def zigzag(rc: RowCanvas, x: int, y: int, w: int, h: int, color: Color, size: int) -> None:
    for i in range(w // size):
        shape(rc, "tri_up", x + i * size, y, size, h, color)


Op = tuple[str, float, float, float, float, str, int]


def paint_cell(rc: RowCanvas, x0: int, w: int, ops: tuple[Op, ...]) -> None:
    h = rc.h
    for kind, fx, fy, fw, fh, tone, arg in ops:
        x, y = x0 + round(fx * w), round(fy * h)
        bw, bh = round(fw * w), round(fh * h)
        color = TONES[tone]
        if kind in SHAPES:
            shape(rc, kind, x, y, bw, bh, color)
        elif kind == "ring":
            ring(rc, x, y, bw, bh, color, arg)
        elif kind == "bars":
            bars(rc, x, y, bw, bh, color, arg // 100, arg % 100)
        elif kind == "vstripes":
            stripes(rc, x, y, bw, bh, color, arg, True)
        elif kind == "hstripes":
            stripes(rc, x, y, bw, bh, color, arg, False)
        elif kind == "diag":
            diagonals(rc, x, y, bw, bh, color, arg)
        elif kind == "checker":
            checker(rc, x, y, bw, bh, color, arg)
        elif kind == "dots":
            dots(rc, x, y, bw, bh, color, arg)
        elif kind == "frame":
            frame(rc, x, y, bw, bh, color, arg)
        elif kind == "zigzag":
            zigzag(rc, x, y, bw, bh, color, arg)
        elif kind == "rect":
            rc.rect(x, y, bw, bh, color)
        else:
            raise ValueError(kind)
    rc.rect(x0, 0, EDGE_PX, h, GROUND)
    rc.rect(x0 + w - EDGE_PX, 0, EDGE_PX, h, GROUND)


def paint_row(rc: RowCanvas, cell_w: int, designs: tuple[tuple[Op, ...], ...], first: int) -> None:
    for k in range(rc.w // cell_w):
        i = first + k
        if i < len(designs):
            paint_cell(rc, k * cell_w, cell_w, designs[i])
