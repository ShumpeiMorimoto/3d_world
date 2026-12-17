from math import cos, radians, sin

from tests.street_world import World, front
from your_package.bl.osm_plan_assets import DIMS
from your_package.bl.osm_plan_prop_stats import PROP_NAMES
from your_package.bl.osm_plan_types import Attach, Point


def props(world: World) -> list[Attach]:
    return world.of(*PROP_NAMES)


def inside_box(a: Attach, p: Point, pad: float = 0.0) -> bool:
    w, d, _ = DIMS[a.name]
    f = front(a)
    dx, dy = p[0] - a.x, p[1] - a.y
    along = dx * f[0] + dy * f[1]
    across = -dx * f[1] + dy * f[0]
    return abs(along) <= d / 2 + pad and abs(across) <= w / 2 + pad


def body_points(a: Attach, step: float = 0.4) -> list[Point]:
    w, d, _ = DIMS[a.name]
    f = front(a)
    lx, ly = -f[1], f[0]
    nu, nv = max(1, round(w / step)), max(1, round(d / step))
    return [
        (
            a.x + lx * w * (i / nu - 0.5) + f[0] * d * (j / nv - 0.5),
            a.y + ly * w * (i / nu - 0.5) + f[1] * d * (j / nv - 0.5),
        )
        for i in range(nu + 1)
        for j in range(nv + 1)
    ]


def z_overlap(a: Attach, b: Attach) -> bool:
    ha, hb = DIMS[a.name][2] * a.scale, DIMS[b.name][2] * b.scale
    return a.z < b.z + hb and b.z < a.z + ha


def arch_axis(a: Attach) -> Point:
    r = radians(a.rot_deg)
    return -sin(r), cos(r)


__all__ = ["arch_axis", "body_points", "inside_box", "props", "z_overlap"]
