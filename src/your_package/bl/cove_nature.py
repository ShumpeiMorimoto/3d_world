import math
import random

from your_package.bl.cove_heights import Pad
from your_package.bl.cove_place import Layout
from your_package.bl.cove_terrain import (
    BAY,
    ISLE,
    ISLE_R,
    PLATEAU_Z,
    WATER_Z,
    bay_distance,
    beach_width,
    coast_distance,
    terrace_width,
)
from your_package.bl.cove_types import SIZES, Item, axis_rot, face_rot

BLOCK_STEP = 7.0
BLOCK_NAMES = ("cliff_block", "cliff_block_b", "cliff_block_c")
BLOCK_WEIGHTS = ((3, 2, 3), (2, 4, 1))
BLOCK_RINGS = ((7.0, -2.2, 1.0), (11.5, -2.6, 1.6))
SEA_ROCK_Z = -1.4
ARCH_OFFSHORE = 20.0
ARCH_X = -14.0
V3 = tuple[float, float]


def _ray_cross(L: Layout, phi: float, z_level: float) -> tuple[float, float] | None:
    r = 20.0
    while r < 190.0:
        x, y = BAY[0] + r * math.cos(phi), BAY[1] + r * math.sin(phi)
        if L.h(x, y) >= z_level:
            return (x, y) if r > 20.0 else None
        r += 1.0
    return None


def pick_block(rng: random.Random, ring: int, prev: str | None) -> str:
    pool = [(n, w) for n, w in zip(BLOCK_NAMES, BLOCK_WEIGHTS[ring], strict=True) if n != prev]
    return rng.choices([n for n, _ in pool], [w for _, w in pool])[0]


def cliff_blocks(L: Layout, rng: random.Random) -> int:
    n = 0
    for ring, (z_level, sink, push) in enumerate(BLOCK_RINGS):
        phi = 0.0
        prev: str | None = None
        while phi < 2 * math.pi:
            pt = _ray_cross(L, phi, z_level)
            if pt is None:
                phi += 0.02
                continue
            x, y = pt
            r = math.hypot(x - BAY[0], y - BAY[1])
            phi += BLOCK_STEP / r
            if push > 1.0 and rng.random() < 0.4:
                continue
            gx = L.h(x + 1.0, y) - L.h(x - 1.0, y)
            gy = L.h(x, y + 1.0) - L.h(x, y - 1.0)
            g = math.hypot(gx, gy)
            fx, fy = (-gx / g, -gy / g) if g > 1e-6 else (BAY[0] - x, BAY[1] - y)
            name = pick_block(rng, ring, prev)
            depth = 3.0 + push + rng.uniform(-1.4, 1.0)
            cx, cy = x - fx * depth, y - fy * depth
            item = Item(
                name,
                round(cx, 2),
                round(cy, 2),
                round(face_rot(fx, fy) + rng.uniform(-24, 24), 1),
                dz=sink + rng.uniform(-0.4, 0.4),
            )
            if L.free(item.box, 0.0) and L.h(cx, cy) > WATER_Z + 0.5:
                L.add(item)
                prev = name
                n += 1
    return n


def _pick(rng: random.Random, names: tuple[str, ...]) -> str:
    return names[rng.randrange(len(names))]


def _sample_land(
    L: Layout, rng: random.Random, count: int, zone, tries: int = 4000
) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    for _ in range(tries):
        if len(out) >= count:
            break
        x, y = rng.uniform(-150, 150), rng.uniform(-150, 150)
        if zone(x, y):
            out.append((x, y))
    return out


def scatter(
    L: Layout,
    rng: random.Random,
    names: tuple[str, ...],
    count: int,
    zone,
    clear: float,
    slope: float = 0.4,
    sink: float = 0.0,
    face=None,
    gap: float = 0.0,
) -> int:
    n = 0
    for x, y in _sample_land(L, rng, count * 60, zone):
        if n >= count:
            break
        name = _pick(rng, names)
        r = max(SIZES[name][:2]) / 2 * 0.8 + gap
        if L.slope(x, y) > slope or not L.clear(x, y, max(clear, r)):
            continue
        rot = rng.uniform(0, 360) if face is None else face(x, y) + rng.uniform(-15, 15)
        L.add(Item(name, round(x, 2), round(y, 2), round(rot, 1), dz=sink), disc=r)
        n += 1
    return n


def _beach(L: Layout, x: float, y: float) -> bool:
    a = bay_distance(x, y)
    bw = beach_width(y)
    return y > BAY[1] + 5 and bw * 0.45 <= a <= bw + 2.5 and L.h(x, y) > 0.8


def _terrace(L: Layout, x: float, y: float) -> bool:
    a = bay_distance(x, y)
    bw, tw = beach_width(y), terrace_width(y)
    return tw > 8 and bw + 3.5 <= a <= bw + tw - 1.0


def _top(L: Layout, x: float, y: float) -> bool:
    return L.h(x, y) > PLATEAU_Z - 2.2 and coast_distance(x, y) > 3.0


