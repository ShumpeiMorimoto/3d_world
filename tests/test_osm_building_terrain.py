import pytest

from tests.terrain_fixtures import field, tilted_ground
from tests.test_osm_plan import bld, data, rect, road
from your_package.bl.osm_geo_buf import MeshBuf
from your_package.bl.osm_geo_building import build_building
from your_package.bl.osm_geo_scene import build_scene_bufs
from your_package.bl.osm_ground import FLAT, Ground
from your_package.bl.osm_plan import plan_osm
from your_package.bl.osm_plan_floor import building_base


def world():
    return data(
        [bld(1, rect(10.0, 6.0, 30.0, 26.0), height=20.0)],
        [road(5, [(-60.0, 0.0), (60.0, 0.0)])],
    )


def test_floor_is_the_median_ground_along_street_edges() -> None:
    g = tilted_ground(0.05)
    plan = plan_osm(world(), terrain=g)
    b = plan.buildings[0]
    street = [i for i, r in enumerate(b.roles) if r == "street"]
    assert street
    samples = []
    for i in street:
        a, c = b.outline[i], b.outline[(i + 1) % len(b.outline)]
        n = max(1, int(((c[0] - a[0]) ** 2 + (c[1] - a[1]) ** 2) ** 0.5 / 2.0))
        samples += [
            g(a[0] + (c[0] - a[0]) * k / n, a[1] + (c[1] - a[1]) * k / n) for k in range(n + 1)
        ]
    samples.sort()
    assert b.floor_z == pytest.approx(samples[len(samples) // 2], abs=0.1)


def test_floor_without_street_edges_uses_the_whole_outline() -> None:
    g = tilted_ground(0.05)
    outline = rect(10.0, 6.0, 30.0, 26.0)
    floor, low, _ = building_base(outline, ("back",) * 4, g)
    assert floor == pytest.approx(0.05 * 20.0, abs=0.06)
    assert low == pytest.approx(0.05 * 10.0 - 0.3)


def test_skirt_reaches_below_the_lowest_ground() -> None:
    g = tilted_ground(0.05)
    plan = plan_osm(world(), terrain=g)
    b = plan.buildings[0]
    buf = MeshBuf()
    build_building(b, buf)
    lowest = min(g(x, y) for x, y in b.outline)
    assert min(v[2] for v in buf.verts) <= lowest - 0.3 + 1e-9
    assert b.skirt_edges


def test_whole_building_is_raised_to_the_floor() -> None:
    g = tilted_ground(0.05)
    lifted = plan_osm(world(), terrain=g).buildings[0]
    flat = plan_osm(world()).buildings[0]
    a, b = MeshBuf(), MeshBuf()
    build_building(lifted, a)
    build_building(flat, b)
    assert max(v[2] for v in a.verts) == pytest.approx(max(v[2] for v in b.verts) + lifted.floor_z)
    assert len(a.trim.verts) == len(b.trim.verts)
    if b.trim.verts:
        assert max(v[2] for v in a.trim.verts) == pytest.approx(
            max(v[2] for v in b.trim.verts) + lifted.floor_z
        )


def test_flat_ground_gives_the_same_plan_and_geometry_as_before() -> None:
    default = plan_osm(world())
    explicit = plan_osm(world(), terrain=FLAT)
    assert default == explicit
    b = default.buildings[0]
    assert (b.floor_z, b.skirt_z, b.skirt_edges) == (0.0, 0.0, ())
    bufs = build_scene_bufs(default, FLAT)
    zs = {round(v[2], 6) for buf in bufs.roads.chunks.values() for v in buf.verts}
    assert zs <= {0.03, 0.06, 0.08, 0.1}
    assert bufs.terrain.tris() == 2


def test_floor_follows_the_street_side_not_the_whole_outline() -> None:
    g = Ground(field(lambda x, y: 0.05 * y))
    plan = plan_osm(world(), terrain=g)
    b = plan.buildings[0]
    assert [r for r in b.roles if r == "street"]
    assert b.floor_z < 0.05 * 16.0 - 0.2
