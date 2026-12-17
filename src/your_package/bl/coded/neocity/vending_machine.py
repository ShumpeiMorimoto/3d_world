from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("vending_machine", "prop", (1.1, 0.8, 2.0), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 0, 1.1, 0.8, 0.15, "graphite")
    k.box(0, 0, 0.15, 1.1, 0.8, 1.85, "pearl", bevel=0.05)
    k.box(0, -0.42, 0.6, 0.86, 0.06, 1.25, "glass_dk")
    for z, c in ((0.8, "cyan"), (1.2, "magenta"), (1.6, "orange")):
        k.box(0, -0.46, z, 0.7, 0.04, 0.12, c)
    k.box(0, -0.42, 0.25, 0.5, 0.06, 0.2, "graphite")
