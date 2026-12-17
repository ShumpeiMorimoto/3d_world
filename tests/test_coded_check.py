import ast
from pathlib import Path

from your_package.bl.coded.check import MeshData, check_mesh
from your_package.bl.coded.discover import HERE, list_assets
from your_package.bl.coded.spec import Spec
from your_package.bl.coded.style import STYLE

CUBE_V = [(x, y, z) for z in (0.0, 1.0) for y in (0.0, 1.0) for x in (0.0, 1.0)]
CUBE_T = [
    (0, 2, 1), (1, 2, 3), (4, 5, 6), (5, 7, 6), (0, 1, 4), (1, 5, 4),
    (2, 6, 3), (3, 6, 7), (0, 4, 2), (2, 4, 6), (1, 3, 5), (3, 7, 5),
]  # fmt: skip
SPEC = Spec("t", "prop", (1.0, 1.0, 1.0), symmetric=True)


def cube(**over: object) -> MeshData:
    verts = [(x - 0.5, y - 0.5, z) for x, y, z in CUBE_V]
    base = MeshData(verts=verts, tris=list(CUBE_T), colors=[0] * 12)
    for key, value in over.items():
        setattr(base, key, value)
    return base


def failed(spec: Spec, mesh: MeshData) -> set[str]:
    return {r.name for r in check_mesh(spec, mesh) if not r.ok}


def test_valid_cube_passes_every_check() -> None:
    assert failed(SPEC, cube()) == set()


def test_too_many_triangles_fails() -> None:
    n = STYLE["prop"].max_tris + 1
    mesh = cube(tris=CUBE_T * (n // 12 + 1), colors=[0] * (12 * (n // 12 + 1)))
    assert "tris" in failed(SPEC, mesh)


def test_too_many_colors_fails() -> None:
    assert "colors" in failed(SPEC, cube(colors=list(range(12))))


def test_wrong_size_fails() -> None:
    assert "size" in failed(Spec("t", "prop", (1.0, 1.0, 2.0)), cube())


def test_floating_base_fails() -> None:
    mesh = cube(verts=[(x - 0.5, y - 0.5, z + 0.3) for x, y, z in CUBE_V])
    assert "base_z0" in failed(SPEC, mesh)


def test_thin_bevel_fails() -> None:
    assert "bevel" in failed(SPEC, cube(bevels=[0.005]))


def test_segments_outside_range_fail() -> None:
    assert "segs" in failed(SPEC, cube(segs=[4]))
    assert "segs" in failed(SPEC, cube(segs=[24]))


def test_asymmetric_mesh_fails_when_symmetry_required() -> None:
    mesh = cube(verts=[(x - 0.2 if x else x - 0.5, y - 0.5, z) for x, y, z in CUBE_V])
    assert "symmetry" in failed(SPEC, mesh)
    assert "symmetry" not in failed(Spec("t", "prop", (1.0, 1.0, 1.0)), mesh)


def test_flipped_part_fails() -> None:
    mesh = cube(tris=[(a, c, b) for a, b, c in CUBE_T])
    assert "faces" in failed(SPEC, mesh)


def test_zero_width_face_fails() -> None:
    mesh = cube(tris=[*CUBE_T, (0, 1, 1)], colors=[0] * 13)
    assert "faces" in failed(SPEC, mesh)


def test_every_asset_file_declares_a_spec_named_after_itself() -> None:
    for theme in (p.name for p in HERE.iterdir() if p.is_dir() and p.name != "__pycache__"):
        for stem in list_assets(theme):
            tree = ast.parse(Path(HERE / theme / f"{stem}.py").read_text("utf-8"))
            specs = [
                n.value
                for n in tree.body
                if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "SPEC"
            ]
            assert specs and isinstance(specs[0], ast.Call)
            args = specs[0].args
            assert ast.literal_eval(args[0]) == stem
            assert ast.literal_eval(args[1]) in STYLE
