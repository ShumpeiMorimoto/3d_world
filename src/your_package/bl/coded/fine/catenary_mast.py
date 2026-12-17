from your_package.bl.coded.fine._street_parts import insulator, zigzag
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("catenary_mast", "structure", (9.6, 0.8, 7.0), symmetric=True, grade="fine")

MAST = [(0.0, 0.0), (0.4, 0.0), (0.4, 0.1), (0.2, 0.2), (0.15, 6.3), (0.0, 6.3)]


def build(k: Kit) -> None:
    for sx in (-1, 1):
        x = sx * 4.25
        k.lathe(MAST, "steel", seg=8, at=(x, 0, 0))
        for bx in (-1, 1):
            k.box(x + bx * 0.28, 0, 0.1, 0.06, 0.06, 0.1, "graphite")
        k.box(x, 0, 6.0, 0.5, 0.5, 0.06, "graphite")
        k.tube([(x, 0.0, 5.6), (sx * 4.75, -0.38, 0.03)], 0.015, "silver", seg=6)
        k.box(sx * 4.75, -0.38, 0.0, 0.14, 0.14, 0.08, "graphite")
    for z in (6.04, 6.86):
        k.tube([(-4.25, 0.0, z), (4.25, 0.0, z)], 0.045, "steel", seg=6)
    zigzag(k, -4.25, 4.25, 0.0, 6.04, 6.86, 12, 0.025, "steel")
    for x in (-2.0, 2.0):
        insulator(k, x, 0.0, 5.7, "pearl", discs=2, r=0.1)
        k.tube([(x, 0.0, 6.04), (x, 0.0, 5.7)], 0.03, "graphite", seg=6)
        k.tube([(x, 0.0, 5.7), (x, -0.4, 5.55), (x, -0.4, 5.05)], 0.03, "graphite", seg=6)
    k.tube([(-3.4, -0.4, 5.05), (3.4, -0.4, 5.05)], 0.012, "silver", seg=6)
