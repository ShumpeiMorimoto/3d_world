from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._compose import strut
from your_package.bl.coded.spec import Spec

SPEC = Spec("catenary_mast", "structure", (9.0, 0.8, 7.0), symmetric=True)


def build(k: Kit) -> None:
    for sx in (-1, 1):
        k.box(sx * 4.25, 0, 0, 0.8, 0.8, 0.25, "graphite")
        k.box(sx * 4.25, 0, 0.25, 0.4, 0.4, 6.0, "steel")
    k.box(0, 0, 6.0, 8.5, 0.3, 0.14, "steel")
    k.box(0, 0, 6.86, 8.5, 0.3, 0.14, "steel")
    n = 12
    for i in range(n):
        a = -4.25 + 8.5 * i / n
        b = -4.25 + 8.5 * (i + 1) / n
        lo, hi = (6.1, 6.86) if i % 2 == 0 else (6.86, 6.1)
        strut(k, "xz", -0.05, 0.05, (a, lo), (b, hi), 0.08, "steel")
    for x in (-2.0, 2.0):
        k.cyl(x, 0, 5.45, 0.1, 0.55, "pearl", seg=8)
        k.box(x, 0, 5.4, 0.05, 0.05, 0.1, "silver")
        k.box(x, 0, 5.05, 0.06, 0.6, 0.06, "silver")
