import random
from dataclasses import replace
from math import hypot

from your_package.bl.osm_plan_assets import BILLBOARDS, BLADES, DIMS
from your_package.bl.osm_plan_crossings import MAIN_HIGHWAYS
from your_package.bl.osm_plan_fine import swapped
from your_package.bl.osm_plan_index import PolygonIndex, SegmentIndex
from your_package.bl.osm_plan_landmark_mounts import plan_landmark_mounts
from your_package.bl.osm_plan_landmarks import LANDMARKS
from your_package.bl.osm_plan_mounts import (
    Occupancy,
    edge_frame,
    footprint,
    hits_roof_box,
    inside_any,
    inside_roof,
    rot_for_front,
    wall_attach,
)
from your_package.bl.osm_plan_style import roof_z
from your_package.bl.osm_plan_types import Attach, BuildingPlan, Point, RoadPlan

GEAR_NAMES = (swapped("roof_tank"), swapped("roof_unit"))
BLADE_REACH_M = 250.0
BLADE_MIN_EDGE_M = 6.0
BLADE_Z_MIN = 3.2
BILLBOARD_H = (15.0, 60.0)
BILLBOARD_NEAR_M = 120.0
BILLBOARD_FAR_M = 350.0
BILLBOARD_P = (0.75, 0.3)
SCREEN_REACH_M = 90.0
SCREEN_FACING = 0.6
SCREEN_MAX = 6
GEAR_REACH_M = 400.0
GEAR_P = 0.35
GEAR_H = (12.0, 60.0)
GEAR_MARGIN_M = 1.0


def _rng(osm_id: int, salt: int) -> random.Random:
    return random.Random(osm_id * 7919 + salt)


def _edges(b: BuildingPlan) -> list[tuple[int, Point, Point, Point, Point, float]]:
    out = []
    n = len(b.outline)
    for i in range(n):
        a, c = b.outline[i], b.outline[(i + 1) % n]
        if hypot(c[0] - a[0], c[1] - a[1]) < 0.1:
            continue
        t, nrm, length = edge_frame(a, c)
        out.append((i, a, c, t, nrm, length))
    return out


def _blades(b: BuildingPlan, polys: PolygonIndex, occ: Occupancy, origin: Point) -> list[Attach]:
    rng = _rng(b.osm_id, 1)
    edges = [e for e in _edges(b) if b.roles[e[0]] == "street" and e[5] >= BLADE_MIN_EDGE_M]
    want = rng.choices([0, 1, 2, 3], [3, 4, 3, 1])[0]
    out: list[Attach] = []
    if not edges:
        return out
    for _ in range(want):
        for _try in range(4):
            _, a, _c, t, nrm, length = rng.choices(edges, [e[5] for e in edges])[0]
            name = rng.choice(BLADES)
            w, d, h = DIMS[name]
            zmax = b.height - h - 0.3
            if zmax < BLADE_Z_MIN:
                continue
            z0 = rng.uniform(BLADE_Z_MIN, zmax)
            at, pts = wall_attach(name, a, nrm, t, rng.uniform(1.2, length - 1.2), z0)
            r = max(w, d) / 2
            if hypot(at.x - origin[0], at.y - origin[1]) > BLADE_REACH_M:
                continue
            if inside_any(pts, polys) or not occ.free(at.x, at.y, r, z0, z0 + h):
                continue
            occ.add(at.x, at.y, r, z0, z0 + h)
            out.append(replace(at, anchor=b.osm_id))
            break
    return out


def _billboard(
    b: BuildingPlan, cars: SegmentIndex, highways: dict[int, str], dist: float, occ: Occupancy
) -> Attach | None:
    rng = _rng(b.osm_id, 2)
    p = BILLBOARD_P[0] if dist <= BILLBOARD_NEAR_M else BILLBOARD_P[1]
    if dist > BILLBOARD_FAR_M or not BILLBOARD_H[0] <= b.height <= BILLBOARD_H[1]:
        return None
    if rng.random() >= p:
        return None
    for _i, a, c, t, nrm, length in sorted(_edges(b), key=lambda e: -e[5]):
        mid = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2)
        near = cars.nearest(mid)
        if b.roles[_i] != "street" or near is None or highways.get(near[3]) not in MAIN_HIGHWAYS:
            continue
        for name in rng.sample(BILLBOARDS, len(BILLBOARDS)):
            w, d, h = DIMS[name]
            if w > length - 2.0:
                continue
            cx = mid[0] - nrm[0] * (d / 2 + 0.5)
            cy = mid[1] - nrm[1] * (d / 2 + 0.5)
            pts = footprint(cx, cy, nrm, w, d) + [
                (cx + t[0] * w * k, cy + t[1] * w * k) for k in (-0.25, 0.0, 0.25)
            ]
            if not inside_roof(pts, b.outline, 0.2) or hits_roof_box(pts, b.roof_boxes, 0.5):
                continue
            z = roof_z(b.height)
            if not occ.free(cx, cy, w / 2, z, z + h):
                continue
            occ.add(cx, cy, w / 2, z, z + h)
            return Attach(name, cx, cy, z, rot_for_front(nrm), anchor=b.osm_id)
    return None


