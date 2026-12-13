import math

import bpy

from your_package.bl.world_api import PlayerStart


def add_player_start(start: PlayerStart) -> bpy.types.Object:
    obj = bpy.data.objects.new("PlayerStart", None)
    obj.empty_display_type = "ARROWS"
    obj.location = start.position
    dx = start.look_at[0] - start.position[0]
    dy = start.look_at[1] - start.position[1]
    obj.rotation_euler = (0.0, 0.0, math.atan2(-dx, dy))
    bpy.context.scene.collection.objects.link(obj)
    return obj
