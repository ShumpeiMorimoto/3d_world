import random
from dataclasses import dataclass

import bmesh
import bpy

from your_package.bl.box_uv import apply_box_uv
from your_package.bl.city_layout import Rect, Tower
from your_package.bl.city_materials import FACADE_IDS, FACADE_TILE_UV
from your_package.bl.mesh_kit import add_box

FACADE, ROOF, PODIUM = 0, 1, 2
BASE_H = 4.5
PARAPET_H = 0.9
PARAPET_T = 0.35


@dataclass(frozen=True)
class TowerMaterials:
    facades: tuple[bpy.types.Material, ...]
    roof: bpy.types.Material
    podium: bpy.types.Material


def _box(bm: bmesh.types.BMesh, r: Rect, z0: float, z1: float, mat: int) -> None:
    add_box(bm, (r.cx, r.cy, (z0 + z1) / 2), (r.w, r.d, z1 - z0), mat=mat)


def _roof_faces(bm: bmesh.types.BMesh) -> None:
    for f in bm.faces:
        if f.normal.z > 0.9 and f.material_index == FACADE:
            f.material_index = ROOF


def _parapet(bm: bmesh.types.BMesh, r: Rect, z: float) -> None:
    t, h = PARAPET_T, PARAPET_H
    _box(bm, Rect(r.x0, r.y0, r.x1, r.y0 + t), z, z + h, PODIUM)
    _box(bm, Rect(r.x0, r.y1 - t, r.x1, r.y1), z, z + h, PODIUM)
    _box(bm, Rect(r.x0, r.y0 + t, r.x0 + t, r.y1 - t), z, z + h, PODIUM)
    _box(bm, Rect(r.x1 - t, r.y0 + t, r.x1, r.y1 - t), z, z + h, PODIUM)


def build_tower(
    tower: Tower,
    index: int,
    mats: TowerMaterials,
    collection: bpy.types.Collection,
    collide: bool,
    detailed: bool,
) -> bpy.types.Object:
    bm = bmesh.new()
    for i, tier in enumerate(tower.tiers):
        z0 = tier.z0
        if i == 0 and detailed:
            _box(bm, tier.rect, 0.0, BASE_H, PODIUM)
            z0 = BASE_H
        _box(bm, tier.rect, z0, tier.z1, FACADE)
    bm.normal_update()
    _roof_faces(bm)
    for tier in tower.tiers:
        _parapet(bm, tier.rect, tier.z1)
    for unit in tower.roof_units:
        _box(bm, unit.rect, tower.height, tower.height + unit.height, PODIUM)
    rng = random.Random(index)
    tu, tv = FACADE_TILE_UV[FACADE_IDS[tower.facade % len(FACADE_IDS)]]
    apply_box_uv(
        bm,
        {FACADE: tu, ROOF: 4.0, PODIUM: 3.0},
        (rng.uniform(0, tu), rng.uniform(0, tv)),
        {FACADE: tv},
    )
    name = f"Tower_{index:03d}" + ("-col" if collide else "")
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for mat in (mats.facades[tower.facade % len(mats.facades)], mats.roof, mats.podium):
        mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj
