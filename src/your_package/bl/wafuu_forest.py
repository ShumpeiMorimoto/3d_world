import random

from your_package.bl import wafuu_terrain as terrain
from your_package.bl.footprint import distance
from your_package.bl.wafuu_street import LANE
from your_package.bl.wafuu_types import Item


def _ok(x: float, y: float, solids, placed: list[tuple[float, float]]) -> bool:
    if terrain.in_river(x, y, 2.0) or distance(x, y, LANE) < 2.0:
        return False
    if any(distance(x, y, b) < 1.6 for b in solids):
        return False
    if -63.0 < x < 28.0 and abs(y) < 15.5:
        return False
    if 28.0 <= x <= 44.0 and abs(y) < 9.0:
        return False
    if x > 44.0 and abs(y) < 4.0:
        return False
    return all((x - px) ** 2 + (y - py) ** 2 > 12.0 for px, py in placed)


def forest(seed: int, existing: list[Item], count: int = 520) -> list[Item]:
    rng = random.Random(seed + 23)
    solids = [i.box for i in existing]
    placed = [(i.x, i.y) for i in existing if i.name in ("matsu", "sakura")]
    out: list[Item] = []
    x0, x1, y0, y1 = terrain.CORE
    tries = 0
    while len(out) < count and tries < 40000:
        tries += 1
        x, y = rng.uniform(x0 - 52, x1 + 52), rng.uniform(y0 - 52, y1 + 52)
        d = terrain.core_distance(x, y)
        if d > 50.0 or not _ok(x, y, solids, placed):
            continue
        kind = "sakura" if (d < 14.0 and rng.random() < 0.18) else "matsu"
        placed.append((x, y))
        out.append(Item(kind, x, y, rng.uniform(0.0, 360.0), 0.0, 1.0 + min(d, 40.0) / 80.0))
    return out
