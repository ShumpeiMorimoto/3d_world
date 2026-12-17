from pathlib import Path

import bpy

from your_package.bl.osm_geo_buf import ChunkedBuf
from your_package.bl.osm_geo_trim_buf import TrimBuf
from your_package.bl.trim_tint import tint_rgb

TRIM_MATERIAL = "OsmTrim"
COLOR_LAYER = "TrimTint"


def trim_material(sheet: Path) -> bpy.types.Material:
    mat = bpy.data.materials.new(TRIM_MATERIAL)
    tree = mat.node_tree
    assert tree is not None
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.9
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(sheet))
    tex.interpolation = "Linear"
    tex.extension = "REPEAT"
    tint = tree.nodes.new("ShaderNodeVertexColor")
    tint.layer_name = COLOR_LAYER
    mix = tree.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    tree.links.new(tex.outputs["Color"], mix.inputs[6])
    tree.links.new(tint.outputs["Color"], mix.inputs[7])
    tree.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def trim_object(
    name: str,
    trim: TrimBuf,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
    colormap: Path,
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(trim.verts, [], trim.faces)
    uv = mesh.uv_layers.new(name="UV")
    flat_uv: list[float] = []
    flat_col: list[float] = []
    for face, tint in zip(trim.faces, trim.tints, strict=True):
        r, g, b = tint_rgb(tint, colormap)
        for i in face:
            flat_uv.extend(trim.uvs[i])
            flat_col.extend((r, g, b, 1.0))
    uv.data.foreach_set("uv", flat_uv)
    layer = mesh.color_attributes.new(COLOR_LAYER, "FLOAT_COLOR", "CORNER")
    layer.data.foreach_set("color", flat_col)
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj


def trim_chunks_to_objects(
    prefix: str,
    chunks: ChunkedBuf,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
    colormap: Path,
) -> None:
    for (i, j), buf in sorted(chunks.chunks.items()):
        if buf.trim.faces:
            trim_object(f"{prefix}_{i}_{j}", buf.trim, mat, collection, colormap)
