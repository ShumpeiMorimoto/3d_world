from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("bridge_rope", "structure", (10.0, 1.6, 1.8))


def sag(x: float) -> float:
    return 0.5 * (x / 4.6) ** 2 - 0.5


def build(k: Kit) -> None:
    for s in (-1, 1):
        for sy in (-0.7, 0.7):
            k.cyl(s * 4.9, sy, 0, 0.1, 1.8, "log", seg=6)
    for i in range(11):
        x = -4.5 + 0.9 * i
        k.box(x, 0, 0.9 + sag(x), 0.7, 1.3, 0.08, "plank", rz=0.0)
    for sy in (-0.65, 0.65):
        pts = [(-4.9 + 0.7 * j, 1.55 + sag(-4.9 + 0.7 * j) * 0.9) for j in range(15)]
        top = [(x, z + 0.06) for x, z in pts]
        k.extrude(
            top + [(x, z - 0.06) for x, z in reversed(pts)], "xz", sy - 0.04, sy + 0.04, "rope"
        )
        for j in range(0, 15, 2):
            x, z = pts[j]
            k.box(x, sy, 0.95 + sag(x), 0.05, 0.05, z - 0.95 - sag(x), "rope")
