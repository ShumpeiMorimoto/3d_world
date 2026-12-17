from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("car_pod", "vehicle", (1.95, 2.7, 1.5))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 1.4, 2.4, 0.25, "graphite", bevel=0.05)
    k.blob(0, 0, 0.55, 0.95, 1.4, 0.5, "pearl")
    k.blob(0, -0.1, 0.95, 0.75, 1.0, 0.55, "glass_dk")
    k.box(0, -1.3, 0.45, 1.0, 0.1, 0.12, "cyan")
    k.box(0, 1.3, 0.45, 0.9, 0.1, 0.12, "magenta")
    for sx in (-1, 1):
        k.box(sx * 0.95, 0, 0.5, 0.05, 1.4, 0.08, "cyan")
        for sy in (-1, 1):
            k.cyl(sx * 0.7, sy * 0.9, 0.0, 0.26, 0.12, "cyan", seg=10)