def _screens(
    buildings: list[BuildingPlan], polys: PolygonIndex, occ: Occupancy, origin: Point
) -> list[Attach]:
    cands = []
    for b in buildings:
        for i, a, c, t, nrm, length in _edges(b):
            mx, my = (a[0] + c[0]) / 2, (a[1] + c[1]) / 2
            dist = hypot(origin[0] - mx, origin[1] - my)
            if b.roles[i] == "party" or dist > SCREEN_REACH_M or dist < 5.0:
                continue
            if (nrm[0] * (origin[0] - mx) + nrm[1] * (origin[1] - my)) / dist < SCREEN_FACING:
                continue
            cands.append((dist, b, a, t, nrm, length))
    out: list[Attach] = []
    used: set[int] = set()
    for _dist, b, a, t, nrm, length in sorted(cands, key=lambda c: c[0]):
        if b.osm_id in used or len(out) >= SCREEN_MAX:
            continue
        for name, z0 in (("screen_wide", 5.0), ("screen_tall", 4.5)):
            w, d, h = DIMS[name]
            z0 = max(z0, min(8.0, b.height - h - 0.5)) if name == "screen_wide" else z0
            if length < w + 2.0 or b.height < z0 + h + 0.5:
                continue
            at, pts = wall_attach(name, a, nrm, t, length / 2, z0)
            if inside_any(pts, polys) or not occ.free(at.x, at.y, w / 2, z0, z0 + h):
                continue
            occ.add(at.x, at.y, w / 2, z0, z0 + h)
            out.append(replace(at, anchor=b.osm_id))
            used.add(b.osm_id)
            break
    return out


def _gear(b: BuildingPlan, occ: Occupancy) -> list[Attach]:
    rng = _rng(b.osm_id, 3)
    if rng.random() >= GEAR_P:
        return []
    xs = [p[0] for p in b.outline]
    ys = [p[1] for p in b.outline]
    z = roof_z(b.height)
    for _ in range(8):
        name = rng.choice(GEAR_NAMES)
        w, d, h = DIMS[name]
        rot = rng.choice((0.0, 90.0, 180.0, 270.0))
        fw, fd = (d, w) if rot in (90.0, 270.0) else (w, d)
        x, y = rng.uniform(min(xs), max(xs)), rng.uniform(min(ys), max(ys))
        pts = [(x + sx * fw / 2, y + sy * fd / 2) for sx in (-1, 0, 1) for sy in (-1, 0, 1)]
        if not inside_roof(pts, b.outline, GEAR_MARGIN_M) or hits_roof_box(pts, b.roof_boxes, 0.8):
            continue
        if not occ.free(x, y, max(fw, fd) / 2, z, z + h):
            continue
        occ.add(x, y, max(fw, fd) / 2, z, z + h)
        return [Attach(name, x, y, z, rot, anchor=b.osm_id)]
    return []


def plan_attachments(
    buildings: tuple[BuildingPlan, ...],
    roads: tuple[RoadPlan, ...],
    highways: dict[int, str],
    origin: Point,
) -> list[Attach]:
    drawn = [b for b in buildings if b.drawn]
    polys = PolygonIndex([(b.osm_id, b.outline) for b in drawn])
    cars = SegmentIndex()
    for r in roads:
        if r.kind == "car":
            cars.add_polyline(r.points, r.width / 2, r.osm_id)
    occ = Occupancy()
    out: list[Attach] = []
    plain = [b for b in drawn if not b.landmark]
    for b in drawn:
        if b.landmark and b.name in LANDMARKS:
            out += plan_landmark_mounts(b, LANDMARKS[b.name].mounts, origin)
    out += _screens(plain, polys, occ, origin)
    for b in sorted(plain, key=lambda b: b.osm_id):
        dist = hypot(b.outline[0][0] - origin[0], b.outline[0][1] - origin[1])
        if dist <= BLADE_REACH_M:
            out += _blades(b, polys, occ, origin)
        bb = _billboard(b, cars, highways, dist, occ)
        if bb is not None:
            out.append(bb)
        if b.style != "tower" and GEAR_H[0] <= b.height <= GEAR_H[1] and dist <= GEAR_REACH_M:
            out += _gear(b, occ)
    return out
