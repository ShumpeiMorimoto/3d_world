from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("pier_straight", "structure", (3.0, 6.0, 3.4))


def build(k: Kit) -> None:
    for y in (-2.7, 0.0, 2.7):
        for x in (-1.3, 1.3):
            k.cyl(x, y, 0, 0.18, 3.3 if y else 2.2, "dbrown", seg=6)
    for x in (-1.3, 1.3):
        k.box(x, 0, 1.2, 0.14, 5.6, 0.2, "driftwood")
        k.box(x, 0, 2.0, 0.2, 6.0, 0.2, "dbrown")
        k.box(x, 0, 3.0, 0.1, 5.6, 0.1, "rope")
    for i in range(12):
        k.box(0, -2.75 + 0.5 * i, 2.2, 3.0, 0.46, 0.2, "plank" if i % 2 else "driftwood")
