from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._compose import strut
from your_package.bl.coded.spec import Spec

SPEC = Spec("sky_crown", "structure", (40.0, 40.0, 12.0))
H = 12.0


def build(k: Kit) -> None:
    k.box(0, 0, 0, 40.0, 40.0, 0.5, "steel")
    for sy in (-1, 1):
        k.box(0, sy * 19.8, 0.5, 40.0, 0.2, 3.0, "glass")
        k.box(0, sy * 19.8, 3.5, 40.0, 0.4, 0.3, "steel")
        k.box(sy * 19.8, 0, 0.5, 0.2, 39.4, 3.0, "glass")
        k.box(sy * 19.8, 0, 3.5, 0.4, 39.4, 0.3, "steel")
        for i in range(5):
            p = -19.8 + 9.9 * i
            k.box(p, sy * 19.8, 0.5, 0.3, 0.3, 3.0, "steel")
            if 0 < i < 4:
                k.box(sy * 19.8, p, 0.5, 0.3, 0.3, 3.0, "steel")
    for sy in (-1, 1):
        y0, y1 = sy * 19.6, sy * 20.0
        lo, hi = min(y0, y1), max(y0, y1)
        for plane in ("xz", "yz"):
            pts = [((-18.5, 3.8), (-5.5, H - 0.3)), ((18.5, 3.8), (5.5, H - 0.3))]
            for p, q in pts:
                strut(k, plane, lo, hi, p, q, 0.7, "pearl")
            strut(k, plane, lo, hi, (-5.5, H - 0.3), (5.5, H - 0.3), 0.7, "pearl")
            strut(k, plane, lo, hi, (-18.5, 3.8), (5.5, H - 0.3), 0.4, "pearl")
            strut(k, plane, lo, hi, (18.5, 3.8), (-5.5, H - 0.3), 0.4, "pearl")
    k.box(-6, -4, 0.5, 12.0, 9.0, 3.2, "graphite")
    k.box(8, 6, 0.5, 9.0, 7.0, 2.4, "steel")
    k.box(-8, 9, 0.5, 6.0, 5.0, 4.4, "silver")
    for i in range(3):
        k.cyl(4.0 + 3.6 * i, -9.0, 0.5, 1.4, 2.4, "silver", seg=10)
        k.cyl(4.0 + 3.6 * i, -9.0, 2.9, 1.0, 0.15, "graphite", seg=10)
    k.cyl(0, 0, 0.5, 0.25, 11.5, "steel", seg=6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(sx * 19.8, sy * 19.8, 3.8, 0.3, 0.3, 0.4, "red")
    k.cyl(0, 0, H - 0.4, 0.4, 0.4, "red", seg=6)
