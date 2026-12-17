import bpy

from your_package.bl import jungr_waterplan

TIER_COLORS = (
    (0.03, 0.20, 0.24),
    (0.06, 0.22, 0.11),
    (0.30, 0.40, 0.44),
    (0.22, 0.28, 0.30),
    (0.15, 0.35, 0.24),
    (0.28, 0.46, 0.44),
    (0.50, 0.55, 0.55),
    (0.06, 0.17, 0.26),
    (0.11, 0.21, 0.27),
    (0.02, 0.15, 0.20),
)


def _material(tier: int) -> bpy.types.Material:
    name = f"JungleWater{tier}"
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    tree = mat.node_tree
    assert tree is not None
    bsdf = tree.nodes["Principled BSDF"]
    r, g, b = TIER_COLORS[tier]
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.0
    return mat


def build_water(ledge_z: float) -> list[bpy.types.Object]:
    objs = []
    for k, (verts, faces, tiers) in enumerate(jungr_waterplan.river_meshes(ledge_z)):
        mesh = bpy.data.meshes.new(f"Water-river{k}")
        mesh.from_pydata(verts, [], faces)
        for t in range(len(TIER_COLORS)):
            mesh.materials.append(_material(t))
        for poly, tier in zip(mesh.polygons, tiers, strict=True):
            poly.material_index = tier
        obj = bpy.data.objects.new(f"Water-river{k}", mesh)
        bpy.context.scene.collection.objects.link(obj)
        objs.append(obj)
    return objs
