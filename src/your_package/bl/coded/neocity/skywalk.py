from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("skywalk", "structure", (20.4, 3.4, 7.3), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 4.6, 12, 3.2, 0.5, "silver")
    k.box(0, 0, 5.1, 12, 3.2, 2.2, "glass", bevel=0.1)
    for x in (-6.0, -3.0, 0.0, 3.0, 6.0):
        k.box(x, 0, 5.1, 0.25, 3.3, 2.3, "silver")
    k.box(0, 0, 4.45, 12, 3.3, 0.12, "cyan")
    for sx in (-1, 1):
        for i in range(8):
            k.box(
                sx * (6.25 + 0.5 * i),
                0,
                0,
                0.5,
                2.4,
                4.6 - 0.575 * i,
                "pearl" if i % 2 else "silver",
            )
        for sy in (-1, 1):
            k.extrude(
                [(6.0, 5.6), (10.0, 0.9), (10.0, 1.1), (6.0, 5.8)],
                "xz",
                sy * 1.2 - 0.05,
                sy * 1.2 + 0.05,
                "steel",
                rz=0.0 if sx > 0 else 3.14159,
            )
    k.box(0, 0, 0, 1.2, 1.2, 4.6, "graphite", bevel=0.05)
