from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("ropeway_pylon", "structure", (2.6, 3.0, 11.1))


def build(k: Kit) -> None:
    for x in (-0.8, 0.8):
        for s in (-1, 1):
            k.extrude(
                [(s * 1.5, 0), (s * 1.15, 0), (s * 0.5, 10.4), (s * 0.85, 10.4)],
                "yz",
                x - 0.15,
                x + 0.15,
                "steel",
            )
        for z in (2.6, 5.4, 8.0):
            w = 1.5 - 1.0 * z / 10.4
            k.box(x, 0, z, 0.2, 2 * w, 0.2, "steel")
        k.extrude(
            [(-1.25, 0.1), (-0.95, 0.1), (1.2, 5.4), (0.9, 5.4)], "yz", x - 0.06, x + 0.06, "char"
        )
        k.extrude(
            [(1.25, 0.1), (0.95, 0.1), (-1.2, 5.4), (-0.9, 5.4)], "yz", x - 0.06, x + 0.06, "char"
        )
    for z in (2.6, 5.4, 8.0, 10.2):
        k.box(0, 0, z, 1.6, 0.2, 0.2, "steel")
    k.box(0, 0, 10.4, 2.0, 3.0, 0.3, "red")
    for s in (-1, 1):
        k.cyl(0, s * 1.2, 10.7, 0.35, 0.3, "char", seg=10, axis="y")
        k.box(0, s * 1.2, 11.05, 2.4, 0.06, 0.06, "char")
        k.box(0, s * 1.2, 10.3, 0.5, 0.5, 0.4, "red")
        k.box(0, s * 1.2, 10.65, 0.9, 0.5, 0.2, "steel")
    k.box(0, 0, 10.7, 1.0, 2.6, 0.14, "snow")
    k.box(0, 0, 0, 2.6, 2.6, 0.3, "snow")
