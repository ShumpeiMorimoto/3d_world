import math

import bmesh
import bpy
import mathutils

from your_package.bl import neon_text
from your_package.bl.mesh_kit import add_box
from your_package.bl.sign_layout import OUTWARD, PALETTE, SignSpec
from your_package.bl.simple_materials import emissive_material, plain_material

DARK, MAIN, ACCENT, SCREEN = 0, 1, 2, 3
SIDE_ROT = {"S": 0.0, "E": 90.0, "N": 180.0, "W": 270.0}
TEXT_STRENGTH = 9.0
TUBE_STRENGTH = 7.0
SCREEN_STRENGTH = 2.5


class SignMaterials:
    def __init__(self) -> None:
        self.dark = plain_material("sign_panel", (0.012, 0.012, 0.016), 0.6, 0.3)
        self._cache: dict[tuple[str, str], bpy.types.Material] = {}

    def glow(self, color: str, strength: float, tag: str) -> bpy.types.Material:
        key = (color, tag)
        if key not in self._cache:
            self._cache[key] = emissive_material(f"neon_{tag}_{color}", PALETTE[color], strength)
        return self._cache[key]

    def screen(self, color: str) -> bpy.types.Material:
        key = (color, "screen")
        if key not in self._cache:
            r, g, b = PALETTE[color]
            self._cache[key] = emissive_material(
                f"neon_screen_{color}", (r * 0.35, g * 0.35, b * 0.35), SCREEN_STRENGTH
            )
        return self._cache[key]

    def set_for(self, spec: SignSpec) -> list[bpy.types.Material]:
        return [
            self.dark,
            self.glow(spec.color, TEXT_STRENGTH, "text"),
            self.glow(spec.accent, TUBE_STRENGTH, "tube"),
            self.screen(spec.color),
        ]


def _append(
    bm: bmesh.types.BMesh, mesh: bpy.types.Mesh, matrix: mathutils.Matrix, mat: int
) -> None:
    n_verts, n_faces = len(bm.verts), len(bm.faces)
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.transform(
        bm, matrix=matrix, verts=[bm.verts[i] for i in range(n_verts, len(bm.verts))]
    )
    for i in range(n_faces, len(bm.faces)):
        bm.faces[i].material_index = mat


def _frame(bm: bmesh.types.BMesh, w: float, h: float, y: float, t: float = 0.12) -> None:
    for cx, cz, sx, sz in (
        (0, h / 2 - t / 2, w, t),
        (0, -h / 2 + t / 2, w, t),
        (-w / 2 + t / 2, 0, t, h),
        (w / 2 - t / 2, 0, t, h),
    ):
        add_box(bm, (cx, y, cz), (sx, t, sz), mat=ACCENT)


def _face_matrix(yaw_deg: float, offset: tuple[float, float, float]) -> mathutils.Matrix:
    rot = mathutils.Matrix.Rotation(math.radians(yaw_deg), 4, "Z")
    face = mathutils.Matrix.Rotation(math.radians(90.0), 4, "X")
    return mathutils.Matrix.Translation(offset) @ rot @ face


def _horizontal(bm, spec: SignSpec, font) -> None:
    w, h = spec.width, spec.height
    add_box(bm, (0, -0.15, 0), (w, 0.3, h), mat=DARK)
    _frame(bm, w - 0.2, h - 0.2, -0.34)
    mesh = neon_text.text_mesh(spec.text, w - 1.0, h - 0.8, 0.12, False, font)
    _append(bm, mesh, _face_matrix(0.0, (0, -0.36, 0)), MAIN)
    bpy.data.meshes.remove(mesh)
    if spec.kind == "vision":
        for i in (-1, 1):
            add_box(bm, (0, -0.33, i * h * 0.4), (w - 0.5, 0.05, h * 0.06), mat=ACCENT)
        add_box(bm, (0, -0.31, 0), (w - 0.3, 0.04, h - 0.3), mat=SCREEN)


def _blade(bm, spec: SignSpec, font) -> None:
    p, h = spec.width, spec.height
    add_box(bm, (0, -p / 2, 0), (0.3, p, h), mat=DARK)
    for sgn in (1, -1):
        for y in (-0.05, -p + 0.05):
            add_box(bm, (sgn * 0.17, y, 0), (0.05, 0.1, h), mat=ACCENT)
        mesh = neon_text.text_mesh(spec.text, p - 0.5, h - 0.8, 0.1, True, font)
        _append(bm, mesh, _face_matrix(sgn * 90.0, (sgn * 0.2, -p / 2, 0)), MAIN)
        bpy.data.meshes.remove(mesh)


def build_sign(
    spec: SignSpec,
    index: int,
    mats: SignMaterials,
    collection: bpy.types.Collection,
    font: bpy.types.VectorFont | None,
) -> bpy.types.Object:
    bm = bmesh.new()
    if spec.kind == "blade":
        _blade(bm, spec, font)
    else:
        _horizontal(bm, spec, font)
    mesh = bpy.data.meshes.new(f"Sign_{index:03d}")
    bm.to_mesh(mesh)
    bm.free()
    for m in mats.set_for(spec):
        mesh.materials.append(m)
    obj = bpy.data.objects.new(f"Sign_{index:03d}", mesh)
    ox, oy = OUTWARD[spec.side]
    if spec.side in ("W", "E"):
        pos = (spec.wall - 0.0, spec.along, (spec.z0 + spec.z1) / 2)
    else:
        pos = (spec.along, spec.wall, (spec.z0 + spec.z1) / 2)
    obj.location = (pos[0] + ox * 0.02, pos[1] + oy * 0.02, pos[2])
    obj.rotation_euler = (0.0, 0.0, math.radians(SIDE_ROT[spec.side]))
    collection.objects.link(obj)
    return obj
