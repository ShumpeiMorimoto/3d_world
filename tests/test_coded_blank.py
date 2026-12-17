from tests.test_coded_sides import MeshData, add_box
from your_package.bl.coded.check import check_blank, check_mesh
from your_package.bl.coded.check_blank import blank_areas
from your_package.bl.coded.spec import Spec

TOWER = Spec("t", "tower", (12.0, 12.0, 6.0))
PROP = Spec("p", "prop", (12.0, 12.0, 6.0))
HALF = 6.0


def shell(w: float = 12.0, d: float = 12.0, h: float = 6.0) -> MeshData:
    mesh = MeshData([], [], [])
    add_box(mesh, (0, 0, 0), (w, d, h), 0)
    return mesh


def windows(mesh: MeshData, sides: str, color: int = 1) -> None:
    for x in (-4.2, -1.8, 0.6, 3.0):
        for z in (0.4, 1.6):
            if "f" in sides:
                add_box(mesh, (x + 0.6, -HALF - 0.05, z), (1.2, 0.1, 1.0), color)
            if "b" in sides:
                add_box(mesh, (x + 0.6, HALF + 0.05, z), (1.2, 0.1, 1.0), color)
            if "l" in sides:
                add_box(mesh, (-HALF - 0.05, x + 0.6, z), (0.1, 1.2, 1.0), color)
            if "r" in sides:
                add_box(mesh, (HALF + 0.05, x + 0.6, z), (0.1, 1.2, 1.0), color)


def pillars(mesh: MeshData) -> None:
    for p in (-5.0, -3.0, -1.0, 1.0, 3.0, 5.0):
        add_box(mesh, (p, -HALF - 0.075, 0), (0.3, 0.15, 4.0), 0)
        add_box(mesh, (p, HALF + 0.075, 0), (0.3, 0.15, 4.0), 0)
        add_box(mesh, (-HALF - 0.075, p, 0), (0.15, 0.3, 4.0), 0)
        add_box(mesh, (HALF + 0.075, p, 0), (0.15, 0.3, 4.0), 0)


def test_plain_box_fails() -> None:
    result = check_blank(TOWER, shell())
    assert not result.ok and "4 sides" in result.detail


def test_windows_on_every_side_pass() -> None:
    mesh = shell()
    windows(mesh, "fblr")
    assert check_blank(TOWER, mesh).ok


def test_same_colour_relief_counts_as_detail() -> None:
    mesh = shell()
    pillars(mesh)
    assert max(blank_areas(mesh).values()) < 6.0
    assert check_blank(TOWER, mesh).ok


def test_two_plain_sides_are_allowed_but_three_are_not() -> None:
    mesh = shell()
    windows(mesh, "fb")
    assert check_blank(TOWER, mesh).ok
    mesh = shell()
    windows(mesh, "f")
    assert not check_blank(TOWER, mesh).ok


def test_crenellated_plain_wall_fails() -> None:
    mesh = shell(14.0, 10.0, 5.0)
    for i in range(-3, 4):
        add_box(mesh, (i * 2.0, -4.85, 5.0), (1.0, 0.3, 0.8), 0)
        add_box(mesh, (i * 2.0, 4.85, 5.0), (1.0, 0.3, 0.8), 0)
    assert not check_blank(TOWER, mesh).ok


def test_facets_of_a_curved_wall_merge_into_one_plain_surface() -> None:
    import math

    mesh = MeshData([], [], [])
    n, r, h = 16, 4.0, 4.0
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        base = len(mesh.verts)
        mesh.verts += [
            (r * math.cos(a0), r * math.sin(a0), 0.0),
            (r * math.cos(a1), r * math.sin(a1), 0.0),
            (r * math.cos(a1), r * math.sin(a1), h),
            (r * math.cos(a0), r * math.sin(a0), h),
        ]
        mesh.tris += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
        mesh.colors += [0, 0]
    assert max(blank_areas(mesh).values()) > 7.0


def test_unchecked_kind_skips_blank() -> None:
    assert check_blank(PROP, shell()).detail == "n/a"


def test_check_mesh_includes_blank() -> None:
    names = [r.name for r in check_mesh(TOWER, shell())]
    assert "blank" in names
