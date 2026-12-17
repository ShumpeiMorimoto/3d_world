from dataclasses import dataclass

from your_package.osm.elev_field import HeightField
from your_package.osm.elev_poly import inside, resample
from your_package.osm.types import Building, OsmData

GRID_M = 2.0


@dataclass(frozen=True, slots=True)
class Footprint:
    z_min: float
    z_max: float

    @property
    def range_m(self) -> float:
        return self.z_max - self.z_min


def footprint(b: Building, field: HeightField) -> Footprint:
    ring = list(b.outline) + [b.outline[0]]
    pts = resample(ring, GRID_M)
    xs = [p[0] for p in b.outline]
    ys = [p[1] for p in b.outline]
    x = min(xs)
    while x <= max(xs):
        y = min(ys)
        while y <= max(ys):
            if inside((x, y), b.outline):
                pts.append((x, y))
            y += GRID_M
        x += GRID_M
    zs = [field.at(px, py) for px, py in pts]
    return Footprint(min(zs), max(zs))


def whole_buildings(data: OsmData) -> list[Building]:
    return [b for b in data.buildings if not b.is_part]


def landmark_rows(data: OsmData, field: HeightField, names: tuple[str, ...]) -> list[str]:
    rows = ["landmark | z min | z max | range m | height m"]
    for name in names:
        found = [b for b in whole_buildings(data) if b.name == name]
        if not found:
            rows.append(f"{name} | not found")
            continue
        for b in found:
            fp = footprint(b, field)
            h = "-" if b.height_m is None else f"{b.height_m:.0f}"
            rows.append(f"{name} | {fp.z_min:.2f} | {fp.z_max:.2f} | {fp.range_m:.2f} | {h}")
    return rows


def range_distribution(data: OsmData, field: HeightField) -> tuple[list[float], list[str]]:
    ranges = sorted(footprint(b, field).range_m for b in whole_buildings(data))
    n = len(ranges)
    rows = [
        f"buildings {n}: median {ranges[n // 2]:.2f} m, p90 {ranges[int(0.9 * n)]:.2f} m, "
        f"max {ranges[-1]:.2f} m",
        "over 1 m: "
        f"{sum(r > 1 for r in ranges)}, over 2 m: {sum(r > 2 for r in ranges)}, "
        f"over 3 m: {sum(r > 3 for r in ranges)}",
    ]
    return ranges, rows
