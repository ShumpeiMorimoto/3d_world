import math
import random
from dataclasses import dataclass

from your_package.bl.footprint import Box, distance
from your_package.bl.village_plan import PLAZA_HALF, Plan

TREES = (
    ("k:tree", 3), ("k:tree-high", 2), ("k:tree-crooked", 2), ("k:tree-high-round", 2),
    ("k:tree-high-crooked", 1), ("n:tree_default", 2), ("n:tree_oak", 2), ("n:tree_fat", 1),
    ("n:tree_pineTallA", 1), ("n:tree_pineTallC", 1), ("n:tree_tall", 1),
)  # fmt: skip
ROCKS = ("k:rock-large", "k:rock-small", "k:rock-wide", "n:rock_tallA", "n:rock_tallB")
STONES = ("n:rock_smallA", "n:rock_smallB", "n:rock_smallE", "n:rock_smallF", "n:stone_smallG")
FLOWERS = (
    "n:flower_redA",
    "n:flower_yellowA",
    "n:flower_purpleA",
    "n:flower_redB",
    "n:flower_yellowB",
)
GRASS = ("n:grass_large", "n:grass", "n:grass_leafs", "n:grass_leafsLarge")
BUSHES = ("n:plant_bushLarge", "n:plant_bush", "n:plant_bushDetailed", "n:plant_bushLargeTriangle")
CROPS = ("n:crops_wheatStageB", "n:crops_cornStageC", "n:crop_turnip")


@dataclass(frozen=True)
class Item:
    kind: str
    x: float
    y: float
    rot_deg: float
    scale: float


class Blocker:
    def __init__(self, plan: Plan) -> None:
        self.solids = plan.solids
        self.roads = plan.roads
        self.fields = plan.fields
        self.plaza = Box(0.0, 0.0, 0.0, 2 * PLAZA_HALF, 2 * PLAZA_HALF)

    def blocked(self, x: float, y: float, margin: float) -> bool:
        for b in self.roads + self.fields + [self.plaza]:
            if distance(x, y, b) < margin + 0.3:
                return True
        return any(distance(x, y, b) < margin for b in self.solids)


class _Grid:
    def __init__(self, cell: float) -> None:
        self.cell = cell
        self.cells: dict[tuple[int, int], list[tuple[float, float]]] = {}

    def free(self, x: float, y: float, d: float) -> bool:
        gx, gy = int(x // self.cell), int(y // self.cell)
        span = int(d // self.cell) + 1
        return not any(
            (x - px) ** 2 + (y - py) ** 2 < d * d
            for i in range(-span, span + 1)
            for j in range(-span, span + 1)
            for px, py in self.cells.get((gx + i, gy + j), ())
        )

    def add(self, x: float, y: float) -> None:
        self.cells.setdefault((int(x // self.cell), int(y // self.cell)), []).append((x, y))


def _layer(
    rng: random.Random,
    grid: _Grid,
    blocker: Blocker,
    kinds: tuple[str, ...],
    weights: tuple[float, ...] | None,
    count: int,
    r_range: tuple[float, float],
    min_dist: float,
    margin: float,
    scale: tuple[float, float],
    inner_prob: float = 1.0,
) -> list[Item]:
    out: list[Item] = []
    r0, r1 = r_range
    for _ in range(count * 60):
        if len(out) >= count:
            break
        r = math.sqrt(rng.uniform(r0 * r0, r1 * r1))
        a = rng.uniform(0.0, 2 * math.pi)
        x, y = r * math.cos(a), r * math.sin(a)
        if r < 55.0 and rng.random() > inner_prob:
            continue
        if not grid.free(x, y, min_dist) or blocker.blocked(x, y, margin):
            continue
        grid.add(x, y)
        kind = rng.choices(kinds, weights)[0]
        out.append(Item(kind, x, y, rng.uniform(0.0, 360.0), rng.uniform(*scale)))
    return out


def _crops(rng: random.Random, plan: Plan) -> list[Item]:
    out: list[Item] = []
    for n, f in enumerate(plan.fields):
        kind = CROPS[n % len(CROPS)]
        y = f.y - f.d / 2 + 0.9
        while y < f.y + f.d / 2 - 0.5:
            x = f.x - f.w / 2 + 0.8
            while x < f.x + f.w / 2 - 0.5:
                out.append(Item(kind, x, y, rng.uniform(-8, 8), rng.uniform(0.9, 1.1)))
                x += 1.25
            y += 1.9
    return out


def scatter_village(seed: int, plan: Plan) -> list[Item]:
    rng = random.Random(seed + 100)
    blocker = Blocker(plan)
    items = _crops(rng, plan)
    weights = tuple(float(w) for _, w in TREES)
    names = tuple(k for k, _ in TREES)
    trees_in = _layer(
        rng, _Grid(6.0), blocker, names, weights, 70, (12.0, 55.0), 6.0, 3.2, (0.85, 1.15), 0.4
    )
    trees_out = _layer(
        rng, _Grid(6.0), blocker, names, weights, 900, (50.0, 150.0), 4.5, 3.0, (0.9, 1.4)
    )
    items += trees_in + trees_out
    g = _Grid(1.5)
    items += _layer(rng, g, blocker, ROCKS, None, 60, (30.0, 130.0), 6.0, 2.5, (0.9, 1.6))
    items += _layer(rng, g, blocker, STONES, None, 400, (6.0, 90.0), 2.0, 0.8, (0.8, 1.6))
    items += _layer(rng, g, blocker, BUSHES, None, 220, (8.0, 100.0), 2.5, 1.2, (0.9, 1.5))
    items += _layer(rng, g, blocker, FLOWERS, None, 900, (6.0, 90.0), 1.3, 0.8, (0.9, 1.4))
    items += _layer(rng, g, blocker, GRASS, None, 260, (5.0, 95.0), 3.0, 0.5, (0.8, 1.2))
    return items
