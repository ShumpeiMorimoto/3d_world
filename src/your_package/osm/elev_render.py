from math import floor
from pathlib import Path

from your_package.osm.elev_field import HeightField
from your_package.osm.raster import Canvas, Color
from your_package.osm.types import OsmData

M_PER_PX = 0.5
MINOR_M = 2.0
MAJOR_M = 10.0
STOPS: tuple[tuple[float, Color], ...] = (
    (0.0, (70, 110, 190)),
    (0.25, (90, 170, 130)),
    (0.5, (225, 225, 120)),
    (0.75, (225, 160, 80)),
    (1.0, (150, 90, 60)),
)
MINOR_LINE: Color = (95, 70, 55)
MAJOR_LINE: Color = (40, 25, 20)
ROAD_COL: Color = (255, 255, 255)
RAIL_GROUND: Color = (0, 0, 0)
RAIL_BRIDGE: Color = (220, 20, 20)
RAIL_TUNNEL: Color = (120, 120, 120)
MAIN_ROADS = frozenset(
    {"motorway", "trunk", "primary", "secondary", "tertiary", "residential", "unclassified"}
)


def ramp(t: float) -> Color:
    t = min(max(t, 0.0), 1.0)
    for (t0, c0), (t1, c1) in zip(STOPS, STOPS[1:], strict=False):
        if t <= t1:
            u = (t - t0) / (t1 - t0)
            return (
                int(c0[0] + (c1[0] - c0[0]) * u),
                int(c0[1] + (c1[1] - c0[1]) * u),
                int(c0[2] + (c1[2] - c0[2]) * u),
            )
    return STOPS[-1][1]


def render_elev(field: HeightField, data: OsmData, lo: float, hi: float) -> bytes:
    half = (field.nx - 1) * field.step / 2.0
    size = int(2 * half / M_PER_PX)
    cv = Canvas(size, size, (255, 255, 255))
    zs: list[float] = []
    for py in range(size):
        y = field.y0 + (size - 1 - py + 0.5) * M_PER_PX
        for px in range(size):
            zs.append(field.at(field.x0 + (px + 0.5) * M_PER_PX, y))
    for py in range(size):
        for px in range(size):
            z = zs[py * size + px]
            col = ramp((z - lo) / (hi - lo))
            for dx, dy in ((1, 0), (0, 1)):
                qx, qy = px + dx, py + dy
                if qx >= size or qy >= size:
                    continue
                z2 = zs[qy * size + qx]
                if floor(z / MAJOR_M) != floor(z2 / MAJOR_M):
                    col = MAJOR_LINE
                    break
                if floor(z / MINOR_M) != floor(z2 / MINOR_M):
                    col = MINOR_LINE
            off = (py * size + px) * 3
            cv.buf[off : off + 3] = bytes(col)

    def to_px(p: tuple[float, float]) -> tuple[float, float]:
        return ((p[0] - field.x0) / M_PER_PX, (half - p[1]) / M_PER_PX)

    for r in data.roads:
        if r.highway in MAIN_ROADS and not r.bridge and not r.tunnel:
            cv.thick_line([to_px(p) for p in r.points], 2.0, ROAD_COL)
    for rl in data.rails:
        if rl.railway in ("platform", "subway_entrance"):
            continue
        col = RAIL_TUNNEL if rl.tunnel else RAIL_BRIDGE if rl.bridge else RAIL_GROUND
        cv.thick_line([to_px(p) for p in rl.points], 3.0, col)
    cv.disc(to_px((0.0, 0.0)), 5.0, (255, 0, 255))
    legend_y = size - 40
    for k in range(6):
        v = lo + (hi - lo) * k / 5
        x = 20 + k * 90
        cv.rect(x, legend_y, 80, 14, ramp(k / 5))
        cv.label(x, legend_y + 20, f"{v:.0f}", 2, (0, 0, 0), (255, 255, 255))
    return cv.to_png()


def write_elev_png(field: HeightField, data: OsmData, lo: float, hi: float, out: Path) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    path = out / "elev.png"
    path.write_bytes(render_elev(field, data, lo, hi))
    return path
