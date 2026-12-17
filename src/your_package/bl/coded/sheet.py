import math
from dataclasses import dataclass
from pathlib import Path

import bpy
from mathutils import Vector

KENNEY_UNIT = 0.567
HUMAN_H = 1.7


@dataclass(frozen=True)
class SheetItem:
    label: str
    glb: Path
    height_m: float | None = None
    unit_m: float | None = None


def _import(item: SheetItem) -> tuple[bpy.types.Object, Vector, Vector]:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(item.glb))
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new("root", None)
    bpy.context.collection.objects.link(root)
    for obj in new:
        if obj.parent is None:
            obj.parent = root
    bpy.context.view_layer.update()
    meshes = [o for o in new if o.type == "MESH"]
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    scale = 1.0
    if item.unit_m:
        scale = item.unit_m
    elif item.height_m:
        scale = item.height_m * KENNEY_UNIT / (hi.z - lo.z)
    root.scale = (scale,) * 3
    for obj in meshes:
        for mat in obj.data.materials:
            for node in mat.node_tree.nodes:
                if node.type == "TEX_IMAGE":
                    node.interpolation = "Closest"
    return root, lo * scale, hi * scale


def _material(name: str, rgb: tuple[float, float, float]) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = 1
    return mat


def _label(text: str, x: float, y: float) -> None:
    bpy.ops.object.text_add(location=(x, y, 0.02))
    obj = bpy.context.object
    obj.data.body = text
    obj.data.size = 0.28
    obj.data.align_x = "CENTER"
    obj.data.materials.append(_material("ink", (0.05, 0.05, 0.05)))


def render_sheet(items: list[SheetItem], out: Path, gap: float = 1.2) -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    boxes = []
    for item in items:
        root, lo, hi = _import(item)
        boxes.append((root, lo, hi))
    x = 0.0
    top = 0.0
    depth = 0.0
    marker_x = -1.0
    for item, (root, lo, hi) in zip(items, boxes, strict=True):
        width = hi.x - lo.x
        x += width / 2 + gap
        root.location = (x - (lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)
        _label(item.label, x, -(hi.y - lo.y) / 2 - 0.5)
        x += width / 2
        top = max(top, hi.z - lo.z)
        depth = max(depth, hi.y - lo.y)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(marker_x, 0, HUMAN_H / 2))
    marker = bpy.context.object
    marker.scale = (0.45, 0.25, HUMAN_H)
    marker.data.materials.append(_material("human", (0.35, 0.4, 0.7)))
    _label("1.7m", marker_x, -0.6)
    total = x + 1.5
    centre = (total - 2.5) / 2
    bpy.ops.mesh.primitive_plane_add(size=1, location=(centre, 0, 0))
    ground = bpy.context.object
    ground.scale = (total + 20, 60, 1)
    ground.data.materials.append(_material("ground", (0.36, 0.38, 0.33)))
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("w")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.62, 0.72, 0.85, 1)
    bg.inputs[1].default_value = 0.9
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 2.2
    sun_obj = bpy.data.objects.new("sun", sun)
    bpy.context.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = (math.radians(50), math.radians(10), math.radians(30))
    elev, azim = math.radians(20), math.radians(22)
    ortho = total * math.cos(azim) + (depth + 2) * math.sin(azim) + 2
    need = top * math.cos(elev) + total * math.sin(azim) * math.sin(elev) + 2
    res_x = 2000
    res_y = max(int(res_x * need / ortho), 380)
    cam = bpy.data.cameras.new("c")
    cam.type = "ORTHO"
    cam.ortho_scale = ortho
    cam.sensor_fit = "HORIZONTAL"
    cam_obj = bpy.data.objects.new("c", cam)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    target = Vector((centre, 0, top * 0.5))
    direction = Vector(
        (math.sin(azim) * math.cos(elev), -math.cos(azim) * math.cos(elev), math.sin(elev))
    )
    cam_obj.location = target + direction * 60
    cam_obj.rotation_euler = (target - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    try:
        scene.render.engine = "BLENDER_EEVEE"
    except TypeError:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.view_settings.view_transform = "Standard"
    out.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
