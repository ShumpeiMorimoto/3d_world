import random

from your_package.bl.osm_geo_edge import CORNICE_H, DECAL, Edge, floor_split
from your_package.bl.osm_geo_trim_face import cell_count, fit_cells, trim_rect, wall_segments
from your_package.bl.osm_geo_trim_glass import glass_tint
from your_package.bl.osm_plan_style import BELT
from your_package.bl.osm_plan_types import BuildingPlan
from your_package.bl.trim_rows import ROWS, WALL_ROWS, WINDOW_ROWS

WINDOW_SIDE_M = 0.6
SILL_M = 0.9
HEAD_M = 0.6
PLAIN_BAND = (0.3, 0.7)
FAR_ROW = "wall_paint"
FULL_SEG_RATIO = 0.8
STYLE_WALL_ROW = {"low_roof": "wall_tile"}
WALL_STYLES = frozenset({"zakkyo", "low_roof"})


def trim_applies(plan: BuildingPlan) -> bool:
    return plan.style in WALL_STYLES


def wall_row(plan: BuildingPlan) -> str:
    fixed = STYLE_WALL_ROW.get(plan.style)
    return fixed or random.Random(plan.seed * 7 + 3).choice(WALL_ROWS)


def window_row(plan: BuildingPlan) -> str:
    return random.Random(plan.seed * 11 + 5).choice(WINDOW_ROWS)


def _wall_levels(e: Edge) -> list[tuple[float, float]]:
    g, fh, upper = floor_split(e)
    spans = [(0.0, g)]
    spans.extend((g + f * fh, g + (f + 1) * fh) for f in range(upper))
    spans.append((e.roof_z, e.top))
    return spans


def tier_color(plan: BuildingPlan, z: float) -> str:
    tiers = plan.look.tiers or (plan.wall,)
    return tiers[min(len(tiers) - 1, int(z / plan.height * len(tiers)))]


def trim_walls(e: Edge) -> None:
    plan = e.plan
    tex0 = random.Random(plan.seed * 13 + 1).uniform(0.0, ROWS[FAR_ROW].span_m)
    tex = (tex0, tex0 + e.length)
    if not e.near:
        tiers = plan.look.tiers or (plan.wall,)
        for k, color in enumerate(tiers):
            z0, z1 = e.top * k / len(tiers), e.top * (k + 1) / len(tiers)
            trim_rect(e, 0.0, e.length, z0, z1, 0.0, FAR_ROW, color, tex, PLAIN_BAND)
        return
    row = wall_row(plan)
    height_m = ROWS[row].height_m
    for a, b in _wall_levels(e):
        for z0, z1 in wall_segments(a, b):
            ratio = (z1 - z0) / height_m
            v0 = 0.0 if ratio >= FULL_SEG_RATIO else 1.0 - ratio
            color = tier_color(plan, (z0 + z1) / 2)
            trim_rect(e, 0.0, e.length, z0, z1, 0.0, row, color, tex, (v0, 1.0))


def trim_window_rows(e: Edge) -> None:
    g, fh, upper = floor_split(e)
    row = window_row(e.plan)
    tint = glass_tint(e.plan)
    for f in range(upper):
        z0 = g + f * fh
        e.rect(0.0, e.length, z0, z0 + CORNICE_H, DECAL, BELT)
        if fh < 2.2 or e.length < 2.4:
            continue
        lo, hi = WINDOW_SIDE_M, e.length - WINDOW_SIDE_M
        tex = fit_cells(row, hi - lo, e.rng.randrange(cell_count(row)))
        trim_rect(e, lo, hi, z0 + SILL_M, z0 + fh - HEAD_M, DECAL, row, tint, tex)
