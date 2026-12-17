from pathlib import Path

import bpy

from your_package.bl.coded.check import MeshData
from your_package.bl.coded.palette import NAMES, PAL, TEX_SIZE


def export_glb(data: MeshData, name: str, colormap: Path, out: Path) -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(data.verts, [], data.tris)
    layer = mesh.uv_layers.new(name="UVMap")
    for poly, color in zip(mesh.polygons, data.colors, strict=True):
        px, py = PAL[NAMES[color]]
        for loop in poly.loop_indices:
            layer.data[loop].uv = (px / TEX_SIZE, 1 - py / TEX_SIZE)
        poly.use_smooth = False
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mat = bpy.data.materials.new("colormap")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 1.0
    image = bpy.data.images.load(str(colormap))
    image.colorspace_settings.name = "sRGB"
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.interpolation = "Closest"
    mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    mesh.materials.append(mat)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(out), export_format="GLB", use_selection=True, export_yup=True
    )
