from collections.abc import Sequence
from math import hypot

from your_package.bl.osm_geo_buf import MeshBuf, Vec3
from your_package.bl.osm_plan_types import Point

MITER_MAX = 2.0
Z = float | Sequence[float]


def zs_of(z: Z, n: int) -> list[float]:
    return [z] * n if isinstance(z, float | int) else list(z)


def v3(p: Point, z: float) -> Vec3:
    return p[0], p[1], z


def face(buf: MeshBuf, pts: Sequence[Vec3], out: Vec3, color: str) -> None:
    """Add a polygon wound so that its normal points along `out`."""
    nx = ny = nz = 0.0
    for i, (x0, y0, z0) in enumerate(pts):
        x1, y1, z1 = pts[(i + 1) % len(pts)]
        nx += (y0 - y1) * (z0 + z1)
        ny += (z0 - z1) * (x0 + x1)
        nz += (x0 - x1) * (y0 + y1)
    flip = nx * out[0] + ny * out[1] + nz * out[2] < 0
    buf.poly(list(pts)[::-1] if flip else list(pts), color)


def normals(pts: Sequence[Point]) -> list[Point]:
    """Left-hand miter normals (scaled so an offset stays `off` away from both segments)."""
    seg = []
    for a, b in zip(pts, pts[1:], strict=False):
        d = hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        seg.append(((b[0] - a[0]) / d, (b[1] - a[1]) / d))
    out: list[Point] = []
    for i in range(len(pts)):
        prev = seg[max(i - 1, 0)]
        nxt = seg[min(i, len(seg) - 1)]
        nx, ny = -(prev[1] + nxt[1]), prev[0] + nxt[0]
        d = hypot(nx, ny)
        if d < 1e-6:
            out.append((-prev[1], prev[0]))
            continue
        nx, ny = nx / d, ny / d
        cos_half = max(nx * -prev[1] + ny * prev[0], 1.0 / MITER_MAX)
        out.append((nx / cos_half, ny / cos_half))
    return out


def edge(pts: Sequence[Point], nrm: Sequence[Point], off: float | Sequence[float]) -> list[Point]:
    offs = [off] * len(pts) if isinstance(off, float | int) else list(off)
    return [(p[0] + n[0] * o, p[1] + n[1] * o) for p, n, o in zip(pts, nrm, offs, strict=True)]


def band(buf: MeshBuf, left: Sequence[Point], right: Sequence[Point], z: Z, color: str) -> None:
    zz = zs_of(z, len(left))
    for i in range(len(left) - 1):
        face(
            buf,
            [
                v3(left[i], zz[i]),
                v3(left[i + 1], zz[i + 1]),
                v3(right[i + 1], zz[i + 1]),
                v3(right[i], zz[i]),
            ],
            (0.0, 0.0, 1.0),
            color,
        )


def _side(buf: MeshBuf, e: Sequence[Point], sign: float, z0: Z, z1: Z, color: str) -> None:
    lo, hi = zs_of(z0, len(e)), zs_of(z1, len(e))
    for i, (a, b) in enumerate(zip(e, e[1:], strict=False)):
        d = hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        out = (-(b[1] - a[1]) / d * sign, (b[0] - a[0]) / d * sign, 0.0)
        face(buf, [v3(a, lo[i]), v3(b, lo[i + 1]), v3(b, hi[i + 1]), v3(a, hi[i])], out, color)


def slab(
    buf: MeshBuf,
    left: Sequence[Point],
    right: Sequence[Point],
    z0: Z,
    z1: Z,
    top: str,
    side: str,
    bottom: str | None = None,
    caps: tuple[bool, bool] = (False, False),
) -> None:
    band(buf, left, right, z1, top)
    lo, hi = zs_of(z0, len(left)), zs_of(z1, len(left))
    if bottom is not None:
        for i in range(len(left) - 1):
            face(
                buf,
                [
                    v3(left[i], lo[i]),
                    v3(left[i + 1], lo[i + 1]),
                    v3(right[i + 1], lo[i + 1]),
                    v3(right[i], lo[i]),
                ],
                (0.0, 0.0, -1.0),
                bottom,
            )
    _side(buf, left, 1.0, z0, z1, side)
    _side(buf, right, -1.0, z0, z1, side)
    for use, i, j in ((caps[0], 0, 1), (caps[1], -1, -2)):
        if use:
            a, b = left[i], right[i]
            out = (
                a[0] + b[0] - left[j][0] - right[j][0],
                a[1] + b[1] - left[j][1] - right[j][1],
                0.0,
            )
            face(buf, [v3(a, lo[i]), v3(b, lo[i]), v3(b, hi[i]), v3(a, hi[i])], out, side)


def prism(
    buf: MeshBuf,
    cx: float,
    cy: float,
    t: Point,
    along: float,
    cross: float,
    z0: float,
    z1: float,
    top: str,
    side: str,
) -> None:
    """Box centred at (cx, cy); `t` is the unit direction of its `along` side."""
    nx, ny = -t[1], t[0]
    ha, hc = along / 2, cross / 2
    c = [
        (cx - t[0] * ha - nx * hc, cy - t[1] * ha - ny * hc),
        (cx + t[0] * ha - nx * hc, cy + t[1] * ha - ny * hc),
        (cx + t[0] * ha + nx * hc, cy + t[1] * ha + ny * hc),
        (cx - t[0] * ha + nx * hc, cy - t[1] * ha + ny * hc),
    ]
    face(buf, [v3(p, z1) for p in c], (0.0, 0.0, 1.0), top)
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        out = (b[1] - a[1], a[0] - b[0], 0.0)
        face(buf, [v3(a, z0), v3(b, z0), v3(b, z1), v3(a, z1)], out, side)
