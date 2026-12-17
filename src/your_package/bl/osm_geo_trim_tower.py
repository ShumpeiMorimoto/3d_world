from your_package.bl.osm_geo_edge import DECAL, Edge
from your_package.bl.osm_geo_trim_face import cell_count, fit_cells, trim_rect
from your_package.bl.osm_plan_types import BuildingPlan
from your_package.bl.trim_rows import CURTAIN_H, CURTAIN_ROWS
from your_package.bl.trim_tint import LIFT_PREFIX

MIN_PIECE_M = 0.05


def curtain_row(pitch: float) -> str:
    return next(name for name, max_pitch in CURTAIN_ROWS if pitch <= max_pitch)


def trim_curtain(e: Edge, z0: float, z1: float) -> None:
    plan: BuildingPlan = e.plan
    row = curtain_row(plan.look.mull_pitch)
    tex = fit_cells(row, e.length, e.rng.randrange(cell_count(row)))
    tiers = plan.look.tiers or (plan.wall,)
    for k, color in enumerate(tiers):
        za = max(z0, plan.height * k / len(tiers))
        zb = min(z1, plan.height * (k + 1) / len(tiers))
        z = za
        while zb - z > MIN_PIECE_M:
            piece = min(CURTAIN_H, zb - z)
            trim_rect(
                e,
                0.0,
                e.length,
                z,
                z + piece,
                DECAL,
                row,
                LIFT_PREFIX + color,
                tex,
                (0.0, piece / CURTAIN_H),
            )
            z += piece
