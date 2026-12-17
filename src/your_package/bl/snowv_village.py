import math
import random

from your_package.bl.footprint import Box
from your_package.bl.height_pads import Pad
from your_package.bl.layout_core import Layout
from your_package.bl.snowv_terrain import (
    BANK_HALF,
    bed_z,
    floor_z,
    river_dx,
    river_x,
    spine,
    spine_normal,
)
from your_package.bl.snowv_types import SIZES, Item, face_rot

Trail = tuple[float, float, float, float, float]
Lay = Layout[Item]
HOUSE_QUEUE = ("cabin_small",) * 5 + ("cabin_two",) * 4 + ("cabin_l",) * 3 + ("barn", "workshop")
PLAZA_Y = 4.0
PLAZA_SIZE = 15.0
Y_FROM, Y_TO = -86.0, 90.0


def place_if_free(
    L: Lay, name: str, x: float, y: float, rot: float, margin: float = 2.2, slope: float = 0.3
) -> Item | None:
    it = Item(name, round(x, 2), round(y, 2), round(rot, 1))
    if not L.free(it.box, margin) or L.max_slope(it) > slope:
        return None
    L.add(it, L.footprint_pad(it))
    return it


def plaza(L: Lay) -> tuple[float, float]:
    sx, sy = spine(PLAZA_Y)
    nx, ny = spine_normal(PLAZA_Y)
    cx, cy = sx + nx * 4.0, sy + ny * 4.0
    L.no_go.append(Box(cx, cy, 0.0, PLAZA_SIZE, PLAZA_SIZE))
    well = Item("well", round(cx, 2), round(cy, 2), 0.0)
    L.add(well, L.footprint_pad(well, 1.5, 2.0))
    return cx, cy


def inn(L: Lay, c: tuple[float, float]) -> Item:
    w, d, _ = SIZES["inn"]
    x = c[0] + PLAZA_SIZE / 2 + 1.8 + d / 2
    it = place_if_free(L, "inn", x, c[1], face_rot(-1.0, 0.0), 0.8, 0.4)
    assert it is not None
    return it


def bridge(L: Lay, name: str, y_lo: float, y_hi: float) -> tuple[Item, float]:
    ys = [y_lo + k * 0.5 for k in range(int((y_hi - y_lo) / 0.5) + 1)]
    yb = min(ys, key=lambda y: abs(river_dx(y)))
    rot = math.degrees(math.atan2(-river_dx(yb), 1.0))
    cx = river_x(yb)
    it = Item(name, round(cx, 2), round(yb, 2), round(rot, 2), z=round(bed_z(yb), 2))
    ux, uy = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for sgn in (-1, 1):
        e = BANK_HALF + 1.6
        L.pads.append(
            Pad(
                cx + sgn * e * ux,
                yb + sgn * e * uy,
                3.0,
                3.4,
                rot,
                round(floor_z(yb) + 0.1, 2),
                blend=2.0,
            )
        )
    L.add(it)
    L.no_go.append(Box(cx, yb, rot, 30.0, 5.0))
    return it, yb


def _rows(rng: random.Random, tier: int, side: int, y_from: float, y_to: float):
    y = y_from + rng.uniform(0, 8)
    while y < y_to:
        yield y, tier, side
        y += rng.uniform(11.0, 17.0)


def street_houses(L: Lay, rng: random.Random, queue: list[str]) -> list[Item]:
    slots = sorted(
        [
            *_rows(rng, 0, -1, Y_FROM, Y_TO),
            *_rows(rng, 0, 1, Y_FROM, Y_TO),
            *_rows(rng, 1, 1, Y_FROM + 6, Y_TO - 15),
        ],
        key=lambda s: s[0],
    )
    placed: list[Item] = []
    for _ in range(3):
        rng.shuffle(slots)
        for y, tier, side in list(slots):
            if not queue:
                break
            name = queue[0]
            w, d, _ = SIZES[name]
            sx, sy = spine(y)
            nx, ny = spine_normal(y)
            lat = 2.2 + rng.uniform(2.0, 5.0) + d / 2 + (rng.uniform(14.0, 22.0) if tier else 0.0)
            px, py = sx + nx * side * lat, sy + ny * side * lat
            rot = face_rot(-nx * side, -ny * side) + rng.uniform(-10.0, 10.0)
            it = place_if_free(L, name, px, py, rot, 2.4)
            if it is not None:
                placed.append(it)
                queue.pop(0)
                slots.remove((y, tier, side))
        if not queue:
            break
    return placed


