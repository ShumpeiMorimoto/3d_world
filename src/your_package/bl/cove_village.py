import math
import random

from your_package.bl.cove_place import Layout
from your_package.bl.cove_terrain import (
    BAY,
    BAY_R,
    BEACH_W,
    STEP_W,
    TERRACE_W,
    bay_distance,
    beach_width,
    terrace_width,
)
from your_package.bl.cove_types import SIZES, Item, face_rot
from your_package.bl.footprint import Box, corners

ROW_R = (77.0, 89.0)
CORRIDOR_HALF = 4.5
CORRIDOR_Y = (68.0, 100.0)
PHI_RANGE = (22.0, 158.0)
GAP = (2.0, 6.0)
SEQUENCES: dict[tuple[int, int], tuple[str, ...]] = {
    (0, 1): ("warehouse", "hut_b", "warehouse", "hut_a", "hut_b", "hut_a", "hut_b"),
    (0, -1): ("tavern", "hut_a", "smithy", "hut_b", "hut_a", "watchtower", "hut_a"),
    (1, 1): ("hut_a", "hut_b", "hut_a", "hut_b", "hut_a", "hut_b", "hut_a"),
    (1, -1): ("hut_b", "hut_a", "hut_b", "hut_a", "hut_b", "hut_a", "hut_b"),
}
MAX_SLOPE = 0.22
RETRY = 14


def corridor() -> Box:
    return Box(0.0, sum(CORRIDOR_Y) / 2, 0.0, CORRIDOR_HALF * 2, CORRIDOR_Y[1] - CORRIDOR_Y[0])


def _on_terrace(item: Item) -> bool:
    for px, py in corners(item.box, 0.5):
        a = bay_distance(px, py)
        lo = beach_width(py) + STEP_W + 0.3
        hi = (beach_width(py) + terrace_width(py)) - 1.5
        if not lo <= a <= hi:
            return False
    return True


def _try(L: Layout, name: str, phi: float, r: float, rng: random.Random) -> Item | None:
    p = math.radians(phi)
    x, y = BAY[0] + r * math.cos(p), BAY[1] + r * math.sin(p)
    fx, fy = BAY[0] - x, BAY[1] - y
    rot = face_rot(fx, fy) + rng.uniform(-9.0, 9.0)
    item = Item(name, round(x, 2), round(y, 2), round(rot, 1))
    if not _on_terrace(item) or L.max_slope(item) > MAX_SLOPE or not L.free(item.box, 1.5):
        return None
    return item


def plan_buildings(L: Layout, rng: random.Random) -> list[Item]:
    L.no_go.append(corridor())
    placed: list[Item] = []
    for (row, side), names in SEQUENCES.items():
        r_row = ROW_R[row]
        phi = 90.0 - side * math.degrees((CORRIDOR_HALF + 1.0) / r_row)
        for name in names:
            w, d, _ = SIZES[name]
            r = r_row + rng.uniform(-1.2, 1.2) + (d - 7.0) * 0.15
            for _ in range(RETRY):
                step = math.degrees((w / 2) / r)
                cand = phi - side * step
                if not PHI_RANGE[0] <= cand <= PHI_RANGE[1]:
                    break
                item = _try(L, name, cand, r, rng)
                if item is not None:
                    L.add(item, L.footprint_pad(item))
                    placed.append(item)
                    gap = rng.uniform(*GAP)
                    phi = cand - side * math.degrees((w / 2 + gap) / r)
                    break
                phi -= side * math.degrees(2.0 / r)
    return placed


def terrace_band() -> tuple[float, float]:
    return BAY_R + BEACH_W + STEP_W, BAY_R + BEACH_W + TERRACE_W
