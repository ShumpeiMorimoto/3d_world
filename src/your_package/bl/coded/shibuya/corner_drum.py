import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._compose import Frame, paint
from your_package.bl.coded.spec import Spec

SPEC = Spec("corner_drum", "tower", (10.8, 10.8, 30.0))
R = 5.0
SCREEN = ("navy", "magenta", "cyan", "pearl")


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, R + 0.25, 1.0, "graphite", seg=16)
    k.cyl(0, 0, 1.0, R, 13.6, "silver", seg=16)
    for i in range(4):
        z = 1.0 + 3.4 * i
        k.cyl(0, 0, z + 1.2, R + 0.06, 1.5, "steel", seg=16)
        k.cyl(0, 0, z + 2.9, R + 0.1, 0.2, "graphite", seg=16)
    for i in range(4):
        a = math.radians(-90 + 90 * i)
        c, s = math.cos(a), math.sin(a)
        turn = a - math.pi / 2
        k.box((R + 0.12) * c, (R + 0.12) * s, 0.0, 3.4, 0.26, 2.5, "glass_dk", rz=turn)
        k.box((R + 0.12) * c, (R + 0.12) * s, 0.0, 0.26, 0.3, 2.7, "steel", rz=turn)
        k.box((R + 0.45) * c, (R + 0.45) * s, 2.8, 4.6, 1.0, 0.25, "graphite", rz=turn)
    k.cyl(0, 0, 14.6, R + 0.2, 0.5, "steel", seg=16)
    k.cyl(0, 0, 15.1, R - 0.2, 14.0, "graphite", seg=16)
    for i in range(8):
        a = math.radians(45 * i - 90)
        c, s = math.cos(a), math.sin(a)
        f = Frame(0.0, 0.0, a - math.pi / 2)
        k.box(5.0 * c, 5.0 * s, 15.1, 4.1, 0.2, 14.0, "navy", rz=a - math.pi / 2)
        paint(k, f, 5.1, 1, 3.9, 15.5, 13.2, 40 + i, SCREEN, ("cyan", "magenta"), n=6)
    k.cyl(0, 0, 29.1, R + 0.3, 0.9, "steel", seg=16)
