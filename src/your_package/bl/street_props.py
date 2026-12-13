import math
from dataclasses import dataclass

import bpy
import numpy as np

from your_package.bl import assets
from your_package.bl.city_layout import Furniture

PROP_IDS = {
    "lamp": ("street_lamp_01", 5000),
    "hydrant": ("fire_hydrant", 2500),
    "trash": ("metal_trash_can", 2500),
    "utility_box": ("utility_box_01", 2500),
    "bench": ("modular_street_seating", 4000),
}


@dataclass(frozen=True)
class LampHead:
    x: float
    y: float
    z: float


def _lamp_geometry(obj: bpy.types.Object) -> tuple[np.ndarray, np.ndarray, float]:
    co = np.empty(len(obj.data.vertices) * 3, dtype=np.float32)
    obj.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    top = co[:, 2].max()
    pole = co[co[:, 2] < top * 0.25][:, :2].mean(axis=0)
    head = co[co[:, 2] > top * 0.9][:, :2].mean(axis=0)
    return pole, head - pole, float(top)


def place_furniture(items: tuple[Furniture, ...], coll: bpy.types.Collection) -> list[LampHead]:
    templates = {
        kind: assets.import_model(f"city_{kind}", pid, "1k", max_tris=tris)[0].obj
        for kind, (pid, tris) in PROP_IDS.items()
    }
    pole, arm, _ = _lamp_geometry(templates["lamp"])
    arm_deg = math.degrees(math.atan2(arm[1], arm[0]))
    heads: list[LampHead] = []
    for i, f in enumerate(items):
        tpl = templates[f.kind]
        obj = tpl.copy()
        obj.name = f"{f.kind}_{i:03d}"
        obj.rotation_mode = "XYZ"
        yaw = f.rot_deg + 180.0 - arm_deg if f.kind == "lamp" else f.rot_deg
        obj.rotation_euler = (0.0, 0.0, math.radians(yaw))
        offset = (0.0, 0.0)
        if f.kind == "lamp":
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            offset = (-(c * pole[0] - s * pole[1]), -(s * pole[0] + c * pole[1]))
            head = (
                c * (pole[0] + arm[0]) - s * (pole[1] + arm[1]),
                s * (pole[0] + arm[0]) + c * (pole[1] + arm[1]),
            )
            top = _lamp_geometry(tpl)[2]
            heads.append(LampHead(f.x + offset[0] + head[0], f.y + offset[1] + head[1], top * 0.97))
        obj.location = (f.x + offset[0], f.y + offset[1], 0.15)
        coll.objects.link(obj)
    return heads
