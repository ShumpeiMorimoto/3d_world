import bpy
import numpy as np

from your_package.bl import snowv_paint, terrain
from your_package.bl.fields import Field2D
from your_package.bl.height_pads import PadMap
from your_package.bl.snowv_terrain import RES, SIZE


def height_field(hm: PadMap) -> Field2D:
    axis = (np.arange(RES) / (RES - 1) - 0.5) * SIZE
    values = np.array([[hm(float(x), float(y)) for x in axis] for y in axis])
    return Field2D(values, SIZE)


def _image(rgb: np.ndarray) -> bpy.types.Image:
    rgba = np.concatenate([rgb, np.ones((len(rgb), 1))], axis=1).astype(np.float32)
    image = bpy.data.images.new("SnowGround", snowv_paint.TEX, snowv_paint.TEX)
    image.pixels.foreach_set(rgba.ravel())
    image.pack()
    return image


def _material(image: bpy.types.Image) -> bpy.types.Material:
    mat = bpy.data.materials.new("SnowGround")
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
    worn: list[snowv_paint.Rect],
    trails: list[snowv_paint.Trail],
    yards: list[snowv_paint.Rect],
    spots: list[tuple[float, float, float]],
    sun: tuple[float, float, float],
    seed: int,
) -> bpy.types.Object:
    rgb = snowv_paint.paint(heights, worn, trails, yards, spots, sun, seed)
    return terrain.create_terrain("Terrain-col", heights, _material(_image(rgb)), uv_tile_m=SIZE)
