from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("anchor", "prop", (1.7, 1.0, 1.88))


def build(k: Kit) -> None:
    arms = [
        (-0.85, 0.7),
        (-0.55, 0.15),
        (0, 0.0),
        (0.55, 0.15),
        (0.85, 0.7),
        (0.62, 0.55),
        (0.45, 0.3),
        (0, 0.2),
        (-0.45, 0.3),
        (-0.62, 0.55),
    ]
    k.extrude(arms, "xz", -0.08, 0.08, "rock_dk")
    k.box(0, 0, 0.1, 0.18, 0.16, 1.6, "char")
    k.box(0, 0, 1.45, 0.14, 1.0, 0.14, "dbrown")
    k.cyl(0, -0.08, 1.7, 0.2, 0.16, "rock_dk", seg=8, axis="y")
    k.box(0, 0, 0.0, 0.3, 0.3, 0.12, "rope")
    k.box(0.5, 0, 0.0, 0.3, 0.3, 0.1, "rock_dk")
