import bmesh
import bpy

from your_package.bl.box_uv import apply_box_uv
from your_package.bl.facade_materials import G_ASPHALT, G_CURB, G_WALK, GroundMaterials
from your_package.bl.mesh_kit import add_box
from your_package.bl.street_plan import CURB_H, WORLD_X, WORLD_Y, Rect, StreetPlan

ROAD_Z = -CURB_H
SLAB = 0.6
GUTTER_LIFT = 0.012
CURB_BEVEL = 0.012
CURB_PIECE = 0.9
JOINT_GAP = 0.008
JOINT_RANGE = (-45.0, 75.0)


def _rect_box(bm: bmesh.types.BMesh, r: Rect, z0: float, z1: float, mat: int, bevel: float) -> None:
    add_box(bm, (r.cx, r.cy, (z0 + z1) / 2), (r.w, r.d, z1 - z0), mat=mat, bevel=bevel)


def _curb_pieces(r: Rect) -> list[Rect]:
    horizontal = r.w > r.d
    lo, hi = (r.x0, r.x1) if horizontal else (r.y0, r.y1)
    a, b = max(lo, JOINT_RANGE[0]), min(hi, JOINT_RANGE[1])
    if b - a < CURB_PIECE:
        return [r]
    n = round((b - a) / CURB_PIECE)
    edges = [lo] + [a + (b - a) * i / n for i in range(n + 1)] + [hi]
    spans = [(e0, e1) for e0, e1 in zip(edges, edges[1:], strict=False) if e1 - e0 > 1e-6]
    half = JOINT_GAP / 2
    out = []
    for i, (e0, e1) in enumerate(spans):
        s0 = e0 + (half if i else 0.0)
        s1 = e1 - (half if i < len(spans) - 1 else 0.0)
        out.append(Rect(s0, r.y0, s1, r.y1) if horizontal else Rect(r.x0, s0, r.x1, s1))
    return out


def build_street(
    plan: StreetPlan, mats: GroundMaterials, collection: bpy.types.Collection
) -> bpy.types.Object:
    bm = bmesh.new()
    whole = Rect(WORLD_X[0], WORLD_Y[0], WORLD_X[1], WORLD_Y[1])
    _rect_box(bm, whole, ROAD_Z - SLAB, ROAD_Z, G_ASPHALT, 0.0)
    for r in plan.paves:
        _rect_box(bm, r, -SLAB, 0.0, G_WALK, 0.0)
    for curb in plan.curbs:
        for r in _curb_pieces(curb):
            _rect_box(bm, r, -SLAB, 0.0, G_CURB, CURB_BEVEL)
    for r in plan.gutters:
        _rect_box(bm, r, ROAD_Z, ROAD_Z + GUTTER_LIFT, G_CURB, 0.0)
    apply_box_uv(bm, mats.ground_tile)
    mesh = bpy.data.meshes.new("Ground-col")
    bm.to_mesh(mesh)
    bm.free()
    for m in mats.ground:
        mesh.materials.append(m)
    obj = bpy.data.objects.new("Ground-col", mesh)
    collection.objects.link(obj)
    return obj
