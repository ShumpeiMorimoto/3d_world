from pathlib import Path

import bpy

from your_package.bl.coded.palette import PAL, TEX_SIZE
from your_package.bl.osm_geo_buf import ChunkedBuf, MeshBuf


def colormap_material(path: Path) -> bpy.types.Material:
    mat = bpy.data.materials.new("OsmColormap")
    tree = mat.node_tree
    assert tree is not None
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.9
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(path))
    tex.interpolation = "Closest"
    tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def cell_uv(color: str) -> tuple[float, float]:
    x, y = PAL[color]
    return (x / TEX_SIZE, 1.0 - y / TEX_SIZE)


def to_object(
    name: str, buf: MeshBuf, mat: bpy.types.Material, collection: bpy.types.Collection
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(buf.verts, [], buf.faces)
    uv = mesh.uv_layers.new(name="UV")
    flat: list[float] = []
    for face, color in zip(buf.faces, buf.colors, strict=True):
        u, v = cell_uv(color)
        flat.extend((u, v) * len(face))
    uv.data.foreach_set("uv", flat)
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj


def chunks_to_objects(
    prefix: str,
    chunks: ChunkedBuf,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
    suffix: str = "",
) -> int:
    for (i, j), buf in sorted(chunks.chunks.items()):
        to_object(f"{prefix}_{i}_{j}{suffix}", buf, mat, collection)
    return chunks.tris()
