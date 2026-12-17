from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("tent_camp", "structure", (3.6, 3.2, 2.4))
SLOPE = ((1.7, 0.08), (0.0, 2.2))
NORMAL = (0.78, 0.625)


def _patch(k: Kit, side: int, t0: float, t1: float, y0: float, y1: float) -> None:
    (ax, az), (bx, bz) = SLOPE
    pts = []
    for t, off in ((t0, 0.0), (t1, 0.0), (t1, 0.05), (t0, 0.05)):
        x = ax + (bx - ax) * t + NORMAL[0] * off
        z = az + (bz - az) * t + NORMAL[1] * off
        pts.append((side * x, z))
    k.extrude(pts, "xz", y0, y1, "rope")


def build(k: Kit) -> None:
    k.box(0, 0, 0, 3.6, 3.0, 0.08, "log")
    k.extrude([(-1.7, 0.08), (1.7, 0.08), (0.0, 2.2)], "xz", -1.35, 1.35, "canvas")
    k.extrude([(-0.3, 1.8), (0.3, 1.8), (0.0, 2.2)], "xz", -1.4, 1.4, "red")
    k.extrude([(-0.55, 1.15), (0.55, 1.15), (0.3, 1.8), (-0.3, 1.8)], "xz", -1.38, 1.38, "red")
    k.extrude([(-0.5, 0.08), (0.5, 0.08), (0.0, 1.1)], "xz", -1.4, -1.32, "char")
    _patch(k, 1, 0.22, 0.46, 0.2, 0.95)
    _patch(k, -1, 0.5, 0.74, -1.0, -0.3)
    _patch(k, 1, 0.55, 0.72, -0.9, -0.4)
    for s in (-1, 1):
        k.cyl(0, s * 1.55, 0, 0.05, 2.45, "driftwood", seg=6)
        k.box(s * 1.9, 0.0, 0, 0.1, 0.1, 0.5, "rope")
        k.extrude(
            [(s * 1.55, 2.45), (s * 1.6, 2.45), (s * 1.72, 0.0), (s * 1.66, 0.0)],
            "yz",
            -0.02,
            0.02,
            "rope",
        )
        k.extrude(
            [(s * 1.45, 0.75), (s * 1.5, 0.75), (s * 1.95, 0.0), (s * 1.88, 0.0)],
            "xz",
            1.0,
            1.04,
            "rope",
        )
        k.extrude(
            [(s * 1.45, 0.75), (s * 1.5, 0.75), (s * 1.95, 0.0), (s * 1.88, 0.0)],
            "xz",
            -1.04,
            -1.0,
            "rope",
        )
    k.box(0, -1.65, 0, 0.9, 0.2, 0.1, "log")
