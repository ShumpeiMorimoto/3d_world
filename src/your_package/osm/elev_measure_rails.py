from collections import defaultdict
from math import hypot

from your_package.osm.elev_field import HeightField
from your_package.osm.elev_poly import Point, chain, clip_to_square, length, resample
from your_package.osm.elev_profile import profile
from your_package.osm.types import OsmData

SIDE_M = 20.0


def _relief(line: list[Point], field: HeightField) -> float:
    """Mean of centre height minus both sides at 20 m; negative = cutting, positive = bank."""
    pts = resample(line, 5.0)
    acc: list[float] = []
    for a, b, c in zip(pts, pts[1:], pts[2:], strict=False):
        dx, dy = c[0] - a[0], c[1] - a[1]
        d = hypot(dx, dy)
        if d < 1e-6:
            continue
        nx, ny = -dy / d * SIDE_M, dx / d * SIDE_M
        side = (field.at(b[0] + nx, b[1] + ny) + field.at(b[0] - nx, b[1] - ny)) / 2
        acc.append(field.at(*b) - side)
    return sum(acc) / len(acc) if acc else 0.0


def rail_rows(data: OsmData, smooth: HeightField, raw: HeightField) -> list[str]:
    rows = [
        "line (kind) | ways | chain m | z start -> end | z min..max | max10m % | "
        "relief vs +-20m side (smooth / raw)"
    ]
    groups: dict[tuple[str, str], list[list[Point]]] = defaultdict(list)
    for rl in data.rails:
        if rl.railway in ("platform", "subway_entrance") or rl.tunnel:
            continue
        kind = "elevated" if rl.bridge else "ground"
        clipped = clip_to_square(list(rl.points), data.half_m)
        if len(clipped) >= 2:
            groups[(rl.name or "(unnamed)", kind)].append(clipped)
    for (name, kind), ways in sorted(groups.items()):
        line = chain(ways)
        if length(line) < 20:
            continue
        ps = profile(line, smooth)
        rows.append(
            f"{name} ({kind}) | {len(ways)} | {ps.length_m:.0f} | "
            f"{ps.z_start:.1f} -> {ps.z_end:.1f} | {ps.z_min:.1f}..{ps.z_max:.1f} | "
            f"{100 * ps.max_slope:.1f} | {_relief(line, smooth):+.2f} / {_relief(line, raw):+.2f}"
        )
    return rows
