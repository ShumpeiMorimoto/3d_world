from your_package.bl.coded.fine._bus_shape import HALF_L, HW
from your_package.bl.coded.fine._shapes2d import rrect
from your_package.bl.coded.prim import Kit

FRONT_DOOR = (-4.95, -4.1)
MID_DOOR = (-1.0, 0.3)
SIDE_Y0, SIDE_Y1 = -4.75, 4.8


def _windows(sx: int) -> list[tuple[float, float]]:
    if sx > 0:
        return [(-3.95, -1.15), (0.45, 4.75)]
    return [(-4.7, 4.75)]


def side_glass(k: Kit) -> None:
    for sx in (-1, 1):
        for y0, y1 in _windows(sx):
            k.box(sx * 1.17, (y0 + y1) / 2, 1.3, 0.03, y1 - y0, 1.18, "glass_dk")
            k.box(sx * 1.2, (y0 + y1) / 2, 1.24, 0.1, y1 - y0, 0.06, "graphite")
            k.box(sx * 1.2, (y0 + y1) / 2, 2.46, 0.1, y1 - y0, 0.06, "graphite")
            n = max(1, round((y1 - y0) / 1.25))
            for i in range(n + 1):
                y = y0 + (y1 - y0) * i / n
                k.box(sx * 1.2, y, 1.24, 0.1, 0.1, 1.28, "graphite", bevel=0.01)
            for i in range(n):
                y = y0 + (y1 - y0) * (i + 0.5) / n
                k.box(sx * 1.19, y, 1.75, 0.03, 0.05, 0.06, "silver")


def bands(k: Kit) -> None:
    for sx in (-1, 1):
        mid = (SIDE_Y0 + SIDE_Y1) / 2
        span = SIDE_Y1 - SIDE_Y0
        k.box(sx * (HW + 0.004), mid, 0.95, 0.016, span, 0.13, "cream")
        k.box(sx * (HW + 0.004), mid, 1.08, 0.016, span, 0.045, "red")
        k.box(sx * (HW + 0.004), mid, 2.56, 0.016, span, 0.09, "cream")


def doors(k: Kit) -> None:
    for y0, y1 in (FRONT_DOOR, MID_DOOR):
        yc, w = (y0 + y1) / 2, y1 - y0
        x = HW + 0.012
        k.box(HW - 0.005, yc, 0.55, 0.06, w, 1.98, "graphite", bevel=0.01)
        for i in (-1, 1):
            leaf = yc + i * (w / 4 + 0.005)
            k.box(x + 0.03, leaf, 1.26, 0.03, w / 2 - 0.1, 1.14, "glass_dk")
            k.box(x + 0.03, leaf, 0.64, 0.03, w / 2 - 0.1, 0.56, "bus", bevel=0.01)
        k.box(x + 0.04, yc, 0.6, 0.03, 0.025, 1.84, "graphite")
        k.box(x + 0.04, yc, 1.23, 0.03, w - 0.08, 0.03, "graphite")
        k.box(x + 0.05, yc - 0.1, 1.55, 0.03, 0.03, 0.3, "silver", bevel=0.01)
        k.box(x + 0.05, yc + 0.1, 1.55, 0.03, 0.03, 0.3, "silver", bevel=0.01)
        k.box(x + 0.02, yc, 0.36, 0.22, w - 0.06, 0.05, "steel", bevel=0.012)
        k.box(x + 0.02, yc, 0.5, 0.2, w - 0.08, 0.04, "steel", bevel=0.012)
    for y0, y1 in ((-3.95, -2.0),):
        k.box(HW + 0.02, (y0 + y1) / 2, 2.58, 0.03, 1.0, 0.2, "win_dk")
        k.box(HW + 0.04, (y0 + y1) / 2 - 0.05, 2.64, 0.02, 0.6, 0.08, "orange")


