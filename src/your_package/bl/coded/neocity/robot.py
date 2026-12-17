from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("robot", "prop", (0.85, 0.4, 1.47), symmetric=True)


def build(k: Kit) -> None:
    for sx in (-1, 1):
        k.cyl(sx * 0.15, 0, 0, 0.07, 0.5, "graphite", seg=8)
        k.box(sx * 0.36, 0, 0.55, 0.12, 0.12, 0.45, "silver")
    k.box(0, 0, 0.5, 0.55, 0.38, 0.5, "pearl", bevel=0.04)
    k.box(0, -0.2, 0.7, 0.3, 0.03, 0.2, "cyan")
    k.box(0, 0, 1.05, 0.4, 0.34, 0.3, "pearl", bevel=0.04)
    k.box(0, -0.18, 1.12, 0.32, 0.03, 0.1, "cyan")
    k.cyl(0, 0, 1.35, 0.03, 0.12, "magenta", seg=6)
