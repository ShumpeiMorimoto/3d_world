import bpy
import numpy as np

from your_package.bl import cove_sea_paint, terrain, water_layout
from your_package.bl.cove_terrain import SEED, SIZE, WATER_Z
from your_package.bl.fields import Field2D

FAR = 4000.0


def _image(rgb: np.ndarray) -> bpy.types.Image:
    tex = cove_sea_paint.TEX
    rgba = np.concatenate([rgb, np.ones((len(rgb), 1))], axis=1).astype(np.float32)
    image = bpy.data.images.new("CoveSea", tex, tex)
    image.pixels.foreach_set(rgba.ravel())
    image.pack()
    return image


def _material(
    image: bpy.types.Image | None, color: tuple[float, float, float]
) -> bpy.types.Material:
    mat = bpy.data.materials.new("CoveSea" if image else "CoveSeaDeep")
    tree = mat.node_tree
    assert tree is not None
    bsdf = tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = water_layout.ROUGHNESS
    bsdf.inputs["Specular IOR Level"].default_value = 0.0
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    if image is not None:
        tex = tree.nodes.new("ShaderNodeTexImage")
        tex.image = image
        tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def _far_ring(z: float, mat: bpy.types.Material) -> bpy.types.Object:
    half = SIZE / 2
    rects = (
        (-FAR, -FAR, FAR, -half),
        (-FAR, half, FAR, FAR),
        (-FAR, -half, -half, half),
        (half, -half, FAR, half),
    )
    verts = [
        (x, y, z) for x0, y0, x1, y1 in rects for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    ]
    faces = [tuple(range(4 * i, 4 * i + 4)) for i in range(len(rects))]
    mesh = bpy.data.meshes.new("Water-ring")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    obj = bpy.data.objects.new("Water-ring", mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def build_sea(heights: Field2D) -> bpy.types.Object:
    z = WATER_Z - water_layout.DROP
    deep = cove_sea_paint.DEPTH_COLORS[-1]
    flat = Field2D(np.full((2, 2), z), SIZE)
    mat = _material(_image(cove_sea_paint.paint(heights, SEED)), deep)
    obj = terrain.create_terrain("Water", flat, mat, uv_tile_m=SIZE)
    _far_ring(z, _material(None, deep))
    return obj
