from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("flag_pole", "prop", (2.05, 0.6, 6.4))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 0.6, 0.6, 0.4, "stone")
    k.cyl(0, 0, 0.4, 0.1, 5.6, "dbrown", seg=6, r2=0.07)
    k.cyl(0, 0, 6.0, 0.13, 0.4, "yellow", seg=6, r2=0.02)
    k.extrude(
        [(0.08, 5.9), (1.75, 5.75), (1.3, 5.4), (1.75, 5.05), (0.08, 4.9)], "xz", -0.03, 0.03, "red"
    )
    k.extrude(
        [(0.08, 5.55), (1.45, 5.5), (1.2, 5.4), (1.45, 5.3), (0.08, 5.25)],
        "xz",
        -0.04,
        0.04,
        "yellow",
    )
