import random

from your_package.bl.footprint import Box, distance, overlaps
from your_package.bl.wafuu_types import Item

COURT = Box(65.5, 0.0, 0.0, 38.0, 31.0)
WALK_HALF = 4.6
GAP = 1.4
AREA_PER_PROP = 22.0
STEP = 2.0
KINDS = ("uekomi", "ishidourou", "ema_kake", "uekomi", "takegaki")
FRONT_OF_HAIDEN = Item("saisenbako", 66.6, 0.0, 270.0)


def _free(x: float, y: float, solids: list[Box]) -> bool:
    return abs(y) > WALK_HALF and all(distance(x, y, b) > GAP for b in solids)


def free_area(solids: list[Box]) -> float:
    n = 0
    for i in range(int(COURT.w / STEP)):
        for j in range(int(COURT.d / STEP)):
            x = COURT.x - COURT.w / 2 + (i + 0.5) * STEP
            y = COURT.y - COURT.d / 2 + (j + 0.5) * STEP
            n += _free(x, y, solids)
    return n * STEP * STEP


def court_props(seed: int, items: list[Item]) -> list[Item]:
    rng = random.Random(seed + 23)
    solids = [i.box for i in items if i.name != "ishidatami"]
    out = [FRONT_OF_HAIDEN]
    solids.append(FRONT_OF_HAIDEN.box)
    want = int(free_area(solids) / AREA_PER_PROP)
    tries = 0
    while len(out) - 1 < want and tries < 4000:
        tries += 1
        x = rng.uniform(COURT.x - COURT.w / 2 + 1.5, COURT.x + COURT.w / 2 - 3.0)
        y = rng.uniform(-COURT.d / 2 + 1.5, COURT.d / 2 - 1.5)
        kind = KINDS[len(out) % len(KINDS)]
        rot = 0.0 if y > 0 else 180.0
        if kind == "uekomi":
            rot = rng.choice((0.0, 90.0, 180.0, 270.0))
        it = Item(kind, x, y, rot)
        if abs(y) > WALK_HALF and not any(overlaps(it.box, b, GAP) for b in solids):
            out.append(it)
            solids.append(it.box)
    return out
