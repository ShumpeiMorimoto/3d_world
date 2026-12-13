import math
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from your_package import polyhaven
from your_package.bl import assets
from your_package.bl.poly_object import bbox

SPRIG_UV = ((0.55, 0.43), (0.85, 0.97))
CARD = (0.2, 0.3)
WOOD_TRIS = 14000
LEAF_GLOW = 0.3
LEAF_ALPHA_CUTOFF = 0.4
LEAN_REMOVED = 0.85


def _leaf_islands(obj: bpy.types.Object, slot: int) -> tuple[np.ndarray, np.ndarray]:
    mesh = obj.data
    mi = np.empty(len(mesh.polygons), dtype=np.int32)
    mesh.polygons.foreach_get("material_index", mi)
    loops = np.empty(len(mesh.loops), dtype=np.int32)
    mesh.loops.foreach_get("vertex_index", loops)
    co = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
    mesh.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    tri = loops.reshape(-1, 3)[mi == slot]
    start = tri.min(axis=1) > np.concatenate([[-1], np.maximum.accumulate(tri.max(axis=1))[:-1]])
    island = np.cumsum(start) - 1
    cent = co[tri].mean(axis=1)
    count = np.bincount(island).astype(np.float64)
    centers = np.stack([np.bincount(island, weights=cent[:, k]) / count for k in range(3)], axis=1)
    return centers, count


def _delete_slot(obj: bpy.types.Object, slot: int) -> None:
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    obj.active_material_index = slot
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.material_slot_select()
    bpy.ops.mesh.delete(type="FACE")
    bpy.ops.object.mode_set(mode="OBJECT")


def _add_cards(obj: bpy.types.Object, slot: int, centers: np.ndarray, rng: random.Random) -> None:
    crown = centers.mean(axis=0)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv = bm.loops.layers.uv.verify()
    (u0, v0), (u1, v1) = SPRIG_UV
    for c in centers:
        out = Vector((c[0] - crown[0], c[1] - crown[1], 0.3 * (c[2] - crown[2])))
        if out.length < 1e-4:
            out = Vector((1.0, 0.0, 0.0))
        n = out.normalized()
        n = (
            n + Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(-0.2, 0.5)))
        ).normalized()
        right = Vector((0, 0, 1)).cross(n).normalized()
        up = n.cross(right)
        a = math.radians(rng.uniform(-70.0, 70.0))
        r2 = right * math.cos(a) + up * math.sin(a)
        u2 = up * math.cos(a) - right * math.sin(a)
        p = Vector(c)
        corners = [
            p - r2 * CARD[0] / 2 - u2 * CARD[1] / 2,
            p + r2 * CARD[0] / 2 - u2 * CARD[1] / 2,
            p + r2 * CARD[0] / 2 + u2 * CARD[1] / 2,
            p - r2 * CARD[0] / 2 + u2 * CARD[1] / 2,
        ]
        face = bm.faces.new([bm.verts.new(q) for q in corners])
        face.material_index = slot
        for loop, (u, v) in zip(face.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1)), strict=True):
            loop[uv].uv = (u, v)
    bm.to_mesh(obj.data)
    bm.free()


def _soften_leaves(obj: bpy.types.Object, slot: int) -> None:
    tree = obj.material_slots[slot].material.node_tree
    bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    for name in ("Roughness", "Metallic"):
        for link in list(bsdf.inputs[name].links):
            tree.links.remove(link)
    bsdf.inputs["Roughness"].default_value = 0.8
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.15
    color = bsdf.inputs["Base Color"].links[0].from_socket
    tree.links.new(color, bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = LEAF_GLOW
    _clip_alpha(tree, bsdf)


def _clip_alpha(tree: bpy.types.NodeTree, bsdf: bpy.types.Node) -> None:
    alpha = bsdf.inputs["Alpha"]
    if not alpha.links:
        return
    source = alpha.links[0].from_socket
    clip = tree.nodes.new("ShaderNodeMath")
    clip.operation = "GREATER_THAN"
    clip.inputs[1].default_value = LEAF_ALPHA_CUTOFF
    tree.links.new(source, clip.inputs[0])
    tree.links.new(clip.outputs[0], alpha)


def _straighten(obj: bpy.types.Object, centers: np.ndarray) -> None:
    co = np.empty(len(obj.data.vertices) * 3, dtype=np.float32)
    obj.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    base = co[co[:, 2] < 0.2][:, :2].mean(axis=0)
    crown = centers.mean(axis=0)
    kx, ky = (crown[:2] - base) / crown[2] * LEAN_REMOVED
    shear = Matrix(((1, 0, -kx, 0), (0, 1, -ky, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    obj.data.transform(shear)


def build_tree_template(asset_id: str, cards: int, seed: int) -> bpy.types.Object:
    path = polyhaven.ensure_model(asset_id, "1k")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    obj = max(meshes, key=lambda o: len(o.data.polygons))
    for o in new:
        if o is not obj:
            bpy.data.objects.remove(o)
    obj.parent = None
    slot = next(i for i, s in enumerate(obj.material_slots) if "leaves" in s.material.name)
    centers, _ = _leaf_islands(obj, slot)
    rng = random.Random(seed)
    pick = rng.sample(range(len(centers)), min(cards, len(centers)))
    _soften_leaves(obj, slot)
    _delete_slot(obj, slot)
    assets._decimate(obj, WOOD_TRIS)
    _add_cards(obj, slot, centers[pick], rng)
    _straighten(obj, centers[pick])
    lo, hi = bbox(obj)
    obj.data.transform(Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, 0.0)))
    for coll in list(obj.users_collection):
        coll.objects.unlink(obj)
    assets.templates_collection().objects.link(obj)
    obj.name = "tpl_street_tree"
    print(f"[tree] cards={len(pick)} tris={assets.count_tris(obj)}", file=sys.stderr)
    return obj
