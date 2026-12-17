from dataclasses import replace
from math import atan2, degrees, hypot

from your_package.bl.osm_plan_assets import DIMS
from your_package.bl.osm_plan_geom import dist_point_segment, point_in_polygon
from your_package.bl.osm_plan_landmarks import Mount
from your_package.bl.osm_plan_mounts import (
    edge_clearance,
    edge_frame,
    footprint,
    inside_roof,
    wall_attach,
)
from your_package.bl.osm_plan_style import roof_z
from your_package.bl.osm_plan_types import Attach, BuildingPlan, Point

MIN_SCALE = 0.5
CANOPY_EXIT = (47.0, -31.0)
TIP_CLEARANCE_M = 2.0
PLAZA = (10.0, -30.0)
CHAIN_DEVIATION_M = 1.6


def _wall_to_origin(b: BuildingPlan, asset: str, origin: Point) -> Attach | None:
    w = DIMS[asset][0]
    best: tuple[float, int] | None = None
    n = len(b.outline)
    for i in range(n):
        if b.roles[i] == "party":
            continue
        a, c = b.outline[i], b.outline[(i + 1) % n]
        _, nrm, length = edge_frame(a, c)
        mx, my = (a[0] + c[0]) / 2, (a[1] + c[1]) / 2
        dist = hypot(origin[0] - mx, origin[1] - my) or 1.0
        score = (nrm[0] * (origin[0] - mx) + nrm[1] * (origin[1] - my)) / dist
        if length >= w * MIN_SCALE + 1.0 and (best is None or score > best[0]):
            best = (score, i)
    if best is None:
        return None
    a, c = b.outline[best[1]], b.outline[(best[1] + 1) % n]
    t, nrm, length = edge_frame(a, c)
    scale = min(1.0, (length - 1.0) / w)
    return wall_attach(asset, a, nrm, t, length / 2, 0.3, scale)[0]


def _chains(b: BuildingPlan) -> list[tuple[Point, Point, tuple[Point, ...]]]:
    n = len(b.outline)
    out: list[tuple[Point, Point, tuple[Point, ...]]] = []
    for i in range(n):
        if b.roles[i] == "party":
            continue
        pts = [b.outline[i], b.outline[(i + 1) % n]]
        out.append((pts[0], pts[1], tuple(pts)))
        for k in range(1, 4):
            if b.roles[(i + k) % n] == "party":
                break
            pts.append(b.outline[(i + k + 1) % n])
            a, c = pts[0], pts[-1]
            if hypot(c[0] - a[0], c[1] - a[1]) < 1.0:
                break
            if max(dist_point_segment(p, a, c) for p in pts) > CHAIN_DEVIATION_M:
                break
            out.append((a, c, tuple(pts)))
    return out


def _widest_face(b: BuildingPlan, asset: str, target: Point) -> Attach | None:
    w = DIMS[asset][0]
    best: tuple[float, Point, Point, tuple[Point, ...]] | None = None
    for a, c, pts in _chains(b):
        _, nrm, length = edge_frame(a, c)
        mx, my = (a[0] + c[0]) / 2, (a[1] + c[1]) / 2
        dist = hypot(target[0] - mx, target[1] - my) or 1.0
        facing = (nrm[0] * (target[0] - mx) + nrm[1] * (target[1] - my)) / dist
        score = min(length, w) * facing
        if facing > 0.0 and length >= w * MIN_SCALE + 1.0 and (best is None or score > best[0]):
            best = (score, a, c, pts)
    if best is None:
        return None
    _, a, c, pts = best
    t, nrm, length = edge_frame(a, c)
    out = max(((p[0] - a[0]) * nrm[0] + (p[1] - a[1]) * nrm[1]) for p in pts)
    base = (a[0] + nrm[0] * max(out, 0.0), a[1] + nrm[1] * max(out, 0.0))
    scale = min(1.0, (length - 1.0) / w)
    return wall_attach(asset, base, nrm, t, length / 2, 0.3, scale)[0]


def _tip_east(b: BuildingPlan, asset: str) -> Attach | None:
    xs = [p[0] for p in b.outline]
    ys = [p[1] for p in b.outline]
    best: Point | None = None
    for xi in range(int(min(xs)), int(max(xs)) + 1):
        for yi in range(int(min(ys)), int(max(ys)) + 1):
            p = (float(xi), float(yi))
            ok = point_in_polygon(p, b.outline) and edge_clearance(p, b.outline) >= TIP_CLEARANCE_M
            if ok and (best is None or p[0] > best[0]):
                best = p
    return Attach(asset, best[0], best[1], 0.0, 0.0) if best else None


