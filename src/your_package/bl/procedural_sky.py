import math

import bpy
import mathutils


def set_procedural_sky(
    elevation_deg: float,
    azimuth_deg: float,
    air: float = 1.0,
    aerosol: float = 0.15,
    ground_albedo: float = 0.3,
) -> mathutils.Vector:
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    tree = world.node_tree
    assert tree is not None
    tree.nodes.clear()
    sky = tree.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "SINGLE_SCATTERING"
    sky.sun_disc = False
    sky.sun_elevation = math.radians(elevation_deg)
    sky.sun_rotation = math.radians(azimuth_deg)
    sky.air_density = air
    sky.aerosol_density = aerosol
    sky.ground_albedo = ground_albedo
    bg = tree.nodes.new("ShaderNodeBackground")
    out = tree.nodes.new("ShaderNodeOutputWorld")
    tree.links.new(sky.outputs["Color"], bg.inputs["Color"])
    tree.links.new(bg.outputs["Background"], out.inputs["Surface"])
    el, az = math.radians(elevation_deg), math.radians(azimuth_deg)
    return mathutils.Vector(
        (math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))
    )
