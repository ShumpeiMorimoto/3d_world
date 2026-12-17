import math
from dataclasses import dataclass, field

from your_package.bl.coded.check_blank import blank_areas
from your_package.bl.coded.check_richness import richness_metrics
from your_package.bl.coded.spec import Spec
from your_package.bl.coded.style import (
    BASE_TOL,
    BLANK_MAX_AREA,
    BLANK_RANK,
    FINE,
    MIN_FACE_AREA,
    SEG_MIN,
    SIDE_AXIS_COS,
    SIDE_COLOR_AREA,
    SIDE_MIN_COLORS,
    SIDE_MIN_SHARE,
    SIDES,
    SIZE_TOL,
    SIZE_TOL_ABS,
    STYLE,
    SYM_TOL,
    limits,
)

V3 = tuple[float, float, float]


@dataclass
class MeshData:
    verts: list[V3]
    tris: list[tuple[int, int, int]]
    colors: list[int]
    bevels: list[float] = field(default_factory=list)
    segs: list[int] = field(default_factory=list)


@dataclass(frozen=True)
class Result:
    name: str
    ok: bool
    detail: str


def bbox(mesh: MeshData) -> tuple[V3, V3]:
    xs, ys, zs = zip(*mesh.verts, strict=True)
    return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


def check_tris(spec: Spec, mesh: MeshData) -> Result:
    limit = limits(spec.kind, spec.grade).max_tris
    n = len(mesh.tris)
    return Result("tris", n <= limit, f"{n}/{limit}")


def check_colors(spec: Spec, mesh: MeshData) -> Result:
    limit = limits(spec.kind, spec.grade).max_colors
    n = len(set(mesh.colors))
    return Result("colors", n <= limit, f"{n}/{limit}")


def check_size(spec: Spec, mesh: MeshData) -> Result:
    lo, hi = bbox(mesh)
    got = tuple(h - low for low, h in zip(lo, hi, strict=True))
    bad = [
        f"{axis}={g:.2f} want {w:.2f}"
        for axis, g, w in zip("xyz", got, spec.size, strict=True)
        if abs(g - w) > w * SIZE_TOL + SIZE_TOL_ABS
    ]
    return Result("size", not bad, "; ".join(bad) or "ok")


def check_base(spec: Spec, mesh: MeshData) -> Result:
    z = bbox(mesh)[0][2]
    return Result("base_z0", abs(z) <= BASE_TOL, f"min_z={z:.3f}")


def check_bevel(spec: Spec, mesh: MeshData) -> Result:
    floor = limits(spec.kind, spec.grade).min_bevel
    thin = [b for b in mesh.bevels if b < floor - 1e-9]
    return Result("bevel", not thin, f"{len(thin)} below {floor}" if thin else "ok")


def check_segs(spec: Spec, mesh: MeshData) -> Result:
    top = limits(spec.kind, spec.grade).seg_max
    bad = sorted({s for s in mesh.segs if not SEG_MIN <= s <= top})
    return Result("segs", not bad, f"out of {SEG_MIN}-{top}: {bad}" if bad else "ok")


