import math

import bmesh
import bpy
from mathutils import Matrix, Vector

from your_package.bl.building_props_plan import Awning, Blade, Downspout
from your_package.bl.facade_block import BuildingSpec, faces
from your_package.bl.facade_prims import Shell, smooth_by_angle, to_world
from your_package.bl.facade_signs import sign_materials
from your_package.bl.mesh_kit import to_object
from your_package.bl.neon_text import load_font, text_mesh
from your_package.bl.shop_signs import PALETTES
from your_package.bl.simple_materials import plain_material

SPOUT_R = 0.045
SPOUT_N = 0.2
BRACKET_STEP = 1.5
AWNING_COLORS = (
    (0.38, 0.05, 0.05),
    (0.05, 0.1, 0.28),
    (0.08, 0.25, 0.14),
    (0.75, 0.55, 0.12),
    (0.78, 0.75, 0.68),
)
AW_ATTACH_V = 3.42
AW_REACH = 1.1
AW_THICK = 0.02
BLADE_N = (0.06, 0.52)
BLADE_T = 0.09
TEXT_DEPTH = 0.012
METAL, AW0 = 0, 1
SIGN0 = AW0 + len(AWNING_COLORS)
SIDE_PLUS = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
SIDE_MINUS = Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def _spout(shell: Shell, s: Downspout) -> None:
    y = -SPOUT_N
    shell.bar(Vector((s.u, y, s.v0 + 0.05)), Vector((s.u, y, s.v1)), SPOUT_R, METAL)
    shell.bar(Vector((s.u, y, s.v0)), Vector((s.u, y, s.v0 + 0.3)), SPOUT_R * 1.35, METAL)
    v = s.v0 + 0.8
    while v < s.v1 - 0.2:
        shell.bar(Vector((s.u, 0.0, v)), Vector((s.u, y, v)), 0.012, METAL)
        shell.bar(Vector((s.u, y, v)), Vector((s.u, y, v + 0.03)), SPOUT_R * 1.25, METAL)
        v += BRACKET_STEP


def _text_side(
    shell: Shell,
    text: str,
    u: float,
    v_mid: float,
    mat: int,
    plus: bool,
    font: bpy.types.VectorFont,
) -> None:
    n_mid = (BLADE_N[0] + BLADE_N[1]) / 2
    mesh = text_mesh(text, 0.32, 1.25, TEXT_DEPTH, stacked=True, font=font, resolution=3)
    off = BLADE_T / 2 + TEXT_DEPTH / 2
    m = Matrix.Translation((u + (off if plus else -off), -n_mid, v_mid)) @ (
        SIDE_PLUS if plus else SIDE_MINUS
    )
    created = {vert.index: shell.bm.verts.new(m @ vert.co) for vert in mesh.vertices}
    for poly in mesh.polygons:
        face = shell.bm.faces.new([created[i] for i in poly.vertices])
        face.material_index = mat
    bpy.data.meshes.remove(mesh)


def _blade(shell: Shell, b: Blade, font: bpy.types.VectorFont) -> None:
    pal = b.palette
    shell.box((b.u - BLADE_T / 2, b.u + BLADE_T / 2), BLADE_N, (b.v0, b.v1), SIGN0 + 2 * pal, 0.008)
    for v in (b.v0 + 0.15, b.v1 - 0.15):
        shell.bar(Vector((b.u, 0.0, v)), Vector((b.u, -BLADE_N[0] - 0.02, v)), 0.012, METAL)
    for plus in (True, False):
        _text_side(shell, b.text, b.u, (b.v0 + b.v1) / 2, SIGN0 + 2 * pal + 1, plus, font)


def _awning(shell: Shell, a: Awning) -> None:
    ua, ub = a.bay * 3.0 + 0.12, a.bay * 3.0 + 2.88
    drop = AW_REACH * math.tan(math.radians(a.tilt_deg))
    vt, vf = AW_ATTACH_V, AW_ATTACH_V - drop
    skew = a.skew * AW_REACH
    top = [
        (ua, -0.06, vt),
        (ub, -0.06, vt),
        (ub + skew, -AW_REACH, vf - 0.05 * a.skew * 4),
        (ua + skew, -AW_REACH, vf),
    ]
    bot = [(x, y, z - AW_THICK) for x, y, z in top]
    bm = shell.bm
    tv = [bm.verts.new(p) for p in top]
    bv = [bm.verts.new(p) for p in bot]
    quads = [tv, bv[::-1]] + [[tv[i], tv[(i + 1) % 4], bv[(i + 1) % 4], bv[i]] for i in range(4)]
    for q in quads:
        f = bm.faces.new(q)
        f.material_index = AW0 + a.color
    shell.box((ua, ub), (AW_REACH - 0.01, AW_REACH + 0.01), (vf - 0.2, vf), AW0 + a.color)
    for u in (ua, ub):
        shell.bar(
            Vector((u, -0.05, vt - 0.3)), Vector((u, -AW_REACH + 0.04, vf - 0.1)), 0.011, METAL
        )


def build_attachments(
    specs: tuple[BuildingSpec, ...],
    spouts: tuple[Downspout, ...],
    blades: tuple[Blade, ...],
    awnings: tuple[Awning, ...],
    coll: bpy.types.Collection,
) -> int:
    mats = [
        plain_material("downspout", (0.16, 0.17, 0.18), 0.45, 0.7),
        *[plain_material(f"awning_{i}", c, 0.85) for i, c in enumerate(AWNING_COLORS)],
        *sign_materials(),
    ]
    assert len(sign_materials()) == 2 * len(PALETTES) + 1
    font = load_font()
    count = 0
    for spec in specs:
        for face in faces(spec):
            name = face.plan.name
            shell = Shell()
            mine = 0
            for s in spouts:
                if (s.building, s.face) == (spec.name, name):
                    _spout(shell, s)
                    mine += 1
            for b in blades:
                if (b.building, b.face) == (spec.name, name):
                    _blade(shell, b, font)
                    mine += 1
            for a in awnings:
                if (a.building, a.face) == (spec.name, name):
                    _awning(shell, a)
                    mine += 1
            if not mine:
                shell.bm.free()
                continue
            to_world(shell.bm, face.origin, face.rot_deg)
            bmesh.ops.recalc_face_normals(shell.bm, faces=shell.bm.faces)
            smooth_by_angle(shell.bm)
            to_object(f"{spec.name}_{name}_attach", shell.bm, mats, coll)
            count += mine
    return count
