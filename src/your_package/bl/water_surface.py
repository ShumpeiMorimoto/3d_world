import bpy

from your_package.bl import water_layout as W


def _material(tier: int) -> bpy.types.Material:
    name = f"Water{tier}"
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    tree = mat.node_tree
    assert tree is not None
    bsdf = tree.nodes["Principled BSDF"]
    r, g, b = W.TIER_COLORS[tier]
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = W.ROUGHNESS
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.0
    return mat


def _object(
    name: str,
    verts: list[tuple[float, float, float]],
    faces: list[tuple[int, ...]],
    tiers: list[int],
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    for tier in range(len(W.TIER_COLORS)):
        mesh.materials.append(_material(tier))
    for poly, tier in zip(mesh.polygons, tiers, strict=True):
        poly.material_index = tier
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def build_river(
    name: str, cx: float, half: float, y0: float, y1: float, surface_z: float
) -> bpy.types.Object:
    z = surface_z - W.DROP
    verts: list[tuple[float, float, float]] = []
    faces: list[tuple[int, ...]] = []
    tiers: list[int] = []
    for band in W.bands(half):
        n = len(verts)
        verts += [
            (cx + band.lo, y0, z),
            (cx + band.hi, y0, z),
            (cx + band.hi, y1, z),
            (cx + band.lo, y1, z),
        ]
        faces.append((n, n + 1, n + 2, n + 3))
        tiers.append(band.tier)
    return _object(name, verts, faces, tiers)


def build_pond(
    name: str, cx: float, cy: float, rx: float, ry: float, surface_z: float
) -> bpy.types.Object:
    z = surface_z - W.DROP
    scales = W.ring_scales()
    verts: list[tuple[float, float, float]] = []
    for s in scales[:-1]:
        verts += [(x, y, z) for x, y in W.ellipse(cx, cy, rx, ry, s)]
    verts.append((cx, cy, z))
    n = W.POND_SEG
    faces: list[tuple[int, ...]] = []
    tiers: list[int] = []
    rings = len(scales) - 1
    for r in range(rings):
        for i in range(n):
            j = (i + 1) % n
            a, b = r * n + i, r * n + j
            if r + 1 < rings:
                faces.append((a, b, (r + 1) * n + j, (r + 1) * n + i))
            else:
                faces.append((a, b, len(verts) - 1))
            tiers.append(r)
    return _object(name, verts, faces, tiers)


def build_mesh(
    name: str,
    verts: list[tuple[float, float, float]],
    faces: list[tuple[int, ...]],
    tiers: list[int],
) -> bpy.types.Object:
    return _object(name, verts, faces, tiers)
