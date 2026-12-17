from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("pier_end", "structure", (5.2, 5.0, 3.4))


def build(k: Kit) -> None:
    for y in (-2.2, 0.0, 2.2):
        for x in (-2.3, 0.0, 2.3):
            k.cyl(x, y, 0, 0.2, 2.2 if x == 0 else 3.3, "dbrown", seg=6)
    for x in (-2.3, 0.0, 2.3):
        k.box(x, 0, 1.2, 0.14, 4.6, 0.2, "driftwood")
    k.box(0, 0, 2.0, 5.0, 0.2, 0.2, "dbrown")
    for i in range(10):
        k.box(0, -2.25 + 0.5 * i, 2.2, 5.0, 0.46, 0.2, "plank" if i % 2 else "driftwood")
    for x in (-1.6, 1.6):
        k.cyl(x, -2.0, 2.4, 0.2, 0.55, "char", seg=8)
        k.cyl(x, -2.0, 2.95, 0.26, 0.1, "rock_dk", seg=8)
    for x in (-2.3, 2.3):
        k.box(x, 0, 3.0, 0.1, 4.6, 0.1, "rope")
    k.box(0, -2.3, 3.0, 4.6, 0.1, 0.1, "rope")
    for s in (-1, 1):
        k.box(s * 2.45, 1.0, 0.6, 0.08, 0.08, 1.8, "driftwood")
    for i in range(3):
        k.box(2.45, 1.0, 0.7 + 0.55 * i, 0.08, 0.7, 0.07, "driftwood")
