from your_package.bl.coded.fine._color_panel import Frame, panel
from your_package.bl.coded.fine._shapes2d import rrect
from your_package.bl.coded.fine._street_parts import bulb, rail
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("subway_entrance", "structure", (3.2, 6.4, 3.1), grade="fine")

BAND = ("blue", "yellow", "red", "pearl")
STEPS = 8


def _stairs() -> list[tuple[float, float]]:
    pts = [(-2.6, 0.12)]
    for i in range(STEPS):
        y = -2.6 + 0.42 * i
        z = 0.57 - 0.047 * i
        pts += [(y, z), (y + 0.42, z)]
    return pts + [(2.4, 0.12)]


def build(k: Kit) -> None:
    k.box(0, 0, 0, 3.2, 6.2, 0.12, "graphite")
    k.extrude(_stairs(), "yz", -1.1, 1.1, "pearl")
    k.box(0, 2.78, 0.12, 2.2, 0.12, 2.3, "graphite")
    for sx in (-1, 1):
        k.box(sx * 1.2, 2.75, 0.12, 0.14, 0.2, 2.35, "steel", bevel=0.02)
        k.box(sx * 1.5, 0.0, 0.12, 0.14, 5.8, 0.8, "steel")
        k.box(sx * 1.5, 0.0, 0.92, 0.05, 5.6, 1.6, "glass")
        for y in (-2.8, 0.0, 2.8):
            k.cyl(sx * 1.5, y, 0.12, 0.07, 2.4, "steel", seg=6)
        x = sx * 1.28
        rail(k, [(x, -2.6, 0.5), (x, -2.45, 1.0), (x, 2.4, 1.0), (x, 2.55, 0.5)], 0.025, "steel")
        k.cyl(sx * 1.4, -2.9, 0.12, 0.07, 2.43, "pearl", seg=8)
    k.extrude(rrect(-1.6, 1.6, -3.2, 3.2, 0.25), "xy", 2.55, 2.7, "steel")
    k.box(0, 0.1, 2.7, 3.0, 6.0, 0.18, "pearl", top=(2.5, 5.4))
    for y in (-1.8, 0.0, 1.8):
        k.box(0, y, 2.47, 2.8, 0.1, 0.08, "graphite")
    k.box(0, -3.1, 2.55, 3.2, 0.14, 0.5, "graphite", bevel=0.02)
    for i, c in enumerate(BAND):
        k.box(-1.05 + 0.7 * i, -3.19, 2.62, 0.65, 0.04, 0.3, c)
    k.cyl(0, -3.17, 2.66, 0.13, 0.02, "pearl", seg=12, axis="y")
    for sx in (-1, 1):
        bulb(k, sx * 0.9, -2.9, 2.42, "yellow", 0.06)
    panel(k, Frame(0, 3.0), 0.0, 1, 1.8, 2.75, 0.25, 3, BAND, ("pearl", "blue"), n=4, gap=0.03)
