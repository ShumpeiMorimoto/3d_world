import math

from your_package.bl.coded.fine._car_paint import Paint
from your_package.bl.coded.fine._car_shape import Shape, side_x, sill_z
from your_package.bl.coded.prim import Kit

TIRE = [
    (0.20, 0.0),
    (0.285, 0.0),
    (0.316, 0.035),
    (0.325, 0.075),
    (0.325, 0.145),
    (0.316, 0.185),
    (0.285, 0.22),
    (0.20, 0.22),
]
RIM = [(0, 0), (0.205, 0), (0.205, 0.228), (0.19, 0.236), (0.06, 0.226), (0.05, 0.236), (0, 0.236)]


def _sc(profile: list[tuple[float, float]], f: float) -> list[tuple[float, float]]:
    return [(r * f, h * f) for r, h in profile]


def wheel(k: Kit, s: Shape, sx: int, cy: float) -> None:
    f = s.wheel_r / 0.325
    r = s.wheel_r
    rz = 0.0 if sx > 0 else math.pi
    at = (sx * s.x_in, cy, r)
    k.lathe(_sc(TIRE, f), "tire", seg=16, axis="x", at=at, rz=rz)
    k.lathe(_sc(RIM, f), "graphite", seg=16, axis="x", at=at, rz=rz)
    k.lathe(
        [(0, 0), (0.055 * f, 0), (0.055 * f, 0.02), (0, 0.02)],
        "steel",
        seg=12,
        axis="x",
        at=(sx * (s.x_in + 0.232 * f), cy, r),
        rz=rz,
    )
    x0, x1 = sorted((sx * (s.x_in + 0.224 * f), sx * (s.x_in + 0.252 * f)))
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.3
        pts = [
            (cy + rr * f * math.cos(a + da), r + rr * f * math.sin(a + da))
            for rr, da in ((0.06, -0.22), (0.185, -0.11), (0.185, 0.11), (0.06, 0.22))
        ]
        k.extrude(pts, "yz", x0, x1, "silver")


def wheels(k: Kit, s: Shape, p: Paint) -> None:
    for sx in (-1, 1):
        for cy in s.wheel_ys:
            wheel(k, s, sx, cy)
    for cy in s.wheel_ys:
        k.cyl(-s.x_in - 0.05, cy, s.wheel_r, 0.035, 2 * s.x_in + 0.1, "graphite", seg=8, axis="x")
    for sx in (-1, 1):
        for cy in s.wheel_ys:
            path = []
            for i in range(11):
                y = cy - s.arch_r * math.cos(math.pi * i / 10)
                path.append((sx * (side_x(s, y) - 0.028), y, sill_z(s, y) + 0.004))
            k.tube(path, 0.03, p.dk, seg=6)
