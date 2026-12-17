from math import hypot

import pytest

from tests.terrain_fixtures import field, tilted_ground
from your_package.bl.osm_geo_buf import ChunkedBuf, MeshBuf, flat_quad
from your_package.bl.osm_geo_drape import DEFLECTION_M, MAX_EDGE_M, deflection, drape, split_face
from your_package.bl.osm_geo_roads import Z_MARK, Z_ROAD, Z_WALK
from your_package.bl.osm_geo_terrain import GROUND_HALF_M, build_terrain
from your_package.bl.osm_ground import FLAT, Ground


def area(p: list[tuple[float, float, float]]) -> float:
    return (
        abs(
            sum(
                p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1]
                for i in range(len(p))
            )
        )
        / 2
    )


def quad_buf(
    z: float, half_l: float = 20.0, half_w: float = 6.0, ux: float = 1.0, uy: float = 0.0
) -> MeshBuf:
    buf = MeshBuf()
    flat_quad(buf, 3.0, 4.0, ux, uy, half_l, half_w, z, "asphalt")
    return buf


def bumpy() -> Ground:
    return Ground(field(lambda x, y: 3.0 * ((x // 5) % 2) * 0.02 + 0.03 * y))


@pytest.mark.parametrize("ux,uy", [(1.0, 0.0), (0.6, 0.8)])
def test_every_edge_is_at_most_six_metres(ux: float, uy: float) -> None:
    buf = quad_buf(Z_ROAD, ux=ux, uy=uy)
    drape(buf, tilted_ground())
    for f in buf.faces:
        for k in range(len(f)):
            a, b = buf.verts[f[k]], buf.verts[f[(k + 1) % len(f)]]
            assert hypot(b[0] - a[0], b[1] - a[1]) <= MAX_EDGE_M + 1e-6


def test_splitting_keeps_the_area() -> None:
    p = [(0.0, 0.0, 0.0), (23.0, 0.0, 0.0), (23.0, 9.0, 0.0), (0.0, 9.0, 0.0)]
    assert sum(area(q) for q in split_face(p)) == pytest.approx(area(p))
    ring = [
        (
            5 * __import__("math").cos(t / 8 * 6.2832),
            5 * __import__("math").sin(t / 8 * 6.2832),
            0.0,
        )
        for t in range(8)
    ]
    big = [(x * 3, y * 3, 0.0) for x, y, _ in ring]
    assert sum(area(q) for q in split_face(big)) == pytest.approx(area(big))


def test_vertices_gain_the_ground_height() -> None:
    g = tilted_ground(0.05)
    buf = quad_buf(Z_ROAD)
    drape(buf, g)
    for x, y, z in buf.verts:
        assert z == pytest.approx(Z_ROAD + g(x, y))


def test_flat_ground_leaves_the_mesh_untouched() -> None:
    buf = quad_buf(Z_ROAD)
    before = (list(buf.verts), list(buf.faces), list(buf.colors))
    drape(buf, FLAT)
    assert (buf.verts, buf.faces, buf.colors) == before


def surface_z(buf: MeshBuf, x: float, y: float) -> float | None:
    for f in buf.faces:
        pts = [buf.verts[i] for i in f]
        for k in range(1, len(pts) - 1):
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = pts[0], pts[k], pts[k + 1]
            det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(det) < 1e-12:
                continue
            u = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / det
            v = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / det
            if min(u, v, 1 - u - v) >= -1e-9:
                return u * az + v * bz + (1 - u - v) * cz
    return None


def test_layers_keep_their_order_over_bending_ground() -> None:
    g = bumpy()
    layers = []
    for z, half_l, half_w, ux, uy in (
        (Z_WALK, 31.0, 9.0, 1.0, 0.0),
        (Z_ROAD, 26.0, 5.0, 0.995, 0.0998),
        (Z_MARK, 17.0, 0.9, 0.98, -0.199),
    ):
        buf = quad_buf(z, half_l=half_l, half_w=half_w, ux=ux, uy=uy)
        drape(buf, g)
        layers.append(buf)
    checked = 0
    for i in range(-14, 15):
        x, y = 3.0 + i * 1.07 * 0.98, 4.0 - i * 1.07 * 0.199
        walk, road, mark = (surface_z(b, x, y) for b in layers)
        if walk is None or road is None or mark is None:
            continue
        assert walk < road < mark
        checked += 1
    assert checked >= 20


def test_chords_stay_within_tolerance_where_the_ground_bends() -> None:
    g = bumpy()
    buf = quad_buf(Z_ROAD, half_l=30.0)
    drape(buf, g)
    for f in buf.faces:
        for k in range(len(f)):
            a, b = buf.verts[f[k]], buf.verts[f[(k + 1) % len(f)]]
            if hypot(b[0] - a[0], b[1] - a[1]) > 1.5:
                assert deflection(a, b, g) <= DEFLECTION_M + 1e-9


def test_terrain_mesh_covers_the_world_and_matches_the_grid() -> None:
    g = tilted_ground(0.05)
    out = ChunkedBuf()
    build_terrain(g, out)
    xs = [v[0] for buf in out.chunks.values() for v in buf.verts]
    assert min(xs) == -GROUND_HALF_M and max(xs) == GROUND_HALF_M
    for buf in out.chunks.values():
        for x, y, z in buf.verts:
            if abs(x) <= 100.0 and abs(y) <= 100.0:
                assert z == pytest.approx(g(x, y))


def test_flat_terrain_is_one_quad() -> None:
    out = ChunkedBuf()
    build_terrain(FLAT, out)
    assert out.tris() == 2


def test_twisted_cell_gets_a_centre_vertex_and_flat_cell_does_not() -> None:
    twisted = Ground(field(lambda x, y: 0.4 * (1.0 if (x + y) % 10 == 0 else 0.0), half=10.0))
    plain = Ground(field(lambda x, y: 0.0, half=10.0))
    a, b = ChunkedBuf(), ChunkedBuf()
    build_terrain(twisted, a)
    build_terrain(plain, b)
    assert a.tris() > b.tris()
