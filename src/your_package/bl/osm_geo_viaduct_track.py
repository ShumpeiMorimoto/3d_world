from your_package.bl.osm_geo_buf import MeshBuf
from your_package.bl.osm_geo_viaduct_ribbon import edge, normals, slab
from your_package.bl.osm_plan_types import Point, Viaduct

BALLAST_HALF_M = 1.9
BALLAST_H = 0.3
RAIL_GAUGE_HALF = 0.72
RAIL_W = 0.14
RAIL_H = 0.15
SLEEPER_STEP_M = 24.0


def build_track(buf: MeshBuf, pts: tuple[Point, ...], z: float) -> None:
    if len(pts) < 2:
        return
    nrm = normals(pts)
    top = z + BALLAST_H
    slab(
        buf,
        edge(pts, nrm, BALLAST_HALF_M),
        edge(pts, nrm, -BALLAST_HALF_M),
        z,
        top,
        "rock_dk",
        "ruin_dk",
        caps=(True, True),
    )
    for sign in (1.0, -1.0):
        c = sign * RAIL_GAUGE_HALF
        slab(
            buf,
            edge(pts, nrm, c + RAIL_W / 2),
            edge(pts, nrm, c - RAIL_W / 2),
            top,
            top + RAIL_H,
            "steel",
            "steel",
        )


def build_tracks(v: Viaduct, buf: MeshBuf) -> None:
    for t in v.tracks:
        build_track(buf, t, v.z)
