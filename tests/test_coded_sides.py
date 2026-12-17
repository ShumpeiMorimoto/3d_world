from your_package.bl.coded.check import MeshData, check_sides
from your_package.bl.coded.spec import Spec

CUBE_V = [(x, y, z) for z in (0.0, 1.0) for y in (0.0, 1.0) for x in (0.0, 1.0)]
CUBE_T = [
    (0, 2, 1), (1, 2, 3), (4, 5, 6), (5, 7, 6), (0, 1, 4), (1, 5, 4),
    (2, 6, 3), (3, 6, 7), (0, 4, 2), (2, 4, 6), (1, 3, 5), (3, 7, 5),
]  # fmt: skip
HOUSE = Spec("h", "building", (6.0, 5.0, 3.0))


def add_box(
    mesh: MeshData, c: tuple[float, float, float], size: tuple[float, float, float], color: int
) -> None:
    base = len(mesh.verts)
    mesh.verts += [
        (c[0] + (x - 0.5) * size[0], c[1] + (y - 0.5) * size[1], c[2] + z * size[2])
        for x, y, z in CUBE_V
    ]
    mesh.tris += [(a + base, b + base, d + base) for a, b, d in CUBE_T]
    mesh.colors += [color] * 12


def house() -> MeshData:
    mesh = MeshData([], [], [])
    add_box(mesh, (0, 0, 0), (6.0, 5.0, 3.0), 0)
    return mesh


def test_plain_box_building_fails_sides() -> None:
    assert not check_sides(HOUSE, house()).ok


def test_elements_on_all_four_sides_pass() -> None:
    mesh = house()
    for sx, sy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        pos = (sx * 3.0 if sx else 0.0, sy * 2.5 if sy else 0.0, 0.5)
        size = (0.1, 2.0, 1.2) if sx else (2.0, 0.1, 1.2)
        for color in (1, 2):
            add_box(
                mesh, (pos[0] + sx * 0.05 * color, pos[1] + sy * 0.05 * color, pos[2]), size, color
            )
    assert check_sides(HOUSE, mesh).ok


def test_one_plain_back_fails_even_if_front_is_rich() -> None:
    mesh = house()
    for color in (1, 2):
        add_box(mesh, (0, -2.5 - 0.05 * color, 0.5), (2.0, 0.1, 1.2), color)
    result = check_sides(HOUSE, mesh)
    assert not result.ok and "back" in result.detail


def test_elements_hidden_inside_the_wall_do_not_count() -> None:
    mesh = house()
    for color in (1, 2):
        add_box(mesh, (0, 2.0, 0.5), (2.0, 0.5, 1.2), color)
    assert not check_sides(HOUSE, mesh).ok
