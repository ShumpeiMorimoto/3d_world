import math
import random

from your_package.bl.cove_noise import fbm
from your_package.bl.footprint import corners
from your_package.bl.layout_core import Layout
from your_package.bl.snowv_terrain import (
    BANK_HALF,
    ICE_END,
    ICE_HALF,
    SEED,
    SIZE,
    bed_z,
    river_dist,
    river_x,
    spine,
)
from your_package.bl.snowv_types import SIZES, Item, face_rot

Lay = Layout[Item]
HALF = SIZE / 2 - 8.0
CLIFF_WEIGHTS = {"cliff_block": 3, "cliff_block_b": 2}
CLIFF_RINGS = ((-1, 6.5), (-1, 13.5), (1, 19.0))
TREE_CLEAR = {"pine_large": 1.9, "pine_medium": 1.4, "pine_small": 1.0, "bare_tree": 1.5}


def base_z(L: Lay, it: Item) -> float:
    return min(L.h(px, py) for px, py in [(it.x, it.y), *corners(it.box)])


def _cross(L: Lay, y: float, side: int, z_level: float) -> tuple[float, float] | None:
    u = 6.0
    while u < 190.0:
        x = river_x(y) + side * u
        if abs(x) < HALF and L.h(x, y) >= z_level:
            return x, y
        u += 1.0
    return None


def pick_cliff(rng: random.Random, run: list[str]) -> str:
    name = rng.choices(list(CLIFF_WEIGHTS), list(CLIFF_WEIGHTS.values()))[0]
    if len(run) >= 2 and run[-1] == run[-2] == name:
        return next(n for n in CLIFF_WEIGHTS if n != name)
    return name


def cliffs(L: Lay, rng: random.Random) -> int:
    n = 0
    for ring, (side, z_level) in enumerate(CLIFF_RINGS):
        y, run = -125.0, []
        while y < 125.0:
            y += rng.uniform(5.0, 8.0) if rng.random() < 0.55 else rng.uniform(13.0, 27.0)
            pt = _cross(L, y, side, z_level + rng.uniform(-1.8, 1.8))
            if pt is None or rng.random() < (0.3 if ring == 2 else 0.1):
                continue
            x, y0 = pt
            gx = L.h(x + 1.0, y0) - L.h(x - 1.0, y0)
            gy = L.h(x, y0 + 1.0) - L.h(x, y0 - 1.0)
            g = math.hypot(gx, gy) or 1.0
            fx, fy = -gx / g, -gy / g
            depth = 3.0 + rng.uniform(-2.2, 2.0)
            name = pick_cliff(rng, run)
            it = Item(
                name,
                round(x - fx * depth, 2),
                round(y0 - fy * depth, 2),
                round(face_rot(fx, fy) + rng.uniform(-36, 36), 1),
            )
            z = base_z(L, it) - 1.1 + rng.uniform(-0.8, 0.5)
            it = Item(name, it.x, it.y, it.rot_deg, z=round(z, 2))
            if not L.free(it.box, 0.0):
                continue
            L.add(it)
            run.append(name)
            n += 1
            if rng.random() < 0.3:
                rk = Item(
                    "rock_large",
                    round(it.x - gy / g * rng.uniform(5.5, 7.5), 2),
                    round(it.y + gx / g * rng.uniform(5.5, 7.5), 2),
                    rng.uniform(0, 360),
                )
                rk = Item(rk.name, rk.x, rk.y, rk.rot_deg, z=round(base_z(L, rk) - 0.5, 2))
                if L.free(rk.box, 0.0):
                    L.add(rk)
            if rng.random() < 0.3 and abs(it.y) < 110:
                top = Item(
                    "cliff_block_b" if name == "cliff_block" else "cliff_block",
                    round(it.x + gx / g * 1.6, 2),
                    round(it.y + gy / g * 1.6, 2),
                    round(it.rot_deg + rng.uniform(-30, 30), 1),
                    z=round(z + 5.2 + rng.uniform(0, 1.2), 2),
                )
                if L.free(top.box, -1.0):
                    L.add(top)
    return n


def _sample(rng: random.Random, tries: int):
    for _ in range(tries):
        yield rng.uniform(-HALF, HALF), rng.uniform(-HALF, HALF)


def scatter(
    L: Lay,
    rng: random.Random,
    names: tuple[str, ...],
    count: int,
    zone,
    clear: float,
    slope: float = 0.5,
    sink: float = 0.0,
    foot: bool = False,
) -> int:
    n = 0
    for x, y in _sample(rng, count * 80):
        if n >= count:
            break
        name = names[rng.randrange(len(names))]
        r = max(SIZES[name][:2]) / 2 * 0.8
        if not zone(x, y) or L.slope(x, y) > slope or not L.clear(x, y, max(clear, r)):
            continue
        it = Item(name, round(x, 2), round(y, 2), round(rng.uniform(0, 360), 1), dz=sink)
        if foot:
            it = Item(name, it.x, it.y, it.rot_deg, z=round(base_z(L, it) + sink, 2))
        L.add(it, disc=r)
        n += 1
    return n


