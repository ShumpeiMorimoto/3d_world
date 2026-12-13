import bpy

from your_package.bl.city_layout import AVENUE_HALF, STREET_HALF, CityPlan
from your_package.bl.kit_library import KitLibrary

LIFT = 0.17
LANE = AVENUE_HALF / 2
CROSS_W = 4.67
CROSS_LEN = 11.42
REACH = 175.0


def _centers(ranges: list[tuple[float, float]], step: float) -> list[float]:
    out = []
    for a, b in ranges:
        c = a + step / 2
        while c + step / 2 <= b + 1e-6:
            out.append(c)
            c += step
    return out


def place_markings(plan: CityPlan, lib: KitLibrary, coll: bpy.types.Collection) -> int:
    ys = sorted(
        {(b.rect.y0, b.rect.y1) for b in plan.blocks if b.nx == 0 and abs(b.rect.y0) < REACH}
    )
    xs = sorted(
        {(b.rect.x0, b.rect.x1) for b in plan.blocks if b.ny == 0 and abs(b.rect.x0) < REACH}
    )
    n = 0
    for y in _centers(ys, 6.0):
        lib.place("Decal_DoubleYellow_Straight", coll, (0.0, y, LIFT), 90.0)
        for x in (-LANE, LANE):
            lib.place("Decal_BrokenLine_Straight", coll, (x, y, LIFT), 90.0)
            n += 1
        n += 1
    for x in _centers(xs, 6.0):
        lib.place("Decal_DoubleYellow_Straight", coll, (x, 0.0, LIFT), 0.0)
        n += 1
    for sy in (1, -1):
        obj = lib.place(
            "Decal_Crosswalk_Wide", coll, (0.0, sy * (STREET_HALF + CROSS_W / 2 + 0.3), LIFT), 90.0
        )
        obj.scale = (1.0, 2 * AVENUE_HALF / CROSS_LEN, 1.0)
    for sx in (1, -1):
        obj = lib.place(
            "Decal_Crosswalk_Wide", coll, (sx * (AVENUE_HALF + CROSS_W / 2 + 0.3), 0.0, LIFT), 0.0
        )
        obj.scale = (1.0, 2 * STREET_HALF / CROSS_LEN, 1.0)
    return n + 4
