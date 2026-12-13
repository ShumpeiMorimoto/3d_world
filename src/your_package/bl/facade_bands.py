from your_package.bl.facade_grid import FacePlan, bay_opening_u, eave_z, face_extent, floor_bounds
from your_package.bl.facade_layers import (
    BELT_OUT,
    COPING_H,
    CORNICE_H,
    CORNICE_OUT,
    CORNICE_STEP_H,
    PARAPET_H,
    PLINTH_H,
    PLINTH_OUT,
    SIGN_BAND,
    SIGN_OUT,
    WALL_BACK,
    WALL_FRONT,
)
from your_package.bl.facade_materials import F_ACCENT, F_FRAME, F_PLINTH, F_WALL
from your_package.bl.facade_prims import Shell

BEVEL = 0.012


def _runs(plan: FacePlan) -> list[tuple[float, float]]:
    lo, hi = face_extent(plan.bays)
    cuts = [bay_opening_u(i) for i, kind in enumerate(plan.ground) if kind == "entrance"]
    out: list[tuple[float, float]] = []
    cursor = lo
    for c0, c1 in cuts:
        out.append((cursor, c0))
        cursor = c1
    out.append((cursor, hi))
    return out


def pier_top(plan: FacePlan) -> float:
    drop = CORNICE_H + CORNICE_STEP_H if plan.cornice else CORNICE_H
    return eave_z(plan.floors) - drop


def piers(kit: Shell, plan: FacePlan, skip: int | None) -> None:
    top = pier_top(plan)
    for k in range(plan.bays + 1):
        if k == skip:
            continue
        u = k * 3.0
        kit.box((u - 0.25, u + 0.25), (WALL_BACK, 0.0), (0.2, top), F_WALL, BEVEL)


def plinth(kit: Shell, plan: FacePlan, corner: bool) -> None:
    runs = _runs(plan)
    for i, (u0, u1) in enumerate(runs):
        end = u1 + (PLINTH_OUT if corner and i == len(runs) - 1 else 0.0)
        kit.box((u0, end), (WALL_FRONT, PLINTH_OUT), (0.0, PLINTH_H), F_PLINTH, BEVEL)


def sign_band(kit: Shell, plan: FacePlan, corner: bool) -> None:
    lo, hi = face_extent(plan.bays)
    ext = SIGN_OUT if corner else 0.0
    kit.box((lo, hi + ext), (WALL_FRONT, SIGN_OUT), SIGN_BAND, F_ACCENT, BEVEL)


def belts(kit: Shell, plan: FacePlan, corner: bool) -> None:
    lo, hi = face_extent(plan.bays)
    ext = BELT_OUT if corner else 0.0
    kit.box(
        (lo, hi + ext), (WALL_FRONT, BELT_OUT), (SIGN_BAND[1], SIGN_BAND[1] + 0.35), F_WALL, BEVEL
    )
    for _, top in floor_bounds(plan.floors)[1:-1]:
        kit.box((lo, hi + ext), (WALL_FRONT, BELT_OUT), (top - 0.15, top + 0.2), F_WALL, BEVEL)


def cornice(kit: Shell, plan: FacePlan, corner: bool) -> None:
    lo, hi = face_extent(plan.bays)
    ext = CORNICE_OUT if corner else 0.0
    eave = eave_z(plan.floors)
    if plan.cornice:
        kit.box(
            (lo, hi + (0.15 if corner else 0.0)),
            (WALL_FRONT, 0.15),
            (eave - CORNICE_H - CORNICE_STEP_H, eave - CORNICE_H),
            F_WALL,
            BEVEL,
        )
        kit.box((lo, hi + ext), (WALL_FRONT, CORNICE_OUT), (eave - CORNICE_H, eave), F_WALL, BEVEL)
    else:
        ext = BELT_OUT if corner else 0.0
        kit.box((lo, hi + ext), (WALL_FRONT, BELT_OUT), (eave - CORNICE_H, eave), F_WALL, BEVEL)
    top = eave + PARAPET_H
    kit.box(
        (lo, hi + (0.02 if corner else 0.0)),
        (WALL_BACK - 0.02, 0.02),
        (top, top + COPING_H),
        F_FRAME,
        0.008,
    )


def corner_pier(kit: Shell, plan: FacePlan, u0: float, u1: float) -> None:
    kit.box(
        (u0, u1),
        (WALL_BACK, PLINTH_OUT),
        (0.0, pier_top(plan)),
        F_ACCENT,
        BEVEL,
    )
