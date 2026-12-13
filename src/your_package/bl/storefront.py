import random

import bmesh
import bpy

from your_package.bl.city_layout import Tower
from your_package.bl.kit_library import KitLibrary
from your_package.bl.mesh_kit import add_box
from your_package.bl.neon_signs import SIDE_ROT, TUBE_STRENGTH
from your_package.bl.sign_layout import COLOR_NAMES, OUTWARD, PALETTE, side_geometry
from your_package.bl.simple_materials import emissive_material, plain_material

WINDOW_4 = "Metal_Window"
WINDOW_2 = "Metal_FullWindow"
DOOR = "DoorFrame_Metal_Single"
STANDOFF = 0.26
SHOP_H = 3.0
CANOPY_Z = 3.15
CANOPY_D = 1.3
INTERIORS = (
    (1.0, 0.42, 0.12),
    (1.0, 0.1, 0.42),
    (0.1, 0.55, 1.0),
    (1.0, 0.75, 0.45),
    (0.2, 0.95, 0.45),
)
INTERIOR_STRENGTH = 2.2


def _modules(rng: random.Random, length: float) -> list[tuple[str, float]]:
    slots = int((length - 2.0) // 2)
    door = rng.randrange(slots)
    out: list[tuple[str, float]] = []
    i = 0
    while i < slots:
        if i == door:
            out.append((DOOR, 2.0))
            i += 1
        elif i + 1 < slots and i + 1 != door:
            out.append((WINDOW_4, 4.0))
            i += 2
        else:
            out.append((WINDOW_2, 2.0))
            i += 1
    return out


def _wall_point(side: str, wall: float, along: float, off: float, z: float):
    ox, oy = OUTWARD[side]
    if side in ("W", "E"):
        return (wall + ox * off, along, z)
    return (along, wall + oy * off, z)


def _box_on_side(bm, side, wall, a_mid, length, off_mid, depth, z0, z1, mat) -> None:
    ox, oy = OUTWARD[side]
    z = (z0 + z1) / 2
    if side in ("W", "E"):
        add_box(bm, (wall + ox * off_mid, a_mid, z), (depth, length, z1 - z0), mat=mat)
    else:
        add_box(bm, (a_mid, wall + oy * off_mid, z), (length, depth, z1 - z0), mat=mat)


def build_storefronts(
    towers: list[Tower],
    lib: KitLibrary,
    parts_coll: bpy.types.Collection,
    shop_coll: bpy.types.Collection,
    seed: int,
) -> int:
    rng = random.Random(seed)
    dark = plain_material("storefront_dark", (0.02, 0.02, 0.025), 0.45, 0.6)
    mats = [dark]
    mats += [emissive_material(f"shop_trim_{n}", PALETTE[n], TUBE_STRENGTH) for n in COLOR_NAMES]
    mats += [
        emissive_material(f"shop_in_{i}", c, INTERIOR_STRENGTH) for i, c in enumerate(INTERIORS)
    ]
    bm = bmesh.new()
    placed = 0
    for tower in towers:
        if not tower.central:
            continue
        for side in tower.street_sides:
            wall, a0, a1 = side_geometry(tower, side)
            a, b = a0 + 1.0, a1 - 1.0
            cursor = a
            trim = 1 + rng.randrange(4)
            for name, width in _modules(rng, b - a):
                mid = cursor + width / 2
                pos = _wall_point(side, wall, mid, STANDOFF, 0.0)
                lib.place(name, parts_coll, pos, SIDE_ROT[side])
                placed += 1
                if name != DOOR:
                    mat = 1 + len(COLOR_NAMES) + rng.randrange(len(INTERIORS))
                    _box_on_side(
                        bm, side, wall, mid, width - 0.1, 0.1, 0.04, 0.25, SHOP_H - 0.1, mat
                    )
                cursor += width
            used = cursor - a
            mid = a + used / 2
            _box_on_side(
                bm,
                side,
                wall,
                mid,
                used,
                CANOPY_D / 2 + 0.05,
                CANOPY_D,
                CANOPY_Z,
                CANOPY_Z + 0.25,
                0,
            )
            _box_on_side(
                bm,
                side,
                wall,
                mid,
                used,
                CANOPY_D + 0.05,
                0.1,
                CANOPY_Z - 0.05,
                CANOPY_Z + 0.2,
                trim,
            )
            for edge in (a - 0.2, a + used + 0.2):
                _box_on_side(bm, side, wall, edge, 0.4, 0.3, 0.6, 0.0, 4.5, 0)
    mesh = bpy.data.meshes.new("Storefronts")
    bm.to_mesh(mesh)
    bm.free()
    for m in mats:
        mesh.materials.append(m)
    obj = bpy.data.objects.new("Storefronts", mesh)
    shop_coll.objects.link(obj)
    return placed
