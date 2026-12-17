import bpy
import numpy as np

from your_package.bl import cove_paint, terrain
from your_package.bl.cove_heights import HeightMap
from your_package.bl.cove_terrain import RES, SIZE
from your_package.bl.fields import Field2D


def height_field(hm: HeightMap) -> Field2D:
    axis = (np.arange(RES) / (RES - 1) - 0.5) * SIZE
    values = np.array([[hm(float(x), float(y)) for x in axis] for y in axis])
    return Field2D(values, SIZE)


def _image(rgb: np.ndarray) -> bpy.types.Image:
    rgba = np.concatenate([rgb, np.ones((len(rgb), 1))], axis=1).astype(np.float32)
    image = bpy.data.images.new("CoveGround", cove_paint.TEX, cove_paint.TEX)
    image.pixels.foreach_set(rgba.ravel())
    image.pack()
    return image


def _material(image: bpy.types.Image) -> bpy.types.Material:
    mat = bpy.data.materials.new("CoveGround")
    tree = mat.node_tree
    assert tree is not None
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 1.0
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = image
    tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_ground(
    heights: Field2D,
    worn: list[cove_paint.Rect],
    trails: list[cove_paint.Trail],
    yards: list[cove_paint.Rect],
    seed: int,
) -> bpy.types.Object:
    rgb = cove_paint.paint(heights, worn, trails, yards, seed)
    return terrain.create_terrain("Terrain-col", heights, _material(_image(rgb)), uv_tile_m=SIZE)
