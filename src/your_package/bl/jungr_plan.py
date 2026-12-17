import math
import random
from dataclasses import dataclass

from your_package.bl import jungr_camp, jungr_dress, jungr_jungle, jungr_river, jungr_ruins
from your_package.bl.footprint import Box
from your_package.bl.height_pads import PadMap
from your_package.bl.jungr_layout import new_layout
from your_package.bl.jungr_terrain import SEED, raw_height, river_x
from your_package.bl.jungr_types import SIZES, Item

Trail = tuple[float, float, float, float, float]
FOREST = 1250


@dataclass
class Plan:
    items: list[Item]
    heights: PadMap
    trails: list[Trail]
    plaza: Box
    avenue: Box
    camp: tuple[float, float]
    start: tuple[float, float, float]
    pyramid: Item
    shot_tower: Item

    def z_of(self, it: Item) -> float:
        return it.z if it.z is not None else self.heights(it.x, it.y) + it.dz


def _end(b: Item, sgn: int, extra: float = 1.5) -> tuple[float, float]:
    half = SIZES[b.name][0] / 2 + extra
    r = math.radians(b.rot_deg)
    return b.x + sgn * half * math.cos(r), b.y + sgn * half * math.sin(r)


def make_trails(stone: Item, rope: Item, tower: Item, treas: Item) -> list[Trail]:
    cx, cy = jungr_camp.CAMP
    sw, se = _end(stone, -1), _end(stone, 1)
    rw, re = _end(rope, -1), _end(rope, 1)
    tx, ty = treas.at(4.5, 0.0)
    ax, ay = tower.at(10.5, 0.0)
    return [
        (cx - 3.0, cy + 8.0, 14.0, -66.0, 1.1),
        (14.0, -66.0, 6.0, -55.0, 1.1),
        (6.0, -55.0, 0.0, -49.0, 1.1),
        (30.0, 27.0, rw[0], rw[1], 1.0),
        (cx + 8.0, cy, river_x(cy) - 4.0, cy, 0.9),
        (32.0, -3.0, sw[0], sw[1], 1.2),
        (se[0], se[1], tx, ty, 1.2),
        (se[0], se[1], ax, ay, 1.0),
        (re[0], re[1], ax, ay, 1.0),
    ]


def trail_boxes(trails: list[Trail]) -> list[Box]:
    out = []
    for x0, y0, x1, y1, hw in trails:
        ln = math.hypot(x1 - x0, y1 - y0)
        out.append(
            Box(
                (x0 + x1) / 2, (y0 + y1) / 2, math.degrees(math.atan2(y1 - y0, x1 - x0)), ln, hw * 2
            )
        )
    return out


def plan_jungle(seed: int = SEED, forest: int = FOREST) -> Plan:
    rng = random.Random(seed)
    L = new_layout()
    jungr_ruins.plaza_pad(L)
    pyr = jungr_ruins.pyramid(L)
    jungr_ruins.temple(L)
    jungr_ruins.avenue(L, rng)
    jungr_ruins.plaza_core(L, rng)
    walls = jungr_ruins.perimeter_walls(L, rng)
    stone, rope = jungr_river.bridges(L)
    jungr_river.ledge(L)
    jungr_river.cliff_wall(L, rng)
    treas = jungr_river.treasury(L, rng)[0]
    ty = 24.0
    tower, _ = jungr_ruins.tower_hill(L, L.h(river_x(ty) + 20.0, ty), 20.0, ty, river_x(ty))
    jungr_camp.camp(L, rng)
    jungr_dress.pyramid_vines(L, rng)
    jungr_dress.plaza_props(L, rng, walls)
    jungr_dress.plaza_rubble(L, random.Random(seed + 99), jungr_ruins.PLAZA)
    trails = make_trails(stone, rope, tower, treas)
    plaza = jungr_ruins.PLAZA
    avenue = Box(0.0, -31.0, 0.0, 22.0, 36.0)
    L.no_go.extend([Box(plaza.x, plaza.y, 0.0, plaza.w + 3.0, plaza.d + 3.0), avenue])
    grid = jungr_jungle.TreeGrid()
    jungr_jungle.plaza_trees(L, rng, grid, plaza, 5)
    jungr_jungle.forest(L, rng, grid, trails, forest, (plaza.x, plaza.y))
    jungr_jungle.undergrowth(L, rng, grid, trails, plaza)
    jungr_river.river_life(L, rng)
    jungr_dress.hang_vines(L, rng)
    heights = PadMap(raw_height, L.pads)
    sy = -62.0
    start = (0.0, sy, heights(0.0, sy))
    return Plan(L.items, heights, trails, plaza, avenue, jungr_camp.CAMP, start, pyr[0], tower)
