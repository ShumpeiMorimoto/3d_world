from collections.abc import Callable
from math import ceil, hypot

from your_package.bl.osm_geo_buf import MeshBuf, Vec3
from your_package.bl.osm_ground import Ground

MAX_EDGE_M = 6.0
MIN_EDGE_M = 1.5
DEFLECTION_M = 0.008
PROBES = (0.25, 0.5, 0.75)


def _lerp(a: Vec3, b: Vec3, t: float) -> Vec3:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def _dist(a: Vec3, b: Vec3) -> float:
    return hypot(b[0] - a[0], b[1] - a[1])


def _grid(p: list[Vec3], max_edge: float) -> list[list[Vec3]]:
    nu = max(1, ceil(_dist(p[0], p[1]) / max_edge - 1e-9))
    nv = max(1, ceil(_dist(p[1], p[2]) / max_edge - 1e-9))
    rows = []
    for j in range(nv + 1):
        v = j / nv
        left, right = _lerp(p[0], p[3], v), _lerp(p[1], p[2], v)
        rows.append([_lerp(left, right, i / nu) for i in range(nu + 1)])
    return [
        [rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]]
        for j in range(nv)
        for i in range(nu)
    ]


def _split_tri(t: list[Vec3], max_edge: float) -> list[list[Vec3]]:
    edges = [(_dist(t[k], t[(k + 1) % 3]), k) for k in range(3)]
    longest, k = max(edges)
    if longest <= max_edge:
        return [t]
    a, b, c = t[k], t[(k + 1) % 3], t[(k + 2) % 3]
    m = _lerp(a, b, 0.5)
    return _split_tri([a, m, c], max_edge) + _split_tri([m, b, c], max_edge)


def _fan(p: list[Vec3], max_edge: float) -> list[list[Vec3]]:
    n = len(p)
    if n == 3:
        return _split_tri(p, max_edge)
    c = (sum(v[0] for v in p) / n, sum(v[1] for v in p) / n, sum(v[2] for v in p) / n)
    out: list[list[Vec3]] = []
    for k in range(n):
        out += _split_tri([c, p[k], p[(k + 1) % n]], max_edge)
    return out


def split_face(p: list[Vec3], max_edge: float = MAX_EDGE_M) -> list[list[Vec3]]:
    return _grid(p, max_edge) if len(p) == 4 else _fan(p, max_edge)


def deflection(a: Vec3, b: Vec3, ground: Ground) -> float:
    ga, gb = ground(a[0], a[1]), ground(b[0], b[1])
    return max(
        abs(ground(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) - (ga + (gb - ga) * t))
        for t in PROBES
    )


def _refine(piece: list[Vec3], bad: Callable[[Vec3, Vec3], bool]) -> list[list[Vec3]]:
    n = len(piece)
    if n == 4:
        p = piece
        u = bad(p[0], p[1]) or bad(p[3], p[2])
        v = bad(p[1], p[2]) or bad(p[0], p[3])
        if u:
            a, b = _lerp(p[0], p[1], 0.5), _lerp(p[3], p[2], 0.5)
            halves = [[p[0], a, b, p[3]], [a, p[1], p[2], b]]
        elif v:
            a, b = _lerp(p[1], p[2], 0.5), _lerp(p[0], p[3], 0.5)
            halves = [[p[0], p[1], a, b], [b, a, p[2], p[3]]]
        else:
            return [p]
        return [q for h in halves for q in _refine(h, bad)]
    edges = [(_dist(piece[k], piece[(k + 1) % n]), k) for k in range(n)]
    cands = [(d, k) for d, k in edges if bad(piece[k], piece[(k + 1) % n])]
    if n != 3 or not cands:
        return [piece]
    _, k = max(cands)
    a, b, c = piece[k], piece[(k + 1) % 3], piece[(k + 2) % 3]
    m = _lerp(a, b, 0.5)
    return _refine([a, m, c], bad) + _refine([m, b, c], bad)


def drape(
    buf: MeshBuf,
    ground: Ground,
    max_edge: float = MAX_EDGE_M,
    tolerance: float = DEFLECTION_M,
    min_edge: float = MIN_EDGE_M,
) -> None:
    if ground.flat:
        return

    def bad(a: Vec3, b: Vec3) -> bool:
        return _dist(a, b) > min_edge and deflection(a, b, ground) > tolerance

    old_verts, old_faces, old_colors = buf.verts, buf.faces, buf.colors
    buf.verts, buf.faces, buf.colors = [], [], []
    for face, color in zip(old_faces, old_colors, strict=True):
        for piece in split_face([old_verts[i] for i in face], max_edge):
            for part in _refine(piece, bad):
                buf.poly([(x, y, z + ground(x, y)) for x, y, z in part], color)
