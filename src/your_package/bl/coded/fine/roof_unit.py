from your_package.bl.coded.fine._street_parts import strut
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("roof_unit", "prop", (4.2, 1.1, 1.3), symmetric=True, grade="fine")


def build(k: Kit) -> None:
    for y in (-0.48, 0.48):
        k.box(0, y, 0, 4.2, 0.1, 0.12, "graphite")
    for x in (-1.95, 1.95):
        k.box(x, 0, 0, 0.1, 1.06, 0.08, "graphite")
    for i in range(4):
        x = -1.5 + 1.0 * i
        k.box(x, 0, 0.12, 0.9, 0.7, 1.18, "pearl", top=(0.8, 0.6))
        k.cyl(x, -0.36, 0.72, 0.3, 0.03, "graphite", seg=6, axis="y")
        for p, q in (
            ((-0.26, 0.72), (0.26, 0.72)),
            ((-0.18, 0.9), (0.18, 0.54)),
            ((-0.18, 0.54), (0.18, 0.9)),
        ):
            strut(k, "xz", -0.4, -0.37, (x + p[0], p[1]), (x + q[0], q[1]), 0.045, "steel")
