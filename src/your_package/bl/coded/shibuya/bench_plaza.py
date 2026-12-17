from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("bench_plaza", "prop", (1.8, 0.6, 0.85), symmetric=True)


def build(k: Kit) -> None:
    for sx in (-1, 1):
        k.box(sx * 0.8, 0, 0, 0.08, 0.55, 0.45, "graphite")
        k.box(sx * 0.8, 0.22, 0.45, 0.08, 0.08, 0.4, "graphite")
    for i in range(3):
        k.box(0, -0.2 + 0.2 * i, 0.43, 1.8, 0.17, 0.05, "plank")
    for z in (0.62, 0.8):
        k.box(0, 0.27, z - 0.05, 1.8, 0.04, 0.12, "plank")
    k.box(0, 0.1, 0.2, 1.6, 0.04, 0.04, "steel")
