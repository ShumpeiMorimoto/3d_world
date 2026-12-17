from dataclasses import dataclass
from math import hypot

from your_package.osm.elev_field import HeightField
from your_package.osm.elev_poly import inside, resample
from your_package.osm.elev_smooth import gradients
from your_package.osm.types import OsmData

LIMIT = 0.20
NEAR_M = 15.0


@dataclass(frozen=True, slots=True)
class Cluster:
    size: int
    cx: float
    cy: float
    peak: float


def steep_nodes(field: HeightField) -> list[tuple[int, int, float]]:
    g = gradients(list(field.values), field.nx, field.ny, field.step)
    return [
        (i, j, g[j * field.nx + i])
        for j in range(field.ny)
        for i in range(field.nx)
        if g[j * field.nx + i] > LIMIT
    ]


def clusters(field: HeightField, nodes: list[tuple[int, int, float]]) -> list[Cluster]:
    left = {(i, j): g for i, j, g in nodes}
    out: list[Cluster] = []
    while left:
        start = next(iter(left))
        stack = [start]
        members = {start}
        while stack:
            i, j = stack.pop()
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    q = (i + di, j + dj)
                    if q in left and q not in members:
                        members.add(q)
                        stack.append(q)
        pts = [(field.x0 + i * field.step, field.y0 + j * field.step) for i, j in members]
        out.append(
            Cluster(
                len(members),
                sum(p[0] for p in pts) / len(pts),
                sum(p[1] for p in pts) / len(pts),
                max(left[m] for m in members),
            )
        )
        for m in members:
            del left[m]
    return sorted(out, key=lambda c: -c.size)


def _near_polylines(x: float, y: float, lines: list[list[tuple[float, float]]]) -> bool:
    return any(hypot(x - p[0], y - p[1]) <= NEAR_M for ln in lines for p in ln)


def context_rows(field: HeightField, data: OsmData, label: str) -> list[str]:
    """Share of steep nodes (and of all nodes) that lie in buildings / near rails / near bridges."""
    elevated = [resample(list(r.points), 5.0) for r in data.rails if r.bridge]
    ground_rail = [
        resample(list(r.points), 5.0)
        for r in data.rails
        if not r.bridge and not r.tunnel and r.railway not in ("platform", "subway_entrance")
    ]
    bridge_road = [resample(list(r.points), 5.0) for r in data.roads if r.bridge]
    blds = [b.outline for b in data.buildings if not b.is_part]
    steep = {(i, j) for i, j, _ in steep_nodes(field)}
    zones = {
        "in building": lambda x, y: any(inside((x, y), o) for o in blds),
        "near elevated rail": lambda x, y: _near_polylines(x, y, elevated),
        "near ground rail": lambda x, y: _near_polylines(x, y, ground_rail),
        "near road bridge": lambda x, y: _near_polylines(x, y, bridge_road),
    }
    half = data.half_m
    rows = [f"{label}: steep (>{LIMIT * 100:.0f}%) nodes {len(steep)} of {field.nx * field.ny}"]
    for zname, test in zones.items():
        total = hit = 0
        for j in range(field.ny):
            for i in range(field.nx):
                x, y = field.x0 + i * field.step, field.y0 + j * field.step
                if abs(x) > half or abs(y) > half or not test(x, y):
                    continue
                total += 1
                hit += (i, j) in steep
        rows.append(f"  {zname}: {hit}/{total} steep = {100 * hit / max(total, 1):.1f}%")
    return rows
