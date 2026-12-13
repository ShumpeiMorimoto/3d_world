import math
from pathlib import Path

import bpy
import mathutils
import numpy as np


def set_hdri(path: Path, strength: float = 1.0, rotation_z_deg: float = 0.0) -> bpy.types.Image:
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    tree = world.node_tree
    assert tree is not None
    tree.nodes.clear()
    coord = tree.nodes.new("ShaderNodeTexCoord")
    mapping = tree.nodes.new("ShaderNodeMapping")
    mapping.inputs["Rotation"].default_value[2] = math.radians(rotation_z_deg)
    env = tree.nodes.new("ShaderNodeTexEnvironment")
    image = bpy.data.images.load(str(path))
    env.image = image
    bg = tree.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    out = tree.nodes.new("ShaderNodeOutputWorld")
    tree.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
    tree.links.new(mapping.outputs["Vector"], env.inputs["Vector"])
    tree.links.new(env.outputs["Color"], bg.inputs["Color"])
    tree.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return image


def brightest_direction(image: bpy.types.Image, rotation_z_deg: float = 0.0) -> mathutils.Vector:
    w, h = image.size
    px = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    lum = px[..., 0] * 0.2126 + px[..., 1] * 0.7152 + px[..., 2] * 0.0722
    top = lum >= np.quantile(lum, 0.9995)
    rows, cols = np.nonzero(top)
    weights = lum[rows, cols]
    v = (rows + 0.5) / h
    u = (cols + 0.5) / w
    el = (v - 0.5) * math.pi
    phi = (u - 0.5) * 2 * math.pi
    dirs = np.stack([-np.cos(el) * np.cos(phi), np.cos(el) * np.sin(phi), np.sin(el)], axis=-1)
    mean = (dirs * weights[:, None]).sum(axis=0) / weights.sum()
    d = mathutils.Vector(mean).normalized()
    d.rotate(mathutils.Euler((0, 0, math.radians(rotation_z_deg))))
    return d


def add_sun(
    direction: mathutils.Vector, strength: float, angle_deg: float = 1.0
) -> bpy.types.Object:
    data = bpy.data.lights.new("Sun", "SUN")
    data.energy = strength
    data.angle = math.radians(angle_deg)
    obj = bpy.data.objects.new("Sun", data)
    obj.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(obj)
    return obj
