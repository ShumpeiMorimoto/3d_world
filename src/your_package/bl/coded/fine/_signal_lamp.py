import math

from your_package.bl.coded.fine._shapes2d import arc
from your_package.bl.coded.prim import Kit


def lamp(k: Kit, x: float, z: float, y_face: float, color: str, r: float, hood: float) -> None:
    k.lathe(
        [(0, 0), (r, 0), (r, -0.02), (r * 0.5, -0.06), (0, -0.065)],
        color,
        seg=8,
        axis="y",
        at=(x, y_face, z),
    )
    outer = arc(x, z, r * 1.32, math.radians(-10), math.radians(190), 4)
    inner = arc(x, z, r * 1.1, math.radians(190), math.radians(-10), 4)
    k.extrude(outer + inner, "xz", y_face - hood, y_face, "graphite")
