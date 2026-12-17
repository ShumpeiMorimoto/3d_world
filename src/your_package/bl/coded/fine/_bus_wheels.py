import math

from your_package.bl.coded.fine._bus_shape import ARCH_R, HW, WHEEL_R, WHEEL_YS, sill_z
from your_package.bl.coded.fine._car_wheels import RIM, TIRE
from your_package.bl.coded.prim import Kit

SCALE = WHEEL_R / 0.325
X_IN = 0.80


def _scaled(profile: list[tuple[float, float]]) -> list[tuple[float, float]]:
    return [(r * SCALE, h * SCALE) for r, h in profile]


def wheel(k: Kit, sx: int, cy: float) -> None:
    rz = 0.0 if sx > 0 else math.pi
    at = (sx * X_IN, cy, WHEEL_R)
    out = 0.236 * SCALE
    k.lathe(_scaled(TIRE), "tire", seg=16, axis="x", at=at, rz=rz)
    k.lathe(_scaled(RIM), "steel", seg=16, axis="x", at=at, rz=rz)
    k.lathe(
        [(0, 0), (0.16, 0), (0.16, 0.03), (0.1, 0.06), (0, 0.06)],
        "silver",
        seg=12,
        axis="x",
        at=(sx * (X_IN + out - 0.01), cy, WHEEL_R),
        rz=rz,
    )
    for i in range(8):
        a = 2 * math.pi * i / 8
        k.cyl(
            sx * (X_IN + out) - (0.03 if sx < 0 else 0.0),
            cy + 0.24 * math.cos(a),
            WHEEL_R + 0.24 * math.sin(a),
            0.025,
            0.03,
            "pearl",
            seg=6,
            axis="x",
        )


def wheels(k: Kit) -> None:
    for sx in (-1, 1):
        for cy in WHEEL_YS:
            wheel(k, sx, cy)
    for cy in WHEEL_YS:
        k.cyl(-0.82, cy, WHEEL_R, 0.09, 1.64, "graphite", seg=8, axis="x")
    for sx in (-1, 1):
        for cy in WHEEL_YS:
            path = []
            for i in range(13):
                t = math.pi * i / 12
                y = cy - ARCH_R * math.cos(t)
                path.append((sx * (HW - 0.03), y, sill_z(y) + 0.005))
            k.tube(path, 0.035, "bus_dk", seg=6)
