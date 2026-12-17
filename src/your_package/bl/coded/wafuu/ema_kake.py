from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import hip_roof
from your_package.bl.coded.spec import Spec

SPEC = Spec("ema_kake", "prop", (2.7, 0.8, 2.35))


def build(k: Kit) -> None:
    for x in (-1.1, 1.1):
        k.box(x, 0, 0, 0.14, 0.14, 2.0, "dbrown", bevel=0.02)
    for z in (0.9, 1.45):
        k.box(0, 0, z, 2.3, 0.08, 0.08, "brown")
    for row, z in enumerate((0.55, 1.1)):
        for i in range(7):
            x = -0.9 + 0.3 * i
            k.box(x, -0.07, z, 0.22, 0.04, 0.3, "tan" if (i + row) % 2 else "cream")
    k.box(0, 0, 1.85, 2.4, 0.2, 0.15, "dbrown")
    hip_roof(k, 0, 0, 2.0, 2.4, 0.5, 0.35, "kawara", over=0.15)
