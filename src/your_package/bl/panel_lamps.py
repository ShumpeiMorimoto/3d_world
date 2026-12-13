import math

import bpy
from mathutils import Matrix, Vector

from your_package.bl import lights
from your_package.bl.panel_light import (
    CONE_BLEND,
    CONE_DEG,
    DROP,
    PanelLamp,
    panel_intensity,
    spot_watts,
)


def add_panel_lamps(
    prefix: str,
    lamps: list[PanelLamp],
    origin: tuple[float, float, float],
    rot_z_deg: float,
    coll: bpy.types.Collection,
) -> int:
    m = Matrix.Translation(origin) @ Matrix.Rotation(math.radians(rot_z_deg), 4, "Z")
    for i, lamp in enumerate(lamps):
        p = m @ Vector((lamp.u, -lamp.n, lamp.v - DROP))
        watts = spot_watts(panel_intensity(lamp.emitter.strength))
        obj = lights.add_spot(
            f"{prefix}_panel_{i:02d}",
            (p.x, p.y, p.z),
            (p.x, p.y, p.z - 1.0),
            watts,
            lamp.emitter.color,
            CONE_DEG,
            CONE_BLEND,
        )
        obj.hide_render = True
        coll.objects.link(obj)
        bpy.context.scene.collection.objects.unlink(obj)
    return len(lamps)
