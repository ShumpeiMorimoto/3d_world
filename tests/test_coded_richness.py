import math

from your_package.bl.coded.check import MeshData, check_fine
from your_package.bl.coded.check_richness import richness_metrics
from your_package.bl.coded.spec import Spec

CUBE_V = [(x, y, z) for z in (0.0, 1.0) for y in (0.0, 1.0) for x in (0.0, 1.0)]
CUBE_T = [
    (0, 2, 1), (1, 2, 3), (4, 5, 6), (5, 7, 6), (0, 1, 4), (1, 5, 4),
    (2, 6, 3), (3, 6, 7), (0, 4, 2), (2, 4, 6), (1, 3, 5), (3, 7, 5),
]  # fmt: skip
PROP = Spec("t", "prop", (1.0, 1.0, 1.0), grade="fine")


def cube(size: float, at: tuple[float, float, float], base: int) -> tuple[list, list]:
    verts = [(at[0] + x * size, at[1] + y * size, at[2] + z * size) for x, y, z in CUBE_V]
    return verts, [(a + base, b + base, c + base) for a, b, c in CUBE_T]


def prism(n: int, r: float, h: float) -> tuple[list, list]:
    ring = [
        (r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)
    ]
    verts = [(x, y, 0.0) for x, y in ring] + [(x, y, h) for x, y in ring]
    tris = []
    for i in range(n):
        j = (i + 1) % n
        tris += [(i, j, n + j), (i, n + j, n + i)]
    for i in range(1, n - 1):
        tris += [(0, i + 1, i), (n, n + i, n + i + 1)]
    return verts, tris


def mesh(parts: list[tuple[list, list]]) -> MeshData:
    verts: list = []
    tris: list = []
    for v, t in parts:
        tris += [(a + len(verts), b + len(verts), c + len(verts)) for a, b, c in t]
        verts += v
    return MeshData(verts=verts, tris=tris, colors=[0] * len(tris))


def test_cube_metrics_match_hand_values() -> None:
    v, t = cube(1.0, (0, 0, 0), 0)
    got = richness_metrics(v, t)
    assert got.nonaxis == 0.0
    assert got.tiny == 0.0
    assert abs(got.feat_edge - 12 / 6) < 1e-9


def test_small_cube_is_all_tiny() -> None:
    v, t = cube(0.05, (0, 0, 0), 0)
    assert abs(richness_metrics(v, t).tiny - 1.0) < 1e-9


def test_octagon_prism_is_mostly_off_axis() -> None:
    v, t = prism(8, 0.3, 1.0)
    got = richness_metrics(v, t)
    assert got.nonaxis > 0.7
    assert abs(got.feat_edge - 4.976) < 0.01


def test_box_only_solid_fails_fine_floor() -> None:
    cube_v, cube_t = cube(1.0, (0, 0, 0), 0)
    result = check_fine(PROP, MeshData(cube_v, cube_t, [0] * 12))
    assert not result.ok
    assert "feat_edge" in result.detail


def test_chamfered_detailed_solid_passes_fine_floor() -> None:
    result = check_fine(PROP, mesh([prism(8, 0.3, 1.0), cube(0.05, (1.0, 0, 0), 0)]))
    assert result.ok, result.detail


def test_standard_grade_is_not_checked() -> None:
    cube_v, cube_t = cube(1.0, (0, 0, 0), 0)
    std = Spec("t", "prop", (1.0, 1.0, 1.0))
    assert check_fine(std, MeshData(cube_v, cube_t, [0] * 12)).ok


def test_fine_grade_needs_a_fine_table_entry() -> None:
    cube_v, cube_t = cube(1.0, (0, 0, 0), 0)
    ship = Spec("t", "ship", (1.0, 1.0, 1.0), grade="fine")
    assert not check_fine(ship, MeshData(cube_v, cube_t, [0] * 12)).ok