def west_cabins(L: Lay, rng: random.Random, y0: float) -> list[Item]:
    out: list[Item] = []
    for name, dy in (("cabin_small", -9.0), ("cabin_two", 6.0), ("cabin_small", 22.0)):
        y = y0 + dy
        for tries in range(8):
            d = SIZES[name][1]
            x = river_x(y) - (BANK_HALF + 4.5 + d / 2 + rng.uniform(0, 2.5) + tries * 0.8)
            it = place_if_free(
                L, name, x, y + tries * 1.5, face_rot(1.0, 0.0) + rng.uniform(-8, 8), 2.2
            )
            if it is not None:
                out.append(it)
                break
    return out


def _best(
    L: Lay, rng: random.Random, name: str, ys: range, us: range, slope: float, face_y: float | None
) -> Item | None:
    cands: list[tuple[float, float, float]] = []
    for y in ys:
        for u in us:
            x = river_x(y) + u
            it = Item(name, x, float(y))
            if L.max_slope(it) < slope and L.free(it.box, 3.0):
                cands.append((L.h(x, y) + rng.uniform(0.0, 1.5), x, float(y)))
    for _, x, y in sorted(cands, reverse=True):
        sx, sy = spine(y if face_y is None else face_y)
        got = place_if_free(L, name, x, y, face_rot(sx - x, sy - y), 3.0, slope)
        if got is not None:
            return got
    return None


def chapel(L: Lay, rng: random.Random) -> tuple[Item, Item] | None:
    c = _best(L, rng, "chapel", range(-12, 48, 4), range(58, 100, 5), 0.22, None)
    if c is None:
        return None
    L.pads.remove(L.pads[-1])
    fx, fy = c.front
    _, d, _ = SIZES["chapel"]
    zs = L.h(*c.at(d / 2 + 3.2, 0.0))
    L.pads.append(Pad(c.x, c.y, 9.6, d + 2.0, c.rot_deg, round(zs + 1.76, 2), blend=3.0))
    sx, sy = c.at(d / 2 + 1.6, 0.0)
    st = Item("stairs_slope", round(sx, 2), round(sy, 2), c.rot_deg, z=round(zs, 2))
    L.pads.append(Pad(sx, sy, 3.2, 3.2, c.rot_deg, round(zs, 2), round(zs + 1.76, 2), blend=1.6))
    L.add(st)
    return c, st


def bell_tower(L: Lay, rng: random.Random) -> Item | None:
    return _best(L, rng, "bell_tower", range(-70, -20, 4), range(88, 130, 5), 0.3, None)


def station_site(L: Lay, rng: random.Random) -> Item | None:
    best: tuple[float, float, float] | None = None
    for y in range(40, 62, 3):
        for u in range(34, 52, 3):
            x = river_x(y) + u
            it = Item("station_valley", x, float(y), -90.0)
            if L.free(it.box, 3.0) and (best is None or L.max_slope(it) < best[0]):
                best = (L.max_slope(it), x, float(y))
    if best is None:
        return None
    return place_if_free(L, "station_valley", best[1], best[2], -90.0, 3.0, 0.5)


def spine_trails() -> list[Trail]:
    out: list[Trail] = []
    y = -96.0
    while y < 96.0:
        a, b = spine(y), spine(y + 8.0)
        out.append((a[0], a[1], b[0], b[1], 1.9))
        y += 8.0
    return out
