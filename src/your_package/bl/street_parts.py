import math

import bmesh
import bpy

from your_package.bl.mesh_kit import add_box, add_cylinder, to_object
from your_package.bl.prop_item import Item
from your_package.bl.simple_materials import plain_material

PIT = 0.9
FRAME = 0.06


def collision_box(
    name: str,
    coll: bpy.types.Collection,
    x: float,
    y: float,
    w: float,
    d: float,
    h: float,
    yaw: float,
) -> None:
    bm = bmesh.new()
    add_box(bm, (0.0, 0.0, h / 2), (w, d, h))
    mesh = bpy.data.meshes.new(f"{name}-colonly")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(f"{name}-colonly", mesh)
    obj.location = (x, y, 0.0)
    obj.rotation_euler = (0.0, 0.0, math.radians(yaw))
    obj.hide_render = True
    coll.objects.link(obj)


def build_tree_pits(items: list[Item], coll: bpy.types.Collection) -> None:
    if not items:
        return
    bm = bmesh.new()
    for it in items:
        add_box(bm, (it.x, it.y, 0.012), (PIT - 2 * FRAME, PIT - 2 * FRAME, 0.024), mat=0)
        for dx, dy, sx, sy in (
            (0, PIT / 2 - FRAME / 2, PIT, FRAME),
            (0, -PIT / 2 + FRAME / 2, PIT, FRAME),
            (PIT / 2 - FRAME / 2, 0, FRAME, PIT),
            (-PIT / 2 + FRAME / 2, 0, FRAME, PIT),
        ):
            add_box(bm, (it.x + dx, it.y + dy, 0.02), (sx, sy, 0.04), mat=1, bevel=0.006)
    mats = [
        plain_material("tree_soil", (0.045, 0.032, 0.022), 0.95),
        plain_material("tree_frame", (0.04, 0.04, 0.045), 0.5, 0.8),
    ]
    to_object("TreePits", bm, mats, coll)


def build_bollards(items: list[Item], coll: bpy.types.Collection) -> None:
    if not items:
        return
    bm = bmesh.new()
    for it in items:
        add_cylinder(bm, (it.x, it.y, 0.0), (it.x, it.y, 0.82), 0.055, 12, mat=0)
        add_cylinder(bm, (it.x, it.y, 0.62), (it.x, it.y, 0.7), 0.058, 12, mat=1)
        add_cylinder(bm, (it.x, it.y, 0.82), (it.x, it.y, 0.84), 0.06, 12, mat=0)
    mats = [
        plain_material("bollard_steel", (0.05, 0.05, 0.055), 0.45, 0.7),
        plain_material("bollard_band", (0.8, 0.8, 0.78), 0.4),
    ]
    to_object("Bollards", bm, mats, coll)
