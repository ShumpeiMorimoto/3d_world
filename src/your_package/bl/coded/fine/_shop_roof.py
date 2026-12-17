from your_package.bl.coded.fine._shop_wall import WALL_H, WX, WY
from your_package.bl.coded.prim import Kit

EX, EY = 4.1, 3.3
RIDGE_X, RIDGE_Y = 1.6, 0.08
RISE = 1.35
STEPS = (0.34, 0.67)


def _ring(s: float, inset: float = 0.0) -> list[tuple[float, float]]:
    ex = EX - (EX - RIDGE_X) * s - inset
    ey = EY - (EY - RIDGE_Y) * s - inset
    return [(-ex, -ey), (ex, -ey), (ex, ey), (-ex, ey)]


def roof(k: Kit) -> None:
    rings = [_ring(0), _ring(0)]
    zs = [WALL_H - 0.1, WALL_H]
    for s in STEPS:
        z = WALL_H + RISE * s
        rings += [_ring(s), _ring(s), _ring(s, 0.09)]
        zs += [z, z + 0.07, z + 0.07]
        _ = s
    rings.append(_ring(1.0, 0.0))
    zs.append(WALL_H + RISE)
    k.loft(
        rings, zs, "clay", axis="z", tiers=("clay", "dbrown", "dbrown"), split=(0.6, WALL_H - 0.02)
    )
    k.box(0, 0, WALL_H + RISE - 0.02, 2 * RIDGE_X + 0.3, 0.3, 0.1, "dbrown", bevel=0.02)


def gutters(k: Kit) -> None:
    for sy in (-1, 1):
        k.tube(
            [(-3.95, sy * 3.26, WALL_H - 0.16), (3.95, sy * 3.26, WALL_H - 0.16)],
            0.045,
            "steel",
            seg=6,
        )
    for sx in (-1, 1):
        k.tube(
            [
                (sx * 3.5, -3.26, WALL_H - 0.16),
                (sx * 3.5, -3.26, WALL_H - 0.4),
                (sx * 3.5, -WY - 0.1, WALL_H - 0.55),
                (sx * 3.5, -WY - 0.1, 0.05),
            ],
            0.035,
            "steel",
            seg=6,
        )
    k.tube(
        [
            (WX - 0.2, 3.26, WALL_H - 0.16),
            (WX - 0.2, WY + 0.1, WALL_H - 0.5),
            (WX - 0.2, WY + 0.1, 0.05),
        ],
        0.035,
        "steel",
        seg=6,
    )
