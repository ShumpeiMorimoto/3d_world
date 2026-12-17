from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("engai", "prop", (1.8, 0.5, 0.5))


def build(k: Kit) -> None:
    k.box(0, 0, 0.4, 1.8, 0.5, 0.06, "tan", bevel=0.02)
    for x in (-0.8, 0.8):
        for y in (-0.18, 0.18):
            k.box(x, y, 0, 0.08, 0.08, 0.4, "brown")
    k.box(-0.4, 0, 0.46, 0.5, 0.4, 0.04, "red")
