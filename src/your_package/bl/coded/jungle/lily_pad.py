from your_package.bl.coded.jungle._green import lump
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("lily_pad", "plant", (1.98, 1.85, 0.3))


def build(k: Kit) -> None:
    for x, y, r, c in (
        (-0.6, 0.2, 0.5, "palm"),
        (0.5, -0.3, 0.45, "olive"),
        (0.4, 0.6, 0.35, "olive"),
        (-0.4, -0.6, 0.35, "olive"),
    ):
        k.cyl(x, y, 0.0, r, 0.05, c, seg=8)
    lump(k, 91, (0.4, 0.4, 0.25), (0.5, -0.3, 0.05), ("pink", "pink", "pink"), 8)
    lump(k, 92, (0.3, 0.3, 0.2), (-0.6, 0.2, 0.05), ("yellow", "yellow", "yellow"), 7)
