from your_package.bl.coded.fine._train_def import TrainDef
from your_package.bl.coded.prim import Kit

AC_LEN = 4.0
AC_SCALE = (0.55, 0.88, 1.0, 1.0, 0.88, 0.55)
AC_T = (0.0, 0.08, 0.3, 0.7, 0.92, 1.0)


def ac_unit(k: Kit, d: TrainDef, yc: float) -> None:
    z = d.top - 0.07
    zb = d.top - 0.3
    ys, rings = [], []
    for t, s in zip(AC_T, AC_SCALE, strict=True):
        w, h = d.ac_w * s, d.ac_h * s
        right = [
            (w, zb),
            (w, z + 0.55 * h),
            (w * 0.86, z + 0.9 * h),
            (w * 0.5, z + h),
            (0.0, z + h),
        ]
        rings.append(right + [(-x, zz) for x, zz in reversed(right[:-1])])
        ys.append(yc - AC_LEN / 2 + AC_LEN * t)
    k.loft(rings, ys, d.roof)
    for i in range(5):
        y = yc - AC_LEN / 2 + 0.7 + 0.65 * i
        for sx in (-1, 1):
            k.box(sx * (d.ac_w - 0.005), y, z + 0.12, 0.03, 0.3, 0.1, d.trim)
        k.box(0, y, z + d.ac_h - 0.01, d.ac_w * 1.1, 0.07, 0.04, d.trim)
    k.box(0, yc, z + d.ac_h + 0.005, 0.5, 0.5, 0.05, d.body_dark)


def pantograph(k: Kit, d: TrainDef, yc: float) -> None:
    z = d.top - 0.05
    for sx in (-1, 1):
        for dy in (-0.55, 0.55):
            k.cyl(sx * 0.7, yc + dy, z, 0.07, 0.2, d.trim, seg=8)
        k.box(sx * 0.7, yc, z + 0.18, 0.12, 1.4, 0.07, d.body_dark)
    k.box(0, yc, z + 0.18, 1.5, 0.12, 0.07, d.body_dark)
    for sx in (-1, 1):
        x = sx * 0.58
        k.tube(
            [(x, yc - 0.5, z + 0.24), (x, yc + 0.1, z + 0.4), (x, yc - 0.1, z + 0.52)],
            0.035,
            d.body_dark,
            seg=6,
        )
        k.tube([(x, yc + 0.5, z + 0.24), (x, yc + 0.18, z + 0.34)], 0.03, d.body_dark, seg=6)
    k.tube([(-0.75, yc - 0.1, z + 0.52), (0.75, yc - 0.1, z + 0.52)], 0.04, d.trim, seg=6)
    for sx in (-1, 1):
        k.tube(
            [(sx * 0.75, yc - 0.1, z + 0.52), (sx * 0.9, yc - 0.1, z + 0.5)], 0.04, d.trim, seg=6
        )


def roof_gear(k: Kit, d: TrainDef) -> None:
    for y in d.ac:
        ac_unit(k, d, y)
    if d.panto is not None:
        pantograph(k, d, d.panto)
