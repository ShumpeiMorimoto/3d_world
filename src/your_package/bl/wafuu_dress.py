import random

from your_package.bl.footprint import overlaps
from your_package.bl.wafuu_street import FRONT, LANE
from your_package.bl.wafuu_types import Item

STALLS = ((2.0, 1), (-9.5, -1), (-27.0, 1), (-20.0, -1))


class Dresser:
    def __init__(self, existing: list[Item]) -> None:
        self.solids = [i.box for i in existing]
        self.out: list[Item] = []

    def add(self, name: str, x: float, y: float, rot: float) -> Item | None:
        it = Item(name, x, y, rot)
        if overlaps(it.box, LANE) or any(overlaps(it.box, b) for b in self.solids):
            return None
        self.solids.append(it.box)
        self.out.append(it)
        return it


def _stalls(d: Dresser) -> None:
    for x, side in STALLS:
        rot = 0.0 if side > 0 else 180.0
        if d.add("yatai", x, side * 3.4, rot) is None:
            continue
        d.add("nobori", x - 2.8, side * 3.9, rot)
        d.add("nobori", x + 2.8, side * 3.9, rot)
        d.add("taru", x + 1.9, side * 4.0, rot)


def _shopfronts(d: Dresser, rng: random.Random, houses: list[Item]) -> None:
    for h in houses:
        if h.name not in ("machiya_a", "machiya_b", "machiya_c", "kura", "chaya"):
            continue
        side = 1 if h.y > 0 else -1
        rot = 0.0 if side > 0 else 180.0
        w = h.box.w
        if h.name == "chaya":
            d.add("engai", h.x - 1.5, side * 3.9, rot)
            d.add("nodategasa", h.x + 2.2, side * 3.3, rot)
            d.add("andon", h.x + 3.3, side * 3.95, rot)
            d.add("chochin", h.x - w / 2 + 0.5, side * 3.9, rot)
            continue
        names = rng.sample(["taru", "andon", "chochin", "nobori", "taru"], 2)
        for n in names:
            off = rng.uniform(-w / 2 + 0.7, w / 2 - 0.7)
            d.add(n, h.x + off, side * (FRONT - 0.5), rot)


def dress_street(seed: int, houses: list[Item], others: list[Item]) -> list[Item]:
    rng = random.Random(seed + 11)
    d = Dresser(houses + others)
    _stalls(d)
    _shopfronts(d, rng, houses)
    return d.out
