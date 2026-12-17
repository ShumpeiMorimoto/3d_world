from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._vehicle import wheels
from your_package.bl.coded.spec import Spec

SPEC = Spec("bus_city", "vehicle", (2.5, 10.5, 3.1))
L = 10.5


def build(k: Kit) -> None:
    k.box(0, 0, 0.45, 2.4, L - 0.2, 0.25, "graphite")
    k.box(0, 0, 0.6, 2.5, L, 2.4, "pearl")
    k.box(0, 0, 3.0, 2.4, L - 0.1, 0.1, "pearl", top=(2.1, L - 0.4))
    k.box(0, 1.4, 3.0, 1.5, 3.0, 0.1, "steel")
    wheels(k, 2.3, (-3.2, 2.6), 0.5, 0.3, "graphite", "steel")
    k.box(0, -L / 2 - 0.02, 1.5, 2.3, 0.06, 1.3, "glass_dk")
    k.box(0, -L / 2 - 0.03, 2.85, 1.8, 0.06, 0.3, "graphite")
    k.box(0, -L / 2 - 0.05, 2.9, 1.2, 0.04, 0.2, "orange")
    k.box(0, -L / 2 - 0.03, 0.45, 2.5, 0.12, 0.3, "graphite")
    for sx in (-1, 1):
        k.box(sx * 0.95, -L / 2 - 0.03, 0.95, 0.3, 0.06, 0.2, "steel")
        k.box(sx * 1.26, 0, 0.95, 0.04, L - 0.4, 0.55, "blue")
        k.box(sx * 1.26, 0, 1.55, 0.04, L - 0.4, 0.07, "orange")
    for sx, ydoors in ((1, (-3.9, 0.2)), (-1, ())):
        x = sx * 1.26
        for y0 in (-4.6, -2.8, -1.4, 0.0, 1.4, 2.8, 4.2):
            if any(abs(y0 + 0.55 - d) < 1.0 for d in ydoors):
                continue
            k.box(x, y0 + 0.55, 1.65, 0.05, 1.1, 1.0, "glass_dk")
        for d in ydoors:
            k.box(x + 0.01, d, 0.65, 0.06, 1.2, 2.2, "steel")
            k.box(x + 0.04, d, 0.95, 0.04, 1.0, 1.7, "glass_dk")
    k.box(0, L / 2 + 0.02, 1.9, 1.6, 0.06, 0.6, "glass_dk")
    for sx in (-1, 1):
        k.box(sx * 0.9, L / 2 + 0.03, 0.9, 0.3, 0.06, 0.18, "orange")
