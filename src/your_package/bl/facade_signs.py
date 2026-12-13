import bmesh
import bpy
from mathutils import Matrix

from your_package.bl.facade_layers import GLASS, SIGN_BAND, SIGN_OUT
from your_package.bl.facade_prims import Shell, to_world
from your_package.bl.mesh_kit import to_object
from your_package.bl.neon_text import load_font, text_mesh
from your_package.bl.shop_signs import PALETTES, Sign
from your_package.bl.simple_materials import plain_material

BOARD_V = (SIGN_BAND[0] + 0.06, SIGN_BAND[1] - 0.06)
LIT_DEPTH = 0.12
PAINTED_DEPTH = 0.05
LETTER_DEPTH = 0.014
STICKER_DEPTH = 0.004
LETTER_FILL = (0.82, 0.36)
STICKER_BOX = (0.5, 0.1)
OUT_OF_PLANE = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def sign_materials() -> list[bpy.types.Material]:
    def get(name: str, color: tuple[float, float, float], rough: float) -> bpy.types.Material:
        return bpy.data.materials.get(name) or plain_material(name, color, rough)

    mats: list[bpy.types.Material] = []
    for i, p in enumerate(PALETTES):
        mats.append(get(f"sign_board_{i}", p.board, 0.3 if p.lit else 0.5))
        mats.append(get(f"sign_letters_{i}", p.letters, 0.4))
    mats.append(get("sign_vinyl", (0.9, 0.9, 0.88), 0.4))
    return mats


def _add_text(
    bm: bmesh.types.BMesh, mesh: bpy.types.Mesh, at: tuple[float, float, float], mat: int
) -> None:
    u, n, v = at
    m = Matrix.Translation((u, -n, v)) @ OUT_OF_PLANE
    created = {vert.index: bm.verts.new(m @ vert.co) for vert in mesh.vertices}
    for poly in mesh.polygons:
        face = bm.faces.new([created[i] for i in poly.vertices])
        face.material_index = mat
    bpy.data.meshes.remove(mesh)


def build_signs(
    plan_name: str,
    signs: list[Sign],
    placement: tuple[tuple[float, float, float], float],
    coll: bpy.types.Collection,
) -> bpy.types.Object | None:
    if not signs:
        return None
    font = load_font()
    shell = Shell()
    for s in signs:
        pal = PALETTES[s.palette]
        depth = LIT_DEPTH if pal.lit else PAINTED_DEPTH
        shell.box((s.u0, s.u1), (SIGN_OUT, SIGN_OUT + depth), BOARD_V, 2 * s.palette, 0.008)
        w, h = (s.u1 - s.u0) * LETTER_FILL[0], LETTER_FILL[1]
        mesh = text_mesh(s.text, w, h, LETTER_DEPTH, font=font, bold=s.bold, resolution=3)
        n = SIGN_OUT + depth + LETTER_DEPTH / 2
        _add_text(shell.bm, mesh, ((s.u0 + s.u1) / 2, n, sum(BOARD_V) / 2), 2 * s.palette + 1)
        if s.sticker is not None:
            mesh = text_mesh(s.sticker, *STICKER_BOX, STICKER_DEPTH, font=font, resolution=2)
            n = GLASS[0] + STICKER_DEPTH / 2 + 0.0005
            _add_text(shell.bm, mesh, (s.sticker_u, n, s.sticker_v), 2 * len(PALETTES))
    to_world(shell.bm, placement[0], placement[1])
    shell.bm.normal_update()
    return to_object(f"{plan_name}_signs", shell.bm, sign_materials(), coll)