def _toward_bay(x: float, y: float) -> float:
    return axis_rot(BAY[0] - x, BAY[1] - y)


def palm_groups(
    L: Layout, rng: random.Random, names: tuple[str, ...], groups: int, zone, face=None
) -> int:
    n = 0
    for gx, gy in _sample_land(L, rng, groups * 40, zone, tries=6000):
        if n >= groups:
            break
        if L.slope(gx, gy) > 0.3 or not L.clear(gx, gy, 3.0):
            continue
        for _ in range(rng.randint(2, 4)):
            a, r = rng.uniform(0, 2 * math.pi), rng.uniform(1.4, 3.4)
            px, py = gx + r * math.cos(a), gy + r * math.sin(a)
            if not L.land(px, py, 0.8) or L.slope(px, py) > 0.35 or not L.clear(px, py, 1.3):
                continue
            rot = rng.uniform(0, 360) if face is None else face(px, py) + rng.uniform(-15, 15)
            L.add(Item(_pick(rng, names), round(px, 2), round(py, 2), round(rot, 1)), disc=1.3)
        n += 1
    return n


def plants(L: Layout, rng: random.Random) -> None:
    palm_groups(L, rng, ("palm_lean",), 26, lambda x, y: _beach(L, x, y), _toward_bay)
    palm_groups(L, rng, ("palm_straight", "palm_lean"), 22, lambda x, y: _terrace(L, x, y))
    palm_groups(L, rng, ("palm_straight", "palm_lean"), 20, lambda x, y: _top(L, x, y))
    scatter(L, rng, ("shrub",), 50, lambda x, y: _top(L, x, y) or _terrace(L, x, y), 1.8, 0.5)
    scatter(L, rng, ("fern",), 60, lambda x, y: _terrace(L, x, y) or _top(L, x, y), 1.8, 0.5)
    scatter(L, rng, ("shrub", "fern"), 24, lambda x, y: _beach(L, x, y), 2.0, 0.3)
    for cx, cy in _sample_land(L, rng, 60, lambda x, y: _terrace(L, x, y) or _top(L, x, y)):
        for _ in range(5):
            px, py = cx + rng.uniform(-1.8, 1.8), cy + rng.uniform(-1.8, 1.8)
            if L.land(px, py, 1.0) and L.slope(px, py) < 0.45 and L.clear(px, py, 0.6):
                L.add(Item("grass_tuft", round(px, 2), round(py, 2), rng.uniform(0, 360)), disc=0.4)


def land_rocks(L: Layout, rng: random.Random) -> None:
    scatter(
        L, rng, ("rock_small", "rock_medium"), 16, lambda x, y: _beach(L, x, y), 2.5, 0.35, -0.2
    )
    foot = lambda x, y: (  # noqa: E731
        y > BAY[1] and 4.5 < L.h(x, y) < 8.0 and L.slope(x, y) > 0.2 and coast_distance(x, y) > 6
    )
    scatter(L, rng, ("rock_large", "rock_medium"), 10, foot, 3.0, 2.0, -0.6)


def shallow_rocks(L: Layout, rng: random.Random) -> None:
    def zone(x: float, y: float) -> bool:
        return y > BAY[1] and -1.5 < L.h(x, y) < -0.4 and bay_distance(x, y) > -12

    scatter(L, rng, ("rock_medium", "rock_small", "rock_large"), 10, zone, 3.5, 0.6, -0.3)


def _sea_site(L: Layout, rng: random.Random, spacing: float) -> list[V3]:
    pts: list[V3] = []
    for x, y in _sample_land(L, rng, 400, lambda x, y: y < -100 and abs(x) < 110):
        b = coast_distance(x, y)
        if -34.0 < b < -7.0 and L.h(x, y) < -3.0 and L.clear(x, y, spacing):
            pts.append((x, y))
    return pts


def sea_rocks(L: Layout, rng: random.Random) -> None:
    y_arch = ISLE[1] - math.sqrt((ISLE_R + ARCH_OFFSHORE) ** 2 - (ARCH_X - ISLE[0]) ** 2)
    arch = Item("sea_arch", ARCH_X, round(y_arch, 2), 90.0, z=SEA_ROCK_Z)
    w, d, _ = SIZES["sea_arch"]
    L.pads.append(Pad(arch.x, arch.y, d + 4.0, w + 4.0, 0.0, SEA_ROCK_Z, blend=4.0))
    L.add(arch, disc=7.0)
    placed = 0
    for x, y in _sea_site(L, rng, 14.0):
        if placed >= 9:
            break
        if not L.clear(x, y, 12.0):
            continue
        name = ("rock_large", "rock_large", "rock_medium")[placed % 3]
        w, d, _ = SIZES[name]
        L.pads.append(Pad(x, y, w + 1.5, d + 1.5, 0.0, SEA_ROCK_Z, blend=3.0))
        L.add(Item(name, round(x, 2), round(y, 2), rng.uniform(0, 360), z=SEA_ROCK_Z), disc=5.0)
        placed += 1
