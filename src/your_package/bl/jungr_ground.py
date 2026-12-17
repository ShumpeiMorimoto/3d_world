import bpy
import numpy as np

from your_package.bl import jungr_paint, terrain
from your_package.bl.fields import Field2D
from your_package.bl.height_pads import PadMap
from your_package.bl.jungr_plan import Plan
from your_package.bl.jungr_terrain import RES, SIZE


def height_field(hm: PadMap) -> Field2D:
    axis = (np.arange(RES) / (RES - 1) - 0.5) * SIZE
    values = np.array([[hm(float(x), float(y)) for x in axis] for y in axis])
    return Field2D(values, SIZE)


def _image(rgb: np.ndarray) -> bpy.types.Image:
    rgba = np.concatenate([rgb, np.ones((len(rgb), 1))], axis=1).astype(np.float32)
    image = bpy.data.images.new("JungleGround", jungr_paint.TEX, jungr_paint.TEX)
    image.pixels.foreach_set(rgba.ravel())
    image.pack()
    return image


def _material(image: bpy.types.Image) -> bpy.types.Material:
    mat = bpy.data.materials.new("JungleGround")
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
    field: Field2D, plan: Plan, spots: list[tuple[float, float, float]], seed: int
) -> bpy.types.Object:
    def rect(b) -> jungr_paint.Rect:
        return (b.x, b.y, b.rot_deg, b.w, b.d)

    p = plan.pyramid
    foot = (p.x, p.y, 0.0, 26.0, 31.0)
    rgb = jungr_paint.paint(
        field,
        rect(plan.plaza),
        (0.0, -31.0, 0.0, 15.0, 36.0),
        plan.camp,
        plan.trails,
        spots,
        foot,
        seed,
    )
    return terrain.create_terrain("Terrain-col", field, _material(_image(rgb)), uv_tile_m=SIZE)