def check_symmetry(spec: Spec, mesh: MeshData) -> Result:
    if not spec.symmetric:
        return Result("symmetry", True, "n/a")
    cell = SYM_TOL * 2
    grid: dict[tuple[int, int, int], list[V3]] = {}
    for v in mesh.verts:
        grid.setdefault((int(v[0] // cell), int(v[1] // cell), int(v[2] // cell)), []).append(v)
    missing = 0
    for x, y, z in mesh.verts:
        cx, cy, cz = int(-x // cell), int(y // cell), int(z // cell)
        found = any(
            abs(-x - p[0]) <= SYM_TOL and abs(y - p[1]) <= SYM_TOL and abs(z - p[2]) <= SYM_TOL
            for dx in (-1, 0, 1)
            for dy in (-1, 0, 1)
            for dz in (-1, 0, 1)
            for p in grid.get((cx + dx, cy + dy, cz + dz), ())
        )
        missing += not found
    return Result("symmetry", missing == 0, f"{missing} unmatched verts")


def _cross(a: V3, b: V3) -> V3:
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _sub(a: V3, b: V3) -> V3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def check_faces(spec: Spec, mesh: MeshData) -> Result:
    parent = list(range(len(mesh.verts)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    degenerate = 0
    volume: dict[int, float] = {}
    for a, b, c in mesh.tris:
        parent[find(b)] = find(a)
        parent[find(c)] = find(a)
    for a, b, c in mesh.tris:
        va, vb, vc = mesh.verts[a], mesh.verts[b], mesh.verts[c]
        n = _cross(_sub(vb, va), _sub(vc, va))
        if math.sqrt(sum(t * t for t in n)) / 2 < MIN_FACE_AREA:
            degenerate += 1
        root = find(a)
        volume[root] = (
            volume.get(root, 0.0) + sum(p * q for p, q in zip(va, _cross(vb, vc), strict=True)) / 6
        )
    flipped = sum(1 for v in volume.values() if v < -1e-9)
    return Result(
        "faces", not (degenerate or flipped), f"{degenerate} degenerate, {flipped} flipped parts"
    )


RAY_EPS = 1e-4


def _covered(mesh: MeshData, point: V3, axis: int, sign: int, skip: int) -> bool:
    u, v = (1, 2) if axis == 0 else (0, 2)
    pu, pv = point[u], point[v]
    for i, (a, b, c) in enumerate(mesh.tris):
        if i == skip:
            continue
        va, vb, vc = mesh.verts[a], mesh.verts[b], mesh.verts[c]
        if max(va[axis], vb[axis], vc[axis]) * sign <= point[axis] * sign + RAY_EPS:
            continue
        det = (vb[u] - va[u]) * (vc[v] - va[v]) - (vc[u] - va[u]) * (vb[v] - va[v])
        if abs(det) < 1e-12:
            continue
        s = ((pu - va[u]) * (vc[v] - va[v]) - (vc[u] - va[u]) * (pv - va[v])) / det
        t = ((vb[u] - va[u]) * (pv - va[v]) - (pu - va[u]) * (vb[v] - va[v])) / det
        if s < -1e-9 or t < -1e-9 or s + t > 1 + 1e-9:
            continue
        depth = va[axis] + s * (vb[axis] - va[axis]) + t * (vc[axis] - va[axis])
        if (depth - point[axis]) * sign > RAY_EPS:
            return True
    return False


def side_shares(mesh: MeshData) -> dict[str, tuple[float, int]]:
    area: dict[str, dict[int, float]] = {side: {} for side in SIDES}
    for i, ((a, b, c), color) in enumerate(zip(mesh.tris, mesh.colors, strict=True)):
        va, vb, vc = mesh.verts[a], mesh.verts[b], mesh.verts[c]
        n = _cross(_sub(vb, va), _sub(vc, va))
        length = math.sqrt(sum(t * t for t in n))
        if length < 1e-12:
            continue
        for side, (dx, dy) in SIDES.items():
            if (n[0] * dx + n[1] * dy) / length < SIDE_AXIS_COS:
                continue
            centre = tuple((p + q + r) / 3 for p, q, r in zip(va, vb, vc, strict=True))
            axis, sign = (0, dx) if dx else (1, dy)
            if not _covered(mesh, centre, axis, sign, i):
                per = area[side]
                per[color] = per.get(color, 0.0) + length / 2
    total: dict[int, float] = {}
    for per in area.values():
        for color, value in per.items():
            total[color] = total.get(color, 0.0) + value
    if not total:
        return {side: (0.0, 0) for side in SIDES}
    main = max(total, key=lambda c: total[c])
    shares = {}
    for side, per in area.items():
        ref = sum(per.values())
        others = [v for color, v in per.items() if color != main]
        big = sum(1 for v in others if v >= SIDE_COLOR_AREA)
        shares[side] = (sum(others) / ref if ref > 0 else 0.0, big)
    return shares


def check_sides(spec: Spec, mesh: MeshData) -> Result:
    if not STYLE[spec.kind].side_checked:
        return Result("sides", True, "n/a")
    shares = side_shares(mesh)
    bare = [
        f"{side}={share:.2f}/{n}c"
        for side, (share, n) in shares.items()
        if share < SIDE_MIN_SHARE or n < SIDE_MIN_COLORS
    ]
    return Result("sides", not bare, f"plain: {', '.join(bare)}" if bare else "ok")


def check_blank(spec: Spec, mesh: MeshData) -> Result:
    if not STYLE[spec.kind].side_checked:
        return Result("blank", True, "n/a")
    areas = sorted(blank_areas(mesh).items(), key=lambda kv: -kv[1])
    plain = [f"{side}={area:.1f}" for side, area in areas if area >= BLANK_MAX_AREA]
    ok = len(plain) < BLANK_RANK
    detail = f"{len(plain)} sides >= {BLANK_MAX_AREA}m2 plain: {', '.join(plain)}"
    return Result("blank", ok, "ok" if ok else detail)


def check_fine(spec: Spec, mesh: MeshData) -> Result:
    if spec.grade == "std":
        return Result("fine", True, "n/a")
    floor = FINE.get(spec.kind)
    if spec.grade != "fine" or floor is None:
        return Result("fine", False, f"no grade {spec.grade!r} for kind {spec.kind}")
    got = richness_metrics(mesh.verts, mesh.tris)
    rows = (
        ("nonaxis", got.nonaxis, floor.min_nonaxis),
        ("feat_edge", got.feat_edge, floor.min_feat_edge),
        ("tiny", got.tiny, floor.min_tiny),
    )
    low = [f"{n}={v:.4g} < {m:g}" for n, v, m in rows if v < m]
    return Result("fine", not low, "; ".join(low) or "ok")


CHECKS = (
    check_tris,
    check_colors,
    check_size,
    check_base,
    check_bevel,
    check_segs,
    check_symmetry,
    check_faces,
    check_sides,
    check_blank,
    check_fine,
)


def check_mesh(spec: Spec, mesh: MeshData) -> list[Result]:
    if not mesh.tris:
        return [Result("empty", False, "no geometry")]
    return [fn(spec, mesh) for fn in CHECKS]