def front(k: Kit) -> None:
    y = -HALF_L
    rings = [rrect(-w, w, z0, z1, c) for w, z0, z1, c in ((1.0, 1.32, 2.6, 0.12),)]
    rings = [
        rrect(-1.0, 1.0, 1.3, 2.6, 0.14),
        rrect(-0.96, 0.96, 1.33, 2.57, 0.16),
        rrect(-0.88, 0.88, 1.4, 2.5, 0.18),
    ]
    k.loft(rings, [y + 0.005, y - 0.025, y - 0.045], "glass_smoke")
    k.box(0, y - 0.03, 1.33, 0.025, 0.04, 1.2, "graphite")
    k.extrude(rrect(-0.74, 0.74, 2.7, 2.92, 0.04), "xz", y - 0.07, y + 0.03, "graphite", bevel=0.01)
    k.extrude(rrect(-0.68, 0.68, 2.74, 2.88, 0.03), "xz", y - 0.085, y - 0.06, "win_dk")
    k.box(0, y - 0.1, 2.77, 0.46, 0.012, 0.08, "orange")
    k.extrude(
        rrect(-1.2, 1.2, 0.36, 0.66, 0.1), "xz", y - 0.1, y + 0.08, "graphite", bevel=0.02, steps=2
    )
    k.box(0, y - 0.09, 0.7, 0.9, 0.05, 0.3, "graphite", bevel=0.01)
    for i in range(4):
        k.box(0, y - 0.12, 0.74 + 0.06 * i, 0.8, 0.012, 0.025, "silver")
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.55, sx * 0.93))
        k.extrude(rrect(x0, x1, 0.78, 1.04, 0.05), "xz", y - 0.07, y + 0.02, "pearl", bevel=0.01)
        k.extrude(rrect(x0, x1, 1.07, 1.17, 0.03), "xz", y - 0.05, y + 0.02, "orange", bevel=0.01)
        a, b = sorted((sx * 0.1, sx * 0.5))
        k.extrude(rrect(a, b, 0.88, 1.02, 0.03), "xz", y - 0.04, y + 0.02, "graphite", bevel=0.01)
    for sx in (-1, 1):
        k.tube([(sx * 0.9, y - 0.05, 1.42), (sx * 0.1, y - 0.05, 1.95)], 0.012, "graphite", seg=6)


def rear(k: Kit) -> None:
    y = HALF_L
    k.extrude(
        rrect(-0.78, 0.78, 1.5, 2.45, 0.1), "xz", y - 0.03, y + 0.04, "glass_smoke", bevel=0.01
    )
    k.extrude(
        rrect(-1.1, 1.1, 0.38, 0.68, 0.1), "xz", y - 0.08, y + 0.09, "graphite", bevel=0.02, steps=2
    )
    for i in range(5):
        k.box(0, y + 0.02, 0.9 + 0.1 * i, 1.0, 0.04, 0.05, "graphite", bevel=0.01)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.8, sx * 1.0))
        k.extrude(rrect(x0, x1, 0.8, 1.55, 0.04), "xz", y - 0.02, y + 0.05, "red", bevel=0.01)
        k.extrude(rrect(x0, x1, 1.6, 1.74, 0.03), "xz", y - 0.02, y + 0.05, "orange", bevel=0.01)
    k.box(0, y + 0.03, 0.72, 0.42, 0.03, 0.14, "pearl")


def mirrors(k: Kit) -> None:
    for sx in (-1, 1):
        k.tube([(sx * 1.18, -5.0, 2.45), (sx * 1.33, -5.12, 2.38)], 0.02, "steel", seg=6)
        k.tube([(sx * 1.18, -5.0, 1.95), (sx * 1.33, -5.12, 2.02)], 0.02, "steel", seg=6)
        k.box(sx * 1.34, -5.12, 1.86, 0.07, 0.06, 0.52, "graphite", bevel=0.012)
        k.box(sx * 1.34, -5.15, 1.92, 0.05, 0.012, 0.4, "silver")


def markers(k: Kit) -> None:
    for sx in (-1, 1):
        for y in (-4.6, -2.4, 1.6, 4.5):
            k.box(sx * (HW + 0.01), y, 0.76, 0.03, 0.09, 0.06, "orange", bevel=0.01)
    for sx in (-1, 1):
        for i in range(6):
            k.box(sx * (HW + 0.01), -2.2 + i * 0.9, 2.0, 0.03, 0.06, 0.06, "pearl", bevel=0.01)


def roof_gear(k: Kit) -> None:
    for y in (-3.6, -2.0):
        k.lathe(
            [(0, 0), (0.3, 0), (0.3, 0.04), (0.24, 0.1), (0.1, 0.14), (0, 0.14)],
            "silver",
            seg=12,
            at=(0.0, y, 2.97),
        )
    k.box(0.0, 0.0, 0.28, 1.5, 9.6, 0.12, "graphite", bevel=0.02)


def trim(k: Kit) -> None:
    side_glass(k)
    bands(k)
    doors(k)
    front(k)
    rear(k)
    mirrors(k)
    markers(k)
    roof_gear(k)
