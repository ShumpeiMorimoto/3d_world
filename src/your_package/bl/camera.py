import bpy
import mathutils


def add_camera(
    name: str,
    location: tuple[float, float, float],
    target: tuple[float, float, float],
    lens_mm: float = 28.0,
    shift_y: float = 0.0,
) -> bpy.types.Object:
    data = bpy.data.cameras.new(name)
    data.lens = lens_mm
    data.shift_y = shift_y
    data.clip_start = 0.1
    data.clip_end = 1000.0
    obj = bpy.data.objects.new(name, data)
    direction = mathutils.Vector(target) - mathutils.Vector(location)
    obj.location = location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(obj)
    return obj
