import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("park_bench", "prop", (1.8, 0.62, 0.86), symmetric=True, grade="fine")

FRAME_X = 0.80
SLAT_LEN = 1.76
BACK_FROM = (0.25, 0.54)
BACK_TO = (0.325, 0.82)
SEAT_Z = 0.45


def _back_slats(k: Kit) -> None:
    dy, dz = BACK_TO[0] - BACK_FROM[0], BACK_TO[1] - BACK_FROM[1]
    length = math.hypot(dy, dz)
    uy, uz = dy / length, dz / length
    ny, nz = -uz, uy
    for i in range(6):
        t = i / 5
        cy, cz = BACK_FROM[0] + dy * t, BACK_FROM[1] + dz * t
        pts = [
            (cy + uy * a + ny * b, cz + uz * a + nz * b)
            for a, b in ((-0.024, -0.015), (0.024, -0.015), (0.024, 0.015), (-0.024, 0.015))
        ]
        k.extrude(pts, "yz", -SLAT_LEN / 2, SLAT_LEN / 2, "plank")
    for sx in (-1, 1):
        for t in (0.0, 1.0):
            cy, cz = BACK_FROM[0] + dy * t, BACK_FROM[1] + dz * t
            k.box(sx * FRAME_X, cy + ny * 0.022, cz - 0.015, 0.03, 0.012, 0.03, "steel")


def _frame(k: Kit, sx: int) -> None:
    x = sx * FRAME_X
    arm = [
        (-0.27, 0.0),
        (-0.27, 0.43),
        (-0.27, 0.62),
        (-0.23, 0.69),
        (-0.12, 0.71),
        (0.05, 0.70),
        (0.20, 0.67),
        (0.31, 0.60),
    ]
    k.tube([(x, y, z) for y, z in arm], 0.022, "graphite", seg=6)
    back = [(0.27, 0.0), (0.27, 0.38), (0.29, 0.53), (0.335, 0.70), (0.365, 0.84)]
    k.tube([(x, y, z) for y, z in back], 0.022, "graphite", seg=6)
    k.box(x, 0.0, 0.395, 0.045, 0.56, 0.05, "graphite")
    for y in (-0.27, 0.27):
        k.box(x, y, 0.0, 0.08, 0.13, 0.025, "graphite")
    for y in (-0.22, 0.14):
        k.box(x, y + 0.0325, SEAT_Z + 0.035, 0.03, 0.03, 0.012, "steel")


def build(k: Kit) -> None:
    for i in range(6):
        k.box(0.0, -0.22 + 0.08 * i + 0.0325, SEAT_Z, SLAT_LEN, 0.065, 0.035, "plank")
    _back_slats(k)
    for sx in (-1, 1):
        _frame(k, sx)
    for y in (-0.27, 0.27):
        k.tube([(-FRAME_X, y, 0.2), (FRAME_X, y, 0.2)], 0.015, "graphite", seg=6)
