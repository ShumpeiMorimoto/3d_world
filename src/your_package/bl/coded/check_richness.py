import math
from dataclasses import dataclass

from your_package.bl.coded.style import AXIS_TOL_DEG, FEAT_MIN_DEG, TINY_EDGE, WELD

V3 = tuple[float, float, float]


@dataclass(frozen=True)
class Richness:
    nonaxis: float
    feat_edge: float
    tiny: float


def _weld(
    verts: list[V3], tris: list[tuple[int, int, int]]
) -> tuple[list[V3], list[tuple[int, int, int]]]:
    ids: dict[tuple[int, int, int], int] = {}
    out: list[V3] = []
    remap: list[int] = []
    for v in verts:
        key = (round(v[0] / WELD), round(v[1] / WELD), round(v[2] / WELD))
        if key not in ids:
            ids[key] = len(out)
            out.append(v)
        remap.append(ids[key])
    return out, [(remap[a], remap[b], remap[c]) for a, b, c in tris]


def _normal_area(a: V3, b: V3, c: V3) -> tuple[V3, float]:
    u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    w = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
    length = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
    if length < 1e-12:
        return (0.0, 0.0, 0.0), 0.0
    return (n[0] / length, n[1] / length, n[2] / length), length / 2


def richness_metrics(verts: list[V3], tris: list[tuple[int, int, int]]) -> Richness:
    """Welded mesh: off-axis area share, sharp edge length per m2, share of faces < 10 cm."""
    pts, tri = _weld(verts, tris)
    normals: list[V3] = []
    areas: list[float] = []
    for a, b, c in tri:
        n, area = _normal_area(pts[a], pts[b], pts[c])
        normals.append(n)
        areas.append(area)
    total = sum(areas)
    if total <= 0:
        return Richness(0.0, 0.0, 0.0)
    axis_cos = math.cos(math.radians(AXIS_TOL_DEG))
    off = sum(a for n, a in zip(normals, areas, strict=True) if max(abs(x) for x in n) < axis_cos)
    tiny = 0.0
    for (a, b, c), area in zip(tri, areas, strict=True):
        longest = max(
            math.dist(pts[a], pts[b]), math.dist(pts[b], pts[c]), math.dist(pts[c], pts[a])
        )
        if longest < TINY_EDGE:
            tiny += area
    owners: dict[tuple[int, int], list[int]] = {}
    for i, (a, b, c) in enumerate(tri):
        for p, q in ((a, b), (b, c), (c, a)):
            if p != q:
                owners.setdefault((min(p, q), max(p, q)), []).append(i)
    cos_feat = math.cos(math.radians(FEAT_MIN_DEG))
    feat = 0.0
    for (p, q), faces in owners.items():
        if len(faces) != 2:
            continue
        n1, n2 = normals[faces[0]], normals[faces[1]]
        if areas[faces[0]] == 0 or areas[faces[1]] == 0:
            continue
        if sum(x * y for x, y in zip(n1, n2, strict=True)) <= cos_feat:
            feat += math.dist(pts[p], pts[q])
    return Richness(off / total, feat / total, tiny / total)
