import math
import random
from collections import defaultdict

from your_package.bl.footprint import Box, corners
from your_package.bl.jungr_layout import Lay
from your_package.bl.jungr_terrain import HALF, river_dist, water_half
from your_package.bl.jungr_types import SIZES, Item

Seg = tuple[float, float, float, float, float]
CELL = 8.0
GAP = 0.9
SLOPE_MAX = 0.9
TRUNK = {
    "tree_buttress_a": 3.0,
    "tree_buttress_b": 3.3,
    "tree_emergent": 2.0,
    "tree_leaning": 1.8,
    "tree_spreading": 2.2,
    "tree_mid": 1.2,
    "palm_jungle": 0.9,
}
CROWN = {
    "tree_buttress_a": 5.0,
    "tree_buttress_b": 6.0,
    "tree_emergent": 5.0,
    "tree_leaning": 5.5,
    "tree_spreading": 5.8,
    "tree_mid": 2.5,
    "palm_jungle": 2.8,
}
INNER_W = {
    "tree_buttress_a": 15,
    "tree_buttress_b": 15,
    "tree_emergent": 10,
    "tree_leaning": 13,
    "tree_spreading": 13,
    "tree_mid": 22,
    "palm_jungle": 12,
}
OUTER_W = {**INNER_W, "tree_mid": 40, "tree_emergent": 14, "tree_spreading": 6}
OUTER_FROM = 112.0
SAME_SPECIES_RANGE = 7.5


def seg_distance(x: float, y: float, s: Seg) -> float:
    x0, y0, x1, y1, hw = s
    dx, dy = x1 - x0, y1 - y0
    t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / max(dx * dx + dy * dy, 1e-9)))
    return math.hypot(x - x0 - t * dx, y - y0 - t * dy) - hw


