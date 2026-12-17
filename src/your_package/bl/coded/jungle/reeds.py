from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("reeds", "plant", (0.75, 1.12, 2.2))


def build(k: Kit) -> None:
    for i in range(10):
        a = 0.63 * i
        lean = 0.15 + 0.1 * (i % 3)
        h = 1.6 + 0.12 * (i % 4)
        c = ("olive", "palm_hi", "palm")[i % 3]
        k.extrude(
            [(0.0, 0.0), (0.07, 0.0), (0.07 + lean * 1.0, h), (lean, h)],
            "xz",
            -0.025,
            0.025,
            c,
            rz=a,
            at=(0.2 * ((i % 3) - 1), 0.15 * ((i % 4) - 1)),
        )
    for x, y in ((0.1, 0.1), (-0.3, -0.2)):
        k.cyl(x, y, 1.6, 0.06, 0.4, "log", seg=6)
        k.cyl(x, y, 1.9, 0.015, 0.3, "olive", seg=6)
