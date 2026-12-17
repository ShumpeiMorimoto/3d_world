from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("flag_pole", "prop", (1.9, 0.9, 3.8))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.07, 3.6, "log", seg=6, r2=0.05)
    k.cyl(0, 0, 3.6, 0.1, 0.12, "yellow", seg=6)
    k.extrude(
        [(0.07, 3.45), (1.6, 3.45), (1.35, 3.1), (1.6, 2.75), (0.07, 2.75)],
        "xz",
        -0.02,
        0.02,
        "red",
    )
    k.extrude(
        [(0.07, 3.22), (1.45, 3.22), (1.35, 3.1), (1.45, 2.98), (0.07, 2.98)],
        "xz",
        -0.03,
        0.03,
        "yellow",
    )
    k.box(0, 0, 0, 0.8, 0.8, 0.3, "snow", top=(0.4, 0.4))
    k.box(0.4, -0.3, 0, 0.6, 0.4, 0.14, "snow")
