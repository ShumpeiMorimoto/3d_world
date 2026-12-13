import math

import bpy
import mathutils

Color = tuple[float, float, float]


def _link(
    name: str, data: bpy.types.Light, location: tuple[float, float, float]
) -> bpy.types.Object:
    obj = bpy.data.objects.new(name, data)
    obj.location = location
    bpy.context.scene.collection.objects.link(obj)
    return obj


def add_point(
    name: str, location: tuple[float, float, float], watts: float, color: Color, radius: float = 0.1
) -> bpy.types.Object:
    data = bpy.data.lights.new(name, "POINT")
    data.energy = watts
    data.color = color
    data.shadow_soft_size = radius
    return _link(name, data, location)


def add_spot(
    name: str,
    location: tuple[float, float, float],
    target: tuple[float, float, float],
    watts: float,
    color: Color,
    cone_deg: float = 70.0,
    blend: float = 0.4,
) -> bpy.types.Object:
    data = bpy.data.lights.new(name, "SPOT")
    data.energy = watts
    data.color = color
    data.spot_size = math.radians(cone_deg)
    data.spot_blend = blend
    data.shadow_soft_size = 0.15
    obj = _link(name, data, location)
    d = mathutils.Vector(target) - mathutils.Vector(location)
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return obj


def set_dark_world(color: Color = (0.004, 0.005, 0.007)) -> None:
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    tree = world.node_tree
    assert tree is not None
    tree.nodes.clear()
    bg = tree.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (*color, 1.0)
    bg.inputs["Strength"].default_value = 1.0
    out = tree.nodes.new("ShaderNodeOutputWorld")
    tree.links.new(bg.outputs["Background"], out.inputs["Surface"])
