import random

from your_package.bl.footprint import Box, overlaps
from your_package.bl.wafuu_types import SIZES, Item

FRONT = 4.4
LANE_HALF = 2.2
X0 = -51.0
X1 = 19.0
TYPES = ("machiya_a", "machiya_b", "machiya_c", "kura")
NORTH_FIXED = (("hinomi", -11.0), ("chaya", 11.5))
SOUTH_FIXED = (("nagayamon", -36.5),)
YARD_BACK = -22.0
LANE = Box(-16.0, 0.0, 0.0, 70.0, 2 * LANE_HALF)


def _span(name: str, x: float) -> tuple[float, float]:
    w = SIZES[name][0]
    return x - w / 2, x + w / 2


def _place(name: str, x: float, side: int) -> Item:
    d = SIZES[name][1]
    return Item(name, x, side * (FRONT + d / 2), 0.0 if side > 0 else 180.0)


def _row(rng: random.Random, side: int, fixed, start: float, opposite: list[Item]) -> list[Item]:
    items = [_place(n, x, side) for n, x in fixed]
    spans = sorted(_span(n, x) for n, x in fixed)
    x = start
    history: list[str] = []
    while True:
        opts = [t for t in TYPES if t not in history[-2:]]
        for o in opposite:
            if o.name in opts and len(opts) > 1 and abs(o.x - x) < 7.0:
                opts.remove(o.name)
        name = rng.choice(opts)
        w = SIZES[name][0]
        hit = next((s for s in spans if x < s[1] + 0.8 and x + w > s[0] - 0.8), None)
        if hit is not None:
            x = hit[1] + rng.uniform(0.8, 1.6)
            history = []
            continue
        if x + w > X1:
            break
        items.append(_place(name, x + w / 2, side))
        history.append(name)
        x += w + rng.uniform(0.7, 1.5)
        if rng.random() < 0.3 and x + 4.0 < X1:
            kind = "shirakabe_hei" if rng.random() < 0.6 else "itabei"
            items.append(Item(kind, x + 2.0, side * (FRONT + SIZES[kind][1] / 2), 0.0))
            x += 4.4
            history = []
    return items


def street_rows(seed: int) -> list[Item]:
    rng = random.Random(seed)
    north = _row(rng, 1, NORTH_FIXED, X0, [])
    south = _row(rng, -1, SOUTH_FIXED, -27.0, north)
    return north + south + _end_cap() + _yard()


def _end_cap() -> list[Item]:
    return [
        Item("machiya_c", -57.0, 0.0, 90.0),
        Item("kura", -55.0, 9.0, 0.0),
        Item("machiya_b", -56.0, -10.0, 90.0),
    ]


def _yard() -> list[Item]:
    walls = [Item("shirakabe_hei", x, YARD_BACK, 0.0) for x in (-42.0, -38.0, -34.0, -30.0)]
    for sx in (-44.3, -28.7):
        walls += [Item("shirakabe_hei", sx, y, 90.0) for y in (-11.5, -15.3, -19.1)]
    return walls + [
        Item("kura", -36.0, -16.5, 180.0),
        Item("ido", -32.0, -11.5, 0.0),
        Item("matsu", -41.0, -13.5),
        Item("matsu", -31.0, -19.0),
        Item("sakura", -41.5, -19.5),
        Item("uekomi", -39.5, -10.5),
    ]


def lane_clear(it: Item) -> bool:
    return not overlaps(it.box, LANE, 0.0)
