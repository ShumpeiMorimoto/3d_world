from pathlib import Path

from your_package.osm.raster import Canvas, Color
from your_package.osm.types import Building, OsmData

M_PER_PX = 0.5
BG: Color = (246, 244, 238)
GRID: Color = (222, 220, 212)
UNKNOWN_HEIGHT: Color = (214, 120, 200)
ROAD: Color = (250, 196, 120)
PEDESTRIAN: Color = (150, 205, 150)
RAIL: Color = (40, 40, 40)
RAIL_ELEVATED: Color = (215, 30, 30)
RAIL_TUNNEL: Color = (190, 190, 205)
CROSSING: Color = (0, 0, 0)
TOP_LABELS = 20
HEIGHT_FULL_M = 120.0


def _shade(h: float | None) -> Color:
    if h is None:
        return UNKNOWN_HEIGHT
    t = min(max(h / HEIGHT_FULL_M, 0.0), 1.0)
    return (int(190 - 150 * t), int(205 - 150 * t), int(235 - 120 * t))


def labelled_buildings(data: OsmData) -> list[Building]:
    named = [b for b in data.buildings if b.name and not b.is_part]
    return sorted(named, key=lambda b: -b.area_m2)[:TOP_LABELS]


def render_map(data: OsmData) -> tuple[bytes, str]:
    size = int(2 * data.half_m / M_PER_PX)
    cv = Canvas(size, size, BG)

    def px(p: tuple[float, float]) -> tuple[float, float]:
        return ((p[0] + data.half_m) / M_PER_PX, (data.half_m - p[1]) / M_PER_PX)

    step = int(100 / M_PER_PX)
    for g in range(int(data.half_m % 100 / M_PER_PX), size, step):
        cv.rect(g, 0, 1, size, GRID)
        cv.rect(0, g, size, 1, GRID)
    cv.rect(int(data.half_m / M_PER_PX) - 1, 0, 2, size, (200, 200, 220))
    cv.rect(0, int(data.half_m / M_PER_PX) - 1, size, 2, (200, 200, 220))

    for rl in data.rails:
        if rl.tunnel:
            cv.thick_line([px(p) for p in rl.points], 2.0, RAIL_TUNNEL)
    roads = sorted(data.roads, key=lambda r: (r.layer, r.bridge))
    ground = [r for r in roads if not r.bridge]
    for r in sorted(ground, key=lambda r: not r.is_pedestrian):
        col = PEDESTRIAN if r.is_pedestrian else ROAD
        cv.thick_line([px(p) for p in r.points], r.width_m / M_PER_PX, col)
    for b in sorted(data.buildings, key=lambda b: (b.is_part, b.height_m or 0.0)):
        cv.fill_polygon([px(p) for p in b.outline], _shade(b.height_m))
    for r in (r for r in roads if r.bridge):
        col = PEDESTRIAN if r.is_pedestrian else ROAD
        cv.thick_line([px(p) for p in r.points], r.width_m / M_PER_PX, col)
    for rl in (rl for rl in data.rails if not rl.tunnel):
        col = RAIL_ELEVATED if rl.bridge else RAIL
        cv.thick_line([px(p) for p in rl.points], 3.0, col)
    for c in data.crossings:
        pts = [px(p) for p in c.points]
        if len(pts) == 1:
            cv.disc(pts[0], 2.5, CROSSING)
        else:
            cv.thick_line(pts, 2.0, CROSSING)

    legend = ["no.  name  height_m  area_m2  centroid_xy"]
    for i, b in enumerate(labelled_buildings(data), 1):
        cx, cy = px(b.centroid)
        cv.disc((cx, cy), 3.0, (200, 0, 0))
        cv.label(int(cx) + 5, int(cy) - 5, str(i), 2, (0, 0, 0), (255, 255, 255))
        h = "-" if b.height_m is None else f"{b.height_m:.1f}"
        legend.append(
            f"{i}  {b.name}  {h}  {b.area_m2:.0f}  ({b.centroid[0]:.0f}, {b.centroid[1]:.0f})"
        )
    return cv.to_png(), "\n".join(legend) + "\n"


def write_map(data: OsmData, out_dir: Path) -> None:
    png, legend = render_map(data)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "map.png").write_bytes(png)
    (out_dir / "legend.txt").write_text(legend, encoding="utf-8", newline="\n")
