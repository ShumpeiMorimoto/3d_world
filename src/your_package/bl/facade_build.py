import random

import bpy

from your_package.bl import facade_bands as bands
from your_package.bl import facade_entrance as entrance
from your_package.bl import facade_windows as windows
from your_package.bl.facade_grid import (
    FacePlan,
    bay_opening_u,
    eave_z,
    face_extent,
    openings,
    room_depth,
)
from your_package.bl.facade_layers import PARAPET_H, WALL_BACK, WALL_FRONT
from your_package.bl.facade_materials import (
    F_GLASS,
    F_GLASS_SHOP,
    F_GLASS_THIN,
    F_INFILL,
    FacadeMaterials,
)
from your_package.bl.facade_panels import split_panels, vary_infill
from your_package.bl.facade_prims import Shell, smooth_by_angle, to_world
from your_package.bl.facade_rooms import furnish
from your_package.bl.facade_wall import cut_and_bevel
from your_package.bl.mesh_kit import to_object
from your_package.bl.panel_lamps import add_panel_lamps
from your_package.bl.panel_light import PanelLamp

Placement = tuple[tuple[float, float, float], float]


def _row(plan: FacePlan, floor: int) -> tuple[str, ...]:
    return plan.ground if floor == 0 else plan.upper[floor - 1]


def _dress_bay(
    kit: Shell,
    rooms: list[tuple[str, Shell]],
    lamps: list[PanelLamp],
    cut: Shell,
    kind: str,
    floor: int,
    bay: int,
    plan: FacePlan,
    rng: random.Random,
) -> None:
    ops = openings(kind, floor, bay)
    for op in ops:
        windows.cut_opening(cut, op)
        if kind == "entrance":
            entrance.alcove(kit, op)
            entrance.door_assembly(kit, op)
            entrance.canopy(kit, op)
            continue
        door_c = (op.u0 + op.u1) / 2
        marks = [door_c - windows.DOOR_HALF, door_c + windows.DOOR_HALF]
        look = windows.plan_dressing(rng)
        glass = F_GLASS_SHOP if floor == 0 else (F_GLASS_THIN if look.bright else F_GLASS)
        windows.frame_grid(kit, op, marks if kind == "shop_door" else None, glass)
        if floor > 0:
            windows.sill(kit, op)
            if op.parapet:
                windows.spandrel_panel(kit, op)
            windows.dressing(kit, op, look)
        elif kind == "shop_door":
            windows.door_leaf(kit, (op.u0 + op.u1) / 2, op.v0)
    if ops:
        u0 = bay_opening_u(bay)[0] - 0.25
        shop = floor == 0 and kind in ("shop", "shop_door")
        depth = room_depth(plan, bay, floor)
        parts, bay_lamps = furnish(floor, u0, depth, rng, shop, floor == 0 and kind == "entrance")
        lamps.extend(bay_lamps)
        rooms.extend((f"room_{floor}_{bay}_{name}", shell) for name, shell in parts.items())


def build_face(
    plan: FacePlan,
    placement: Placement,
    mats: FacadeMaterials,
    coll: bpy.types.Collection,
    seed: int,
    corner: bool,
    prefix: str = "",
) -> list[bpy.types.Object]:
    rng = random.Random(seed)
    wall, cut, kit = Shell(), Shell(), Shell()
    rooms: list[tuple[str, Shell]] = []
    lamps: list[PanelLamp] = []
    lo, hi = face_extent(plan.bays)
    wall.box((lo, hi), (WALL_BACK, WALL_FRONT), (0.0, eave_z(plan.floors) + PARAPET_H), F_INFILL)
    for floor in range(plan.floors):
        for bay, kind in enumerate(_row(plan, floor)):
            _dress_bay(kit, rooms, lamps, cut, kind, floor, bay, plan, rng)
    corner_k = None
    if plan.corner_end is not None:
        corner_k = plan.bays if plan.corner_end == plan.bays - 1 else 0
        c = corner_k * 3.0
        bands.corner_pier(kit, plan, c - 0.25, c + 0.25 + (0.06 if corner_k else 0.0))
    bands.piers(kit, plan, corner_k)
    bands.plinth(kit, plan, corner)
    if any(k != "blank" for k in plan.ground):
        bands.sign_band(kit, plan, corner)
    bands.belts(kit, plan, corner)
    bands.cornice(kit, plan, corner)
    wall_bm = cut_and_bevel(wall.bm, cut.bm)
    split_panels(wall_bm, plan)
    vary_infill(wall_bm, plan, seed)
    wall.bm.free()
    cut.bm.free()
    out = []
    for suffix, bm, tile in (
        ("wall", wall_bm, mats.facade_tile),
        ("kit", kit.bm, mats.facade_tile),
        *((name, room.bm, None) for name, room in rooms),
    ):
        if not bm.verts:
            bm.free()
            continue
        bm.normal_update()
        smooth_by_angle(bm)
        to_world(bm, placement[0], placement[1])
        bm.normal_update()
        out.append(to_object(f"{prefix}{plan.name}_{suffix}", bm, mats.facade, coll, tile))
    add_panel_lamps(f"{prefix}{plan.name}", lamps, placement[0], placement[1], coll)
    return out
