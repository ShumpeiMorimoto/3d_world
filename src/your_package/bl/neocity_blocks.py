import random

from your_package.bl import neocity_layout as lay
from your_package.bl.footprint import Box, overlaps
from your_package.bl.neocity_rows import OUTER_ROWS, STREET_ROWS, Row
from your_package.bl.neocity_types import SIZES, TOWERS, Item

POOLS: dict[str, dict[str, float]] = {
    "street": {
        "shop_a": 3.0,
        "shop_b": 3.0,
        "housing_a": 2.0,
        "tower_stepped": 1.2,
        "tower_stepped_navy": 1.2,
        "tower_round": 1.0,
        "tower_cantilever": 0.8,
        "tower_podium": 0.6,
        "tower_bridge": 0.5,
    },
    "tower": dict.fromkeys(sorted(TOWERS), 1.0),
}
GAP = (1.2, 3.0)
MARGIN = 1.0
LANDMARK_Y = -43.0


def landmarks() -> list[Item]:
    cap = lay.CROSS_END
    sw = lay.PLAZA.y0
    return [
        Item("station", lay.X_E + 8.1, 0.0, -90.0, row="end"),
        Item("tower_podium", lay.X_W - 10.6, 0.0, 90.0, row="end"),
        Item("dome_hall", 0.0, sw - 11.6, 180.0, row="end"),
        Item("plaza_steps", 0.0, sw + 3.0, 180.0, row="end"),
        Item("disc_hall", lay.PLAZA.x0 - 13.5, LANDMARK_Y, 90.0, row="plaza"),
        Item("dome_hall", lay.PLAZA.x1 + 11.6, LANDMARK_Y, -90.0, row="plaza"),
        Item("tower_bridge", -64.0, cap + 4.8, 0.0, row="cap"),
        Item("tower_cantilever", 64.0, cap + 6.3, 0.0, row="cap"),
        Item("tower_podium", -64.0, -cap - 10.8, 180.0, row="cap"),
        Item("tower_round", 64.0, -cap - 7.3, 180.0, row="cap"),
    ]


def structures() -> list[Item]:
    out = [Item("billboard", 24.4, -24.0, -90.0), Item("billboard", -24.4, -52.0, 90.0)]
    out.append(Item("fountain", *lay.FOUNTAIN))
    out += [Item("gate_arch", -64.0, 20.0), Item("gate_arch", 64.0, -20.0)]
    out += [Item("skywalk", cx, y) for cx in lay.CROSS_X for y in (47.0, -47.0)]
    return out


def _ordered(rng: random.Random, pool: dict[str, float]) -> list[str]:
    return sorted(pool, key=lambda n: rng.random() ** (1.0 / pool[n]), reverse=True)


def _fits(box: Box, placed: list[Item], blocked: list[Box]) -> bool:
    if any(overlaps(box, p.box, MARGIN) for p in placed):
        return False
    return not any(overlaps(box, b) for b in blocked)


def fill_row(row: Row, rng: random.Random, placed: list[Item], blocked: list[Box]) -> list[Item]:
    out: list[Item] = []
    cursor = row.lo
    prev = ""
    while cursor < row.hi - 8.0:
        for name in _ordered(rng, POOLS[row.pool]):
            w, d, _ = SIZES[name]
            if name == prev or cursor + w > row.hi:
                continue
            x, y = row.centre(cursor + w / 2, row.line + row.inward * d / 2)
            it = Item(name, x, y, row.rot, row=row.name)
            if _fits(it.box, placed + out, blocked):
                out.append(it)
                prev = name
                cursor += w + rng.uniform(*GAP)
                break
        else:
            cursor += 2.0
    return out


def plan_buildings(seed: int) -> list[Item]:
    rng = random.Random(seed)
    fixed = landmarks()
    blocked = lay.reserved() + [s.box for s in structures()]
    placed = list(fixed)
    for row in (*STREET_ROWS, *OUTER_ROWS):
        placed += fill_row(row, rng, placed, blocked)
    return placed