def _clearing(x: float, y: float) -> float:
    return fbm(x, y, SEED + 40, 38.0, 2)


def _floor(L: Lay, x: float, y: float) -> bool:
    return abs(y) < 100 and -18.0 < x - river_x(y) < 60.0


def forest(L: Lay, rng: random.Random, target: int) -> int:
    n = 0
    for x, y in _sample(rng, target * 14):
        if n >= target:
            break
        z = L.h(x, y)
        if z < 0.5 or z > 52.0 or river_dist(x, y) < BANK_HALF + 2.5:
            continue
        sx, _ = spine(y)
        if abs(y) < 100 and abs(x - sx) < 5.0:
            continue
        keep = 0.12 if _floor(L, x, y) else 0.95
        keep *= min(1.0, max(0.0, (_clearing(x, y) + 0.12) * 4.0))
        if z > 36.0:
            keep *= max(0.0, (52.0 - z) / 16.0)
        if rng.random() > keep or L.slope(x, y) > 0.95:
            continue
        pick = rng.random()
        if z > 32.0:
            name = "pine_small"
        elif z > 15.0:
            name = "pine_medium" if pick < 0.7 else "pine_small"
        else:
            name = "pine_large" if pick < 0.45 else ("pine_medium" if pick < 0.85 else "pine_small")
        r = TREE_CLEAR[name]
        if not L.clear(x, y, r + 0.3):
            continue
        L.add(Item(name, round(x, 2), round(y, 2), round(rng.uniform(0, 360), 1)), disc=r)
        n += 1
    return n


def _river_band(lo: float, hi: float):
    return lambda x, y: abs(y) < ICE_END and lo < river_dist(x, y) < hi


def river_life(L: Lay, rng: random.Random) -> None:
    scatter(L, rng, ("bare_tree",), 16, _river_band(BANK_HALF + 2.0, 13.0), 3.0, 0.35)
    scatter(L, rng, ("snow_shrub",), 46, _river_band(BANK_HALF + 1.2, 16.0), 1.8, 0.35)
    scatter(
        L,
        rng,
        ("rock_medium", "rock_small"),
        22,
        _river_band(BANK_HALF + 1.0, 9.0),
        2.2,
        0.4,
        -0.2,
        True,
    )
    placed = 0
    for y in (rng.uniform(-100, 100) for _ in range(400)):
        if placed >= 14:
            break
        off = rng.uniform(-ICE_HALF + 1.2, ICE_HALF - 1.2)
        it = Item(
            "ice_block",
            round(river_x(y) + off, 2),
            round(y, 2),
            rng.uniform(0, 360),
            z=round(bed_z(y) - 0.45, 2),
        )
        if all(math.hypot(o.x - it.x, o.y - it.y) > 6.0 for o in L.items if o.name == "ice_block"):
            L.add(it)
            placed += 1


def village_trees(L: Lay, rng: random.Random) -> None:
    def zone(x: float, y: float) -> bool:
        sx, _ = spine(y)
        return abs(y) < 95 and abs(x - sx) > 7.0 and -17.0 < x - river_x(y) < 62.0

    scatter(L, rng, ("pine_medium", "pine_large", "pine_small"), 34, zone, 4.5, 0.3)
    scatter(L, rng, ("snow_shrub",), 22, zone, 2.5, 0.3)


def slope_rocks(L: Lay, rng: random.Random) -> None:
    def zone(lo: float, hi: float):
        return lambda x, y: lo < L.h(x, y) < hi and abs(y) < 140

    scatter(L, rng, ("rock_large",), 14, zone(4.0, 45.0), 4.0, 0.9, -0.8, True)
    scatter(L, rng, ("rock_medium",), 34, zone(2.0, 48.0), 2.5, 0.9, -0.5, True)
    scatter(L, rng, ("rock_small",), 48, zone(1.0, 50.0), 1.5, 0.9, -0.2, True)


def peaks(L: Lay, rng: random.Random) -> int:
    n = 0
    for half, count, shift in ((168.0, 16, 0.0), (190.0, 18, 0.5)):
        perim = 8.0 * half
        for k in range(count):
            t = ((k + shift) / count + rng.uniform(-0.012, 0.012)) % 1.0 * perim
            side, off = divmod(t, 2.0 * half)
            off -= half
            x, y = [(off, -half), (half, off), (-off, half), (-half, -off)][int(side)]
            name = rng.choice(("peak_a", "peak_b"))
            it = Item(
                name,
                round(x, 2),
                round(y, 2),
                rng.choice((0.0, 90.0, 180.0, 270.0)) + rng.uniform(-20, 20),
            )
            z = base_z(L, it) - 3.0
            L.items.append(Item(name, it.x, it.y, it.rot_deg, z=round(z, 2)))
            n += 1
    return n
