from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

S = 1.8
SPEC = Spec("drone", "vehicle", (1.8 * S, 1.55 * S, 0.7 * S), symmetric=True)


def build(k: Kit) -> None:
    for sx in (-1, 1):
        k.box(sx * 0.2 * S, 0, 0.0, 0.06 * S, 0.6 * S, 0.3 * S, "graphite")
    k.box(0, 0, 0.25 * S, 0.6 * S, 0.6 * S, 0.25 * S, "pearl", bevel=0.06 * S)
    k.box(0, -0.32 * S, 0.28 * S, 0.3 * S, 0.1 * S, 0.2 * S, "glass_dk", bevel=0.03 * S)
    k.box(0, 0, 0.4 * S, 1.6 * S, 0.12 * S, 0.07 * S, "graphite", rz=0.785)
    k.box(0, 0, 0.4 * S, 1.6 * S, 0.12 * S, 0.07 * S, "graphite", rz=-0.785)
    k.box(0, 0.32 * S, 0.3 * S, 0.3 * S, 0.05 * S, 0.06 * S, "magenta")
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 0.57 * S, sy * 0.57 * S
            k.cyl(x, y, 0.47 * S, 0.07 * S, 0.2 * S, "steel", seg=8)
            k.box(x, y, 0.66 * S, 0.7 * S, 0.07 * S, 0.03 * S, "cyan", rz=0.5 * sx)
