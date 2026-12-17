import math
from collections import defaultdict
from collections.abc import Callable
from typing import Protocol

from your_package.bl.footprint import Box, corners, distance, overlaps
from your_package.bl.height_pads import Pad, PadMap

CELL = 6.0


class Placed(Protocol):
    name: str
    x: float
    y: float

    @property
    def box(self) -> Box: ...


class Layout[T: Placed]:
    def __init__(
        self,
        base: PadMap,
        solid_names: frozenset[str],
        forbid: Callable[[float, float], bool] = lambda x, y: False,
    ) -> None:
        self.base = base
        self.solid_names = solid_names
        self.forbid = forbid
        self.items: list[T] = []
        self.pads: list[Pad] = []
        self.no_go: list[Box] = []
        self._solids: list[T] = []
        self._discs: dict[tuple[int, int], list[tuple[float, float, float]]] = defaultdict(list)

    def h(self, x: float, y: float) -> float:
        return self.base(x, y)

    def slope(self, x: float, y: float) -> float:
        return self.base.slope(x, y)

    def free(self, box: Box, margin: float = 1.0) -> bool:
        reach = math.hypot(box.w, box.d) / 2 + margin
        for s in self._solids:
            sb = s.box
            if math.hypot(sb.x - box.x, sb.y - box.y) > reach + math.hypot(sb.w, sb.d) / 2:
                continue
            if overlaps(box, sb, margin):
                return False
        if any(overlaps(box, n, margin) for n in self.no_go):
            return False
        return not any(self.forbid(px, py) for px, py in [(box.x, box.y), *corners(box, margin)])

    def clear(self, x: float, y: float, r: float) -> bool:
        if self.forbid(x, y):
            return False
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

    def add(self, item: T, pad: Pad | None = None, disc: float | None = None) -> T:
        self.items.append(item)
        if item.name in self.solid_names:
            self._solids.append(item)
        if disc is not None:
            self._discs[(int(item.x // CELL), int(item.y // CELL))].append((item.x, item.y, disc))
        if pad is not None:
            self.pads.append(pad)
        return item

    def footprint_pad(self, item: T, margin: float = 2.0, blend: float = 2.5) -> Pad:
        b = item.box
        pts = [(b.x, b.y), *corners(b)]
        z = sum(self.h(px, py) for px, py in pts) / len(pts)
        return Pad(b.x, b.y, b.w + margin, b.d + margin, b.rot_deg, round(z, 2), blend=blend)

    def max_slope(self, item: T) -> float:
        b = item.box
        return max(self.slope(px, py) for px, py in [(b.x, b.y), *corners(b)])
