import math

from your_package.bl.coded.fine._car_shapes import CAB
from your_package.bl.coded.fine._car_wheels import wheel
from your_package.bl.coded.prim import Kit

REAR_Y = 1.35
BOX_Y0, BOX_Y1 = -0.88, 2.65
BOX_Z0, BOX_Z1 = 0.95, 2.50
BOX_W = 0.89
CB, CT = 0.12, 0.45


def _rrect(w: float, z0: float, z1: float, cb: float, ct: float) -> list[tuple[float, float]]:
    return [
        (-w + cb, z0),
        (w - cb, z0),
        (w, z0 + cb),
        (w, z1 - ct),
        (w - ct, z1),
        (-w + ct, z1),
        (-w, z1 - ct),
        (-w, z0 + cb),
    ]


def chassis(k: Kit) -> None:
    for sx in (-1, 1):
        k.box(sx * 0.4, 0.1, 0.5, 0.12, 4.95, 0.22, "graphite", bevel=0.02)
        k.box(sx * 0.62, 0.25, 0.36, 0.34, 0.9, 0.34, "steel", bevel=0.06)
        for y in (-0.05, 0.55):
            k.box(sx * 0.62, y, 0.34, 0.37, 0.05, 0.38, "graphite", bevel=0.012)
    k.box(0, -1.9, 0.45, 1.5, 1.7, 0.36, "graphite", bevel=0.03)
    k.box(0, 0.9, 0.72, 1.1, 3.4, 0.23, "graphite", bevel=0.02)
    for y in (-1.95, REAR_Y):
        k.cyl(-0.72, y, CAB.wheel_r, 0.04, 1.44, "graphite", seg=8, axis="x")


def rear_wheels(k: Kit) -> None:
    for sx in (-1, 1):
        wheel(k, CAB, sx, REAR_Y)
        outer = [
            (REAR_Y + 0.5 * math.cos(math.pi * i / 6), 0.38 + 0.5 * math.sin(math.pi * i / 6))
            for i in range(7)
        ]
        inner = [
            (REAR_Y + 0.455 * math.cos(math.pi * i / 6), 0.38 + 0.455 * math.sin(math.pi * i / 6))
            for i in range(7)
        ]
        x0, x1 = sorted((sx * 0.60, sx * 0.93))
        k.extrude(outer + inner[::-1], "yz", x0, x1, "car_wh_dk")


def deflector(k: Kit) -> None:
    wedge = [(-2.25, 2.2), (-0.95, 2.2), (-0.95, 2.62), (-1.05, 2.62)]
    k.extrude(wedge, "yz", -0.78, 0.78, "car_wh_lt", bevel=0.01)


def cargo(k: Kit) -> None:
    rings = [_rrect(BOX_W, BOX_Z0, BOX_Z1, CB, CT)] * 2
    k.loft(
        rings,
        [BOX_Y0, BOX_Y1],
        "car_sv",
        tiers=("car_sv_lt", "car_sv", "car_sv_dk"),
        split=(0.6, 0.5),
    )
    for sx in (-1, 1):
        x = sx * (BOX_W + 0.004)
        for i in range(10):
            k.box(
                x,
                BOX_Y0 + 0.2 + 0.36 * i,
                BOX_Z0 + 0.12,
                0.02,
                0.035,
                BOX_Z1 - CT - BOX_Z0 - 0.2,
                "car_sv_dk",
            )
        for z in (BOX_Z0 + 0.04, BOX_Z1 - CT - 0.1):
            k.box(x, (BOX_Y0 + BOX_Y1) / 2, z, 0.02, BOX_Y1 - BOX_Y0 - 0.1, 0.05, "car_sv_dk")
        k.box(sx * 0.94, 1.2, 0.55, 0.03, 0.3, 0.14, "graphite", bevel=0.01)
    for i in range(8):
        k.box(
            0,
            BOX_Y0 + 0.25 + 0.43 * i,
            BOX_Z1 - 0.005,
            2 * (BOX_W - CT) - 0.1,
            0.04,
            0.02,
            "car_sv_dk",
        )


def rear_end(k: Kit) -> None:
    y = BOX_Y1 + 0.004
    k.box(0, y, BOX_Z0 + 0.1, 0.012, 0.012, 1.2, "graphite")
    for sx in (-1, 1):
        k.box(sx * 0.14, y + 0.006, 1.55, 0.03, 0.03, 0.34, "silver", bevel=0.01)
        for z in (1.2, 1.75):
            k.box(sx * 0.87, y, z, 0.07, 0.03, 0.1, "graphite", bevel=0.01)
        k.box(sx * 0.78, y, 1.0, 0.12, 0.04, 0.3, "red", bevel=0.01)
        k.box(sx * 0.7, 2.74, 0.42, 0.45, 0.2, 0.26, "graphite", bevel=0.02)
    k.box(0, BOX_Y1 + 0.02, BOX_Z0 + 0.04, 1.8, 0.04, 0.05, "graphite")
    k.box(0, 2.72, 0.56, 1.0, 0.16, 0.18, "graphite", bevel=0.02)
    k.box(0, 2.81, 0.58, 0.5, 0.012, 0.11, "pearl")
    k.box(0, 2.6, 0.44, 1.7, 0.06, 0.07, "steel")
