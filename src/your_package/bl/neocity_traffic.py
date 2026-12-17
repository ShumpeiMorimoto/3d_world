import random

from your_package.bl import neocity_layout as lay
from your_package.bl.footprint import Box, overlaps
from your_package.bl.neocity_types import CARS, Item

MOVING_Y = 4.3
PARKED_Y = 7.7
GAP = (6.0, 20.0)
CROSS_LANE = 3.0


def _lanes() -> list[tuple[str, float, float, float, bool]]:
    out = [("x", sy * MOVING_Y, lay.X_W + 3, lay.X_E - 3, False) for sy in (1, -1)]
    out += [("x", sy * PARKED_Y, lay.X_W + 3, lay.X_E - 3, True) for sy in (1, -1)]
    for cx in lay.CROSS_X:
        for sx in (1, -1):
            out += [("y", cx + sx * CROSS_LANE, sy * 16.0, sy * 52.0, False) for sy in (1, -1)]
    return out


def _rot(axis: str, coord: float) -> float:
    if axis == "x":
        return -90.0 if coord > 0 else 90.0
    return 0.0 if (coord - round(coord / 64.0) * 64.0) > 0 else 180.0


def plan_traffic(seed: int, blocked: list[Item]) -> list[Item]:
    rng = random.Random(seed + 21)
    out: list[Item] = []
    solid = [b.box for b in blocked]
    for axis, coord, a0, a1, parked in _lanes():
        lo, hi = min(a0, a1), max(a0, a1)
        cursor = lo + rng.uniform(0, 10)
        while cursor < hi:
            name = rng.choice(CARS)
            it = Item(name, 0.0, 0.0)
            length = it.box.d
            along = cursor + length / 2
            x, y = (along, coord) if axis == "x" else (coord, along)
            car = Item(name, x, y, _rot(axis, coord))
            near_cross = axis == "x" and any(abs(x - cx) < 12.0 for cx in lay.CROSS_X)
            cleared = not any(overlaps(car.box, c.box, 1.0) for c in out)
            cleared = cleared and not any(overlaps(car.box, b) for b in solid)
            if cleared and not (parked and near_cross) and not (name == "hoverbike" and parked):
                out.append(car)
            cursor += length + rng.uniform(*GAP)
    return out


def road_boxes() -> list[Box]:
    return [lay.to_box(r) for r in lay.ROADS]
