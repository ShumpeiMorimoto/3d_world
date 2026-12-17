from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("lookout_wood", "structure", (3.6, 3.6, 6.2))


def build(k: Kit) -> None:
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(sx * 1.4, sy * 1.4, 0, 0.14, 4.2, "log", seg=6, r2=0.11)
    for z in (1.2, 2.6):
        for s in (-1, 1):
            k.box(0, s * 1.4, z, 2.9, 0.1, 0.12, "driftwood")
            k.box(s * 1.4, 0, z, 0.1, 2.9, 0.12, "driftwood")
    for i in range(7):
        k.box(-1.5 + i * 0.5, 0, 4.2, 0.46, 3.4, 0.12, "plank")
    for s in (-1, 1):
        k.box(0, s * 1.6, 4.32, 3.2, 0.08, 0.1, "driftwood")
        k.box(0, s * 1.6, 4.9, 3.2, 0.08, 0.1, "driftwood")
        k.box(s * 1.6, 0, 4.9, 0.08, 3.2, 0.1, "driftwood")
    k.box(0, 0, 5.2, 3.8, 3.8, 0.2, "log")
    k.box(0, 0, 5.4, 3.6, 3.6, 0.8, "thatch", top=(0.6, 0.6))
    for i in range(6):
        k.box(0.0, -1.62, 0.3 + i * 0.65, 0.7, 0.07, 0.07, "rope")
