import sys

import bpy

from your_package.bl.prop_item import COLLIDE, FOOT
from your_package.bl.prop_library import PropLibrary
from your_package.bl.props_layout import PropPlan
from your_package.bl.street_models import StreetModels
from your_package.bl.street_parts import build_bollards, build_tree_pits, collision_box

ROOF_AC_SCALE = 2.6
AI_KINDS = frozenset(
    {
        "vending_machine",
        "a_frame_sign",
        "crate_stack",
        "trash_bags",
        "traffic_cone",
        "wall_lamp",
        "ac_unit",
        "planter",
        "postbox",
        "car_sedan",
        "car_van",
        "roof_ac",
    }
)
COL_HEIGHT = {
    "tree": 3.0,
    "lamp": 4.0,
    "bench": 0.9,
    "hydrant": 0.7,
    "bollard": 0.8,
}


def _height(kind: str, lib: PropLibrary, scale: float) -> float:
    if kind in COL_HEIGHT:
        return COL_HEIGHT[kind]
    return lib.height("ac_unit" if kind == "roof_ac" else kind, scale)


def place_props(plan: PropPlan, coll: bpy.types.Collection) -> dict[str, int]:
    lib = PropLibrary()
    models = StreetModels({i.kind for i in plan.items})
    counts: dict[str, int] = {}
    for it in plan.items:
        obj: bpy.types.Object | None
        if it.kind in AI_KINDS:
            roof = it.kind == "roof_ac"
            obj = lib.place(
                "ac_unit" if roof else it.kind, coll, it, ROOF_AC_SCALE if roof else 1.0
            )
        elif it.kind == "bollard":
            obj = None
        else:
            obj = models.place(it, coll)
        if obj is None and it.kind != "bollard":
            continue
        counts[it.kind] = counts.get(it.kind, 0) + 1
        if it.kind in COLLIDE and it.level == "ground":
            w, d = FOOT[it.kind]
            h = _height(it.kind, lib, it.scale)
            sw, sd = (0.5, 0.5) if it.kind == "tree" else (w * it.scale, d * it.scale)
            if it.kind == "lamp":
                sw = sd = 0.25
            collision_box(f"{it.kind}{counts[it.kind]:03d}", coll, it.x, it.y, sw, sd, h, it.yaw)
    build_tree_pits([i for i in plan.items if i.kind == "tree"], coll)
    build_bollards([i for i in plan.items if i.kind == "bollard"], coll)
    print(f"[props] placed {counts}", file=sys.stderr)
    return counts
