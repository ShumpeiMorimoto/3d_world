from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("billboard", "structure", (14.0, 1.4, 12.3))


def build(k: Kit) -> None:
    for x in (-4.0, 4.0):
        k.box(x, 0, 0, 0.6, 0.6, 7.0, "steel", bevel=0.04)
    k.box(0, 0, 7.0, 14, 0.8, 5.3, "graphite", bevel=0.05)
    k.box(0, -0.43, 7.3, 13.2, 0.06, 4.7, "glass_dk")
    k.box(-3.0, -0.48, 8.1, 6.0, 0.05, 0.8, "cyan")
    k.box(2.0, -0.48, 9.5, 7.0, 0.05, 0.8, "magenta")
    k.box(-4.0, -0.48, 10.9, 4.0, 0.05, 0.6, "pearl")
    k.cyl(4.6, -0.52, 8.6, 1.0, 0.06, "pearl", seg=12, axis="y")
    k.box(0, 0.6, 6.85, 14, 0.8, 0.15, "steel")
    k.box(0, 0.45, 12.3 - 0.01, 13.4, 0.1, 0.01, "steel")
    k.box(0, 0.43, 7.3, 13.2, 0.06, 4.7, "steel")
    k.box(0, 0.47, 7.6, 12.4, 0.05, 4.1, "glass_dk")
    k.box(2.5, 0.52, 8.4, 7.0, 0.05, 0.7, "magenta")
    k.box(-3.0, 0.52, 10.2, 6.0, 0.05, 0.9, "cyan")
    k.box(-1.0, 0.52, 9.2, 9.0, 0.05, 0.25, "pearl")