class TreeGrid:
    def __init__(self) -> None:
        self.cells: dict[tuple[int, int], list[Item]] = defaultdict(list)

    def add(self, it: Item) -> None:
        self.cells[(int(it.x // CELL), int(it.y // CELL))].append(it)

    def near(self, x: float, y: float, r: float) -> list[Item]:
        n = int(r // CELL) + 1
        cx, cy = int(x // CELL), int(y // CELL)
        return [
            t
            for i in range(cx - n, cx + n + 1)
            for j in range(cy - n, cy + n + 1)
            for t in self.cells.get((i, j), ())
        ]

    def crowded(self, x: float, y: float, r: float) -> bool:
        return any(
            math.hypot(t.x - x, t.y - y) < r + TRUNK[t.name] + GAP for t in self.near(x, y, r + 5)
        )


def choose(grid: TreeGrid, rng: random.Random, x: float, y: float) -> str | None:
    weights = OUTER_W if max(abs(x), abs(y)) > OUTER_FROM else INNER_W
    banned = {
        t.name
        for t in grid.near(x, y, SAME_SPECIES_RANGE)
        if math.hypot(t.x - x, t.y - y) < SAME_SPECIES_RANGE
    }
    pool = [(n, w) for n, w in weights.items() if n not in banned]
    if not pool:
        return None
    return rng.choices([n for n, _ in pool], [w for _, w in pool])[0]


def make_tree(
    name: str, x: float, y: float, rng: random.Random, centre: tuple[float, float]
) -> Item:
    rot = rng.uniform(0, 360)
    if name == "tree_leaning":
        rot = math.degrees(math.atan2(y - centre[1], x - centre[0])) + rng.uniform(-35, 35)
    return Item(name, round(x, 2), round(y, 2), round(rot, 1), dz=-0.2)


def tree_ok(L: Lay, grid: TreeGrid, trails: list[Seg], name: str, x: float, y: float) -> bool:
    if river_dist(x, y) < water_half(y) + 2.5 + TRUNK[name] * 0.5:
        return False
    if L.slope(x, y) > SLOPE_MAX or not L.clear(x, y, TRUNK[name] + 0.5 * CROWN[name]):
        return False
    if any(seg_distance(x, y, s) < TRUNK[name] + 1.2 for s in trails):
        return False
    return not grid.crowded(x, y, TRUNK[name])


def forest(
    L: Lay,
    rng: random.Random,
    grid: TreeGrid,
    trails: list[Seg],
    target: int,
    centre: tuple[float, float],
) -> int:
    n = 0
    lim = HALF - 3.0
    for _ in range(target * 60):
        if n >= target:
            break
        x, y = rng.uniform(-lim, lim), rng.uniform(-lim, lim)
        name = choose(grid, rng, x, y)
        if name is None or not tree_ok(L, grid, trails, name, x, y):
            continue
        it = make_tree(name, x, y, rng, centre)
        L.items.append(it)
        grid.add(it)
        n += 1
    return n


def plaza_trees(L: Lay, rng: random.Random, grid: TreeGrid, plaza: Box, count: int) -> int:
    names = ("tree_spreading", "tree_mid", "tree_leaning", "palm_jungle", "tree_buttress_a")
    n = 0
    for _ in range(count * 200):
        if n >= count:
            break
        x = plaza.x + rng.uniform(-plaza.w / 2 + 4, plaza.w / 2 - 4)
        y = plaza.y + rng.uniform(-plaza.d / 2 + 4, plaza.d / 2 - 4)
        if abs(x) < 11.0:
            continue
        name = names[n % len(names)]
        saved, L.no_go = L.no_go, []
        ok = L.clear(x, y, TRUNK[name] + 4.0) and not grid.crowded(x, y, TRUNK[name] + 6.0)
        L.no_go = saved
        if ok:
            it = make_tree(name, x, y, rng, (plaza.x, plaza.y))
            L.items.append(it)
            grid.add(it)
            n += 1
    return n


def scatter(
    L: Lay,
    rng: random.Random,
    grid: TreeGrid,
    trails: list[Seg],
    names: tuple[str, ...],
    count: int,
    zone,
    clear: float,
    sink: float = 0.0,
    in_plaza: bool = False,
) -> int:
    n = 0
    for _ in range(count * 60):
        if n >= count:
            break
        x, y = rng.uniform(-HALF + 8, HALF - 8), rng.uniform(-HALF + 8, HALF - 8)
        name = names[rng.randrange(len(names))]
        r = max(max(SIZES[name][:2]) / 2 * 0.8, clear)
        if not zone(x, y) or L.slope(x, y) > 0.8:
            continue
        if river_dist(x, y) < water_half(y) + 0.8:
            continue
        saved = L.no_go
        if in_plaza:
            L.no_go = []
        ok = L.clear(x, y, r)
        L.no_go = saved
        if not ok or any(seg_distance(x, y, s) < r * 0.5 for s in trails):
            continue
        if any(
            math.hypot(t.x - x, t.y - y) < TRUNK[t.name] + r * 0.7 for t in grid.near(x, y, 6.0)
        ):
            continue
        it = Item(name, round(x, 2), round(y, 2), round(rng.uniform(0, 360), 1), dz=sink)
        if name.startswith("rock_"):
            low = min(L.h(px, py) for px, py in [(it.x, it.y), *corners(it.box)])
            it = Item(name, it.x, it.y, it.rot_deg, z=round(low + sink, 2))
        L.add(it, disc=r)
        n += 1
    return n


def undergrowth(L: Lay, rng: random.Random, grid: TreeGrid, trails: list[Seg], plaza: Box) -> None:
    def anywhere(x: float, y: float) -> bool:
        return True

    def ruin_edge(x: float, y: float) -> bool:
        return any(-6.0 < d < 1.0 for d in [_plaza_sd(plaza, x, y)])

    def inside_plaza(x: float, y: float) -> bool:
        return _plaza_sd(plaza, x, y) < -1.0 and abs(x) > 4.0

    scatter(L, rng, grid, trails, ("fern_big",), 130, anywhere, 1.2)
    scatter(L, rng, grid, trails, ("banana_plant",), 70, anywhere, 1.8)
    scatter(L, rng, grid, trails, ("shrub_a", "shrub_b"), 170, anywhere, 1.0)
    scatter(L, rng, grid, trails, ("flower_patch",), 60, anywhere, 1.0)
    scatter(L, rng, grid, trails, ("log_fallen",), 14, anywhere, 2.5, -0.1)
    scatter(L, rng, grid, trails, ("rock_moss_s",), 36, anywhere, 1.0, -0.15)
    scatter(L, rng, grid, trails, ("rock_moss_m",), 22, anywhere, 1.8, -0.35)
    scatter(L, rng, grid, trails, ("rock_moss_l",), 8, anywhere, 3.2, -0.7)
    scatter(L, rng, grid, trails, ("fern_big", "shrub_b"), 16, ruin_edge, 1.0, 0.0, True)
    scatter(L, rng, grid, trails, ("flower_patch", "shrub_a"), 12, inside_plaza, 1.2, 0.0, True)
    scatter(L, rng, grid, trails, ("rock_moss_s", "rock_moss_m"), 5, inside_plaza, 1.8, -0.2, True)


def _plaza_sd(b: Box, x: float, y: float) -> float:
    qx, qy = abs(x - b.x) - b.w / 2, abs(y - b.y) - b.d / 2
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0)
