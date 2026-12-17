import math
import random
from collections import defaultdict

from your_package.bl.cove_heights import HeightMap, Pad
from your_package.bl.cove_terrain import WATER_Z
from your_package.bl.cove_types import SIZES, SOLID, Item
from your_package.bl.footprint import Box, corners, distance, overlaps

CELL = 6.0


class Layout:
    def __init__(self, base: HeightMap) -> None:
        self.base = base
        self.items: list[Item] = []
        self.pads: list[Pad] = []
        self.no_go: list[Box] = []
        self.yards: list[tuple[float, float, float, float, float]] = []
        self._solids: list[Item] = []
        self._discs: dict[tuple[int, int], list[tuple[float, float, float]]] = defaultdict(list)

    def h(self, x: float, y: float) -> float:
        return self.base(x, y)

    def slope(self, x: float, y: float) -> float:
        return self.base.slope(x, y)

    def land(self, x: float, y: float, above: float = 0.4) -> bool:
        return self.h(x, y) >= WATER_Z + above

    def free(self, box: Box, margin: float = 1.0) -> bool:
        reach = math.hypot(box.w, box.d) / 2 + margin
        for s in self._solids:
            sb = s.box
            if math.hypot(sb.x - box.x, sb.y - box.y) > reach + math.hypot(sb.w, sb.d) / 2:
                continue
            if overlaps(box, sb, margin):
                return False
        return not any(overlaps(box, n, margin) for n in self.no_go)

    def clear(self, x: float, y: float, r: float) -> bool:
        for s in self._solids:
            if distance(x, y, s.box) < r:
                return False
        if any(distance(x, y, n) < r for n in self.no_go):
            return False
        cx, cy = int(x // CELL), int(y // CELL)
        for i in range(cx - 2, cx + 3):
            for j in range(cy - 2, cy + 3):
                for ox, oy, orad in self._discs.get((i, j), ()):
                    if math.hypot(ox - x, oy - y) < r + orad:
                        return False
        return True

    def add(self, item: Item, pad: Pad | None = None, disc: float | None = None) -> Item:
        self.items.append(item)
        if item.name in SOLID:
            self._solids.append(item)
        if disc is not None:
            self._discs[(int(item.x // CELL), int(item.y // CELL))].append((item.x, item.y, disc))
        if pad is not None:
            self.pads.append(pad)
        return item

    def footprint_pad(self, item: Item, margin: float = 2.0, blend: float = 2.5) -> Pad:
        b = item.box
        pts = [(b.x, b.y), *corners(b)]
        z = sum(self.h(px, py) for px, py in pts) / len(pts)
        return Pad(b.x, b.y, b.w + margin, b.d + margin, b.rot_deg, round(z, 2), blend=blend)

    def corners_ok(self, item: Item, margin: float = 0.0) -> bool:
        return all(self.land(px, py) for px, py in corners(item.box, margin))

    def max_slope(self, item: Item) -> float:
        b = item.box
        return max(self.slope(px, py) for px, py in [(b.x, b.y), *corners(b)])


def footprint_of(name: str) -> tuple[float, float]:
    w, d, _ = SIZES[name]
    return w, d


def rng_for(seed: int, tag: int) -> random.Random:
    return random.Random(seed * 1000 + tag)
