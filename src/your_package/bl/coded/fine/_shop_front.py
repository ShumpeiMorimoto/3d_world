from your_package.bl.coded.fine._shop_wall import WY, door, slab, window
from your_package.bl.coded.prim import Kit

STRIPE = 0.9
OUT = 0.9


def awning(k: Kit) -> None:
    y0, y1 = -WY - 0.05, -WY - OUT
    for i in range(8):
        x0 = -3.6 + STRIPE * i
        color = "red" if i % 2 == 0 else "cream"
        k.extrude([(y0, 2.78), (y1, 2.34), (y1, 2.29), (y0, 2.73)], "yz", x0, x0 + STRIPE, color)
        k.box(x0 + STRIPE / 2, y1 + 0.02, 2.03, STRIPE, 0.04, 0.27, color)
    for x in (-3.0, 3.0):
        k.tube([(x, -WY - 0.04, 1.95), (x, y1 + 0.06, 2.27)], 0.02, "steel", seg=6)
        k.tube([(x, -WY - 0.04, 2.7), (x, y1 + 0.06, 2.3)], 0.02, "steel", seg=6)


def sign(k: Kit) -> None:
    slab(k, "front", 0.0, 0.05, 2.84, 5.0, 0.1, 0.62, "pearl")
    slab(k, "front", 0.0, 0.1, 2.9, 4.84, 0.06, 0.5, "teal")
    for u in (-2.2, 2.2):
        slab(k, "front", u, 0.1, 2.76, 0.06, 0.2, 0.08, "steel")


def front(k: Kit) -> None:
    window(k, "front", -1.4, 0.95, 4.0, 1.4)
    slab(k, "front", -1.4, 0.07, 0.95, 0.08, 0.03, 1.4, "pearl")
    slab(k, "front", -2.4, 0.07, 0.95, 0.08, 0.03, 1.4, "pearl")
    door(k, "front", 2.45, 1.0, 2.05, "dbrown")
    awning(k)
    sign(k)