def _corner_to_origin(b: BuildingPlan, asset: str, origin: Point) -> Attach | None:
    v = min(b.outline, key=lambda p: hypot(p[0] - origin[0], p[1] - origin[1]))
    tx, ty = origin[0] - v[0], origin[1] - v[1]
    return Attach(asset, v[0], v[1], 0.0, degrees(atan2(tx, -ty)))


def _roof_fit(b: BuildingPlan, asset: str) -> Attach | None:
    w, d, _ = DIMS[asset]
    xs = [p[0] for p in b.outline]
    ys = [p[1] for p in b.outline]
    cx = sum(xs) / len(xs)
    cy = sum(ys) / len(ys)
    n = len(b.outline)
    best: tuple[float, Attach] | None = None
    for i in range(n):
        a, c = b.outline[i], b.outline[(i + 1) % n]
        if hypot(c[0] - a[0], c[1] - a[1]) < 3.0:
            continue
        t, nrm, _ = edge_frame(a, c)
        rot = degrees(atan2(nrm[0], -nrm[1]))
        for scale in (1.0, 0.85, 0.7, 0.55):
            found = _search(
                b, (cx, cy), nrm, w * scale, d * scale, min(xs), max(xs), min(ys), max(ys)
            )
            if found is None:
                continue
            dist = hypot(found[0] - cx, found[1] - cy)
            score = scale * 1000 - dist
            if best is None or score > best[0]:
                best = (score, Attach(asset, found[0], found[1], roof_z(b.height), rot, scale))
            break
    return best[1] if best else None


def _search(
    b: BuildingPlan,
    centre: Point,
    n: Point,
    w: float,
    d: float,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
) -> Point | None:
    found: Point | None = None
    best = 1e9
    x = x0
    while x <= x1:
        y = y0
        while y <= y1:
            dist = hypot(x - centre[0], y - centre[1])
            if dist < best and inside_roof(footprint(x, y, n, w, d), b.outline, 0.3):
                found, best = (x, y), dist
            y += 2.0
        x += 2.0
    return found


def _west_edge(b: BuildingPlan, asset: str) -> Attach | None:
    w = DIMS[asset][0]
    n = len(b.outline)
    best: tuple[float, int, float] | None = None
    for i in range(n):
        a, c = b.outline[i], b.outline[(i + 1) % n]
        _, nrm, length = edge_frame(a, c) if hypot(c[0] - a[0], c[1] - a[1]) > 0.1 else (a, a, 0.0)
        if length < w * MIN_SCALE + 1.0 or nrm[0] > -0.5:
            continue
        mx, my = (a[0] + c[0]) / 2, (a[1] + c[1]) / 2
        dist = hypot(CANOPY_EXIT[0] - mx, CANOPY_EXIT[1] - my)
        if best is None or dist < best[0]:
            best = (dist, i, length)
    if best is None:
        return None
    a, c = b.outline[best[1]], b.outline[(best[1] + 1) % n]
    t, nrm, length = edge_frame(a, c)
    scale = min(1.0, (length - 1.0) / w)
    u = (CANOPY_EXIT[0] - a[0]) * t[0] + (CANOPY_EXIT[1] - a[1]) * t[1]
    half = w * scale / 2 + 0.5
    u = max(half, min(length - half, u))
    return wall_attach(asset, a, nrm, t, u, 0.0, scale)[0]


def plan_landmark_mounts(b: BuildingPlan, mounts: tuple[Mount, ...], origin: Point) -> list[Attach]:
    out: list[Attach] = []
    for m in mounts:
        if m.rule == "wall_to_origin":
            got = _wall_to_origin(b, m.asset, origin)
        elif m.rule == "wall_to_plaza":
            got = _widest_face(b, m.asset, PLAZA)
        elif m.rule == "tip_east":
            got = _tip_east(b, m.asset)
        elif m.rule == "corner_to_origin":
            got = _corner_to_origin(b, m.asset, origin)
        elif m.rule == "roof_fit":
            got = _roof_fit(b, m.asset)
        else:
            got = _west_edge(b, m.asset)
        if got is not None:
            out.append(replace(got, anchor=b.osm_id))
    return out
