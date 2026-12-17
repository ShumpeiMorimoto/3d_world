from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("waypost", "prop", (2.0, 0.9, 2.45))


def arrow(k: Kit, z: float, rz: float, color: str) -> None:
    pts = [(0.0, z), (0.8, z), (1.0, z + 0.14), (0.8, z + 0.28), (0.0, z + 0.28)]
    k.extrude(pts, "xz", -0.04, 0.04, color, rz=rz)
    k.extrude(
        [(0.1, z + 0.1), (0.7, z + 0.1), (0.7, z + 0.18), (0.1, z + 0.18)],
        "xz",
        -0.05,
        0.05,
        "log",
        rz=rz,
    )


def build(k: Kit) -> None:
    k.box(0, 0, 0, 0.6, 0.6, 0.25, "stone")
    k.box(0, 0, 0.25, 0.16, 0.16, 2.1, "log")
    arrow(k, 1.9, 0.15, "plank")
    arrow(k, 1.5, 3.3, "red")
    arrow(k, 1.1, -0.6, "plank")
    k.box(0, 0, 2.35, 0.26, 0.26, 0.1, "snow")
    k.box(0.4, -0.3, 0, 0.7, 0.4, 0.16, "snow")
