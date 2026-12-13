import math

import bpy
import numpy as np

from your_package.bl.poly_object import import_joined
from your_package.bl.prop_item import Item
from your_package.bl.tree_lod import build_tree_template

SPECS: dict[str, tuple[str, int]] = {
    "lamp": ("street_lamp_01", 6000),
    "hydrant": ("fire_hydrant", 3000),
    "trash": ("metal_trash_can", 3000),
    "utility_box": ("utility_box_01", 3000),
    "bench": ("modular_street_seating", 5000),
}
BENCH_LENGTH_SCALE = 0.4
TREE_HEIGHT_M = 6.2
TREE_CARDS = 3600
YAW_FIX: dict[str, float] = {"bench": 0.0, "hydrant": 0.0, "trash": 0.0, "utility_box": 0.0}


def _lamp_arm(obj: bpy.types.Object) -> tuple[np.ndarray, np.ndarray]:
    co = np.empty(len(obj.data.vertices) * 3, dtype=np.float32)
    obj.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    top = co[:, 2].max()
    pole = co[co[:, 2] < top * 0.25][:, :2].mean(axis=0)
    head = co[co[:, 2] > top * 0.9][:, :2].mean(axis=0)
    return pole, head - pole


class StreetModels:
    def __init__(self, kinds: set[str]) -> None:
        self.templates = {
            k: import_joined(f"street_{k}", SPECS[k][0], "1k", SPECS[k][1])
            for k in sorted(kinds)
            if k in SPECS
        }
        if "tree" in kinds:
            self.templates["tree"] = build_tree_template("tree_small_02", TREE_CARDS, 3)
        self.counter = 0

    def height(self, kind: str) -> float:
        return float(self.templates[kind].dimensions.z)

    def place(self, item: Item, coll: bpy.types.Collection) -> bpy.types.Object:
        tpl = self.templates[item.kind]
        obj = tpl.copy()
        self.counter += 1
        obj.name = f"{item.kind}_{self.counter:03d}"
        obj.rotation_mode = "XYZ"
        scale = item.scale
        if item.kind == "tree":
            scale *= TREE_HEIGHT_M / float(tpl.dimensions.z)
        sx = BENCH_LENGTH_SCALE if item.kind == "bench" else 1.0
        obj.scale = (scale * sx, scale, scale)
        yaw = item.yaw + YAW_FIX.get(item.kind, 0.0)
        offset = (0.0, 0.0)
        if item.kind == "lamp":
            pole, arm = _lamp_arm(tpl)
            yaw = item.yaw - 90.0 - math.degrees(math.atan2(arm[1], arm[0]))
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            offset = (-(c * pole[0] - s * pole[1]), -(s * pole[0] + c * pole[1]))
        obj.rotation_euler = (0.0, 0.0, math.radians(yaw))
        obj.location = (item.x + offset[0], item.y + offset[1], item.z)
        coll.objects.link(obj)
        return obj
