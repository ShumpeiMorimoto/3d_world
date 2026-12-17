import math

from your_package.bl.coded.fine._shapes2d import rrect
from your_package.bl.coded.fine._train_def import TrainDef
from your_package.bl.coded.prim import Kit

X_WHEEL = 0.74
WHEELBASE = 2.1
SEG = 10


def wheel(k: Kit, d: TrainDef, sx: int, y: float) -> None:
    r = d.wheel_r
    prof = [(0.0, 0.0), (r + 0.03, 0.0), (r + 0.03, 0.035), (r, 0.05), (r, 0.13), (0.0, 0.15)]
    rz = 0.0 if sx > 0 else math.pi
    zc = (r + 0.03) * math.cos(math.pi / SEG)
    k.lathe(prof, "graphite", seg=SEG, axis="x", at=(sx * X_WHEEL, y, zc), rz=rz)


def bogie(k: Kit, d: TrainDef, yc: float) -> None:
    r = d.wheel_r
    ya, yb = yc - WHEELBASE / 2, yc + WHEELBASE / 2
    for y in (ya, yb):
        for sx in (-1, 1):
            wheel(k, d, sx, y)
        k.cyl(-X_WHEEL, y, r, 0.055, 2 * X_WHEEL, d.trim, seg=8, axis="x")
        k.cyl(
            -0.42,
            y + (0.38 if y == ya else -0.38),
            r + 0.1,
            0.17,
            0.84,
            d.body_dark,
            seg=8,
            axis="x",
        )
    for sx in (-1, 1):
        k.box(sx * 1.0, yc, r + 0.12, 0.16, WHEELBASE + 0.8, 0.2, d.body_dark)
        for y in (ya, yb):
            k.cyl(sx * 1.0, y, r + 0.3, 0.09, 0.22, d.trim, seg=6)
            k.box(sx * 0.9, y, r + 0.02, 0.1, 0.32, 0.2, d.body_dark)
    k.box(0, yc, r + 0.18, 2.0, 0.34, 0.24, d.body_dark)
    k.box(0, yc, d.z0 - 0.2, 0.36, 0.5, 0.18, d.trim)


def equipment(k: Kit, d: TrainDef) -> None:
    span = d.bogie_y - WHEELBASE / 2 - 0.9
    z0 = 0.55
    h = d.z0 - 0.03 - z0
    n = 3
    for i in range(n):
        y = -span + (2 * span) * (i + 0.5) / n
        wl = 2 * span / n - 0.18
        for sx in (-1, 1):
            k.extrude(
                rrect(sx * 0.8 - 0.29, sx * 0.8 + 0.29, z0, z0 + h, 0.09),
                "xz",
                y - wl / 2,
                y + wl / 2,
                d.body_dark,
            )
            k.box(sx * 1.09, y, z0 + 0.04, 0.03, wl - 0.1, h - 0.1, d.skirt)
            for j in range(4):
                k.box(sx * 1.12, y, z0 + 0.08 + 0.1 * j, 0.03, wl - 0.3, 0.035, d.trim)


def underframe(k: Kit, d: TrainDef) -> None:
    for sy in (-1, 1):
        bogie(k, d, sy * d.bogie_y)
    equipment(k, d)
