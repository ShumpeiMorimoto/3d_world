import random

from your_package.bl.osm_plan_geom import bbox, dist_point_segment, point_in_polygon
from your_package.bl.osm_plan_style import ROOF_BOX_SIDE, ROOF_BOX_TOP, STYLES
from your_package.bl.osm_plan_types import Point, RoofBox, Style

EDGE_MARGIN_M = 1.0
TRIES = 24


def _clear(corners: list[Point], poly: tuple[Point, ...]) -> bool:
    n = len(poly)
    for c in corners:
        if not point_in_polygon(c, poly):
            return False
        for i in range(n):
            if dist_point_segment(c, poly[i], poly[(i + 1) % n]) < EDGE_MARGIN_M:
                return False
    return True


def plan_roof_boxes(
    outline: tuple[Point, ...], style: Style, area: float, rng: random.Random
) -> tuple[RoofBox, ...]:
    rule = STYLES[style]
    want = rng.randint(*rule.roof_boxes)
    if area < 40.0:
        want = min(want, 1)
    x0, y0, x1, y1 = bbox(outline)
    placed: list[RoofBox] = []
    for _ in range(want * TRIES):
        if len(placed) >= want:
            break
        w = rng.uniform(*rule.box_size)
        d = rng.uniform(*rule.box_size)
        cx, cy = rng.uniform(x0, x1), rng.uniform(y0, y1)
        corners = [(cx + sx * w / 2, cy + sy * d / 2) for sx in (-1, 1) for sy in (-1, 1)]
        if not _clear(corners, outline):
            continue
        if any(
            abs(cx - b.x) < (w + b.w) / 2 + 0.5 and abs(cy - b.y) < (d + b.d) / 2 + 0.5
            for b in placed
        ):
            continue
        placed.append(
            RoofBox(
                cx,
                cy,
                w,
                d,
                rng.uniform(1.0, 2.4) * (1.6 if style == "tower" else 1.0),
                rng.choice(ROOF_BOX_TOP),
                rng.choice(ROOF_BOX_SIDE),
            )
        )
    return tuple(placed)
