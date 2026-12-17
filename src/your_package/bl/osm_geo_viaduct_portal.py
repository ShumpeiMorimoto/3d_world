from math import hypot

from your_package.bl.osm_geo_buf import MeshBuf
from your_package.bl.osm_geo_viaduct_foot import low_foot
from your_package.bl.osm_geo_viaduct_ribbon import face, prism
from your_package.bl.osm_ground import Ground
from your_package.bl.osm_plan_types import Viaduct

HEAD_H = 4.8
DEPTH_M = 1.2
MOUTH_H = 4.2
MOUTH_SIDE_M = 1.0
INSET_M = 0.03
HEAD_COLOR = "ruin_gray"
MOUTH_COLOR = "char"


def build_portal(v: Viaduct, buf: MeshBuf, ground: Ground, end: int) -> None:
    """Head wall with a dark mouth where the line runs into a hill; end 0 is the first point."""
    i, j = (0, 1) if end == 0 else (-1, -2)
    p, q = v.points[i], v.points[j]
    d = hypot(p[0] - q[0], p[1] - q[1]) or 1.0
    t = ((p[0] - q[0]) / d, (p[1] - q[1]) / d)
    half = (v.halves or (v.width / 2,) * len(v.points))[i]
    z = v.zs[i] if v.zs else v.z
    c = (p[0] + t[0] * DEPTH_M / 2, p[1] + t[1] * DEPTH_M / 2)
    side = (-t[1], t[0])
    corners = [(p[0] + side[0] * s * half, p[1] + side[1] * s * half) for s in (-1.0, 1.0)]
    z0 = low_foot(ground, *corners, p)
    prism(buf, c[0], c[1], t, DEPTH_M, half * 2, z0, z + HEAD_H, HEAD_COLOR, HEAD_COLOR)
    w = half - MOUTH_SIDE_M
    f = (p[0] - t[0] * INSET_M, p[1] - t[1] * INSET_M)
    a = (f[0] + side[0] * w, f[1] + side[1] * w)
    b = (f[0] - side[0] * w, f[1] - side[1] * w)
    face(
        buf,
        [(*a, z), (*b, z), (*b, z + MOUTH_H), (*a, z + MOUTH_H)],
        (-t[0], -t[1], 0.0),
        MOUTH_COLOR,
    )
