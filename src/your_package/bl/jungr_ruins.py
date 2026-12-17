import random

from your_package.bl.footprint import Box
from your_package.bl.height_pads import Pad
from your_package.bl.jungr_layout import Lay
from your_package.bl.jungr_types import (
    PYRAMID,
    PYRAMID_Z,
    SIZES,
    Item,
    face_rot,
)

PYR = (0.0, 44.0)
PLAZA = Box(0.0, 7.0, 0.0, 64.0, 42.0)
AVENUE_X = 8.5
AVENUE_Y = (-20.5, -27.5, -34.5)
GATE_Y = -47.0
Seg = tuple[float, float, float, float, float]


def pyramid(L: Lay) -> list[Item]:
    base = L.add(Item(PYRAMID[0], PYR[0], PYR[1], 0.0, z=0.0))
    parts = [base]
    for name, z in zip(PYRAMID[1:], PYRAMID_Z[1:], strict=True):
        it = Item(name, PYR[0], PYR[1], 0.0, z=z)
        L.items.append(it)
        parts.append(it)
    L.pads.append(Pad(PYR[0], PYR[1], 27.0, 33.0, 0.0, 0.0, blend=7.0))
    return parts


def plaza_pad(L: Lay) -> None:
    L.pads.append(Pad(PLAZA.x, PLAZA.y, PLAZA.w, PLAZA.d, 0.0, 0.0, blend=6.0))
    L.pads.append(Pad(0.0, -31.0, 16.0, 36.0, 0.0, -0.1, -0.5, blend=5.0))


def _fit(L: Lay, it: Item, margin: float = 0.3) -> Item | None:
    if not L.free(it.box, margin):
        return None
    return L.add(it)


def avenue(L: Lay, rng: random.Random) -> None:
    for k, y in enumerate(AVENUE_Y):
        lead = rng.choice((-1, 1))
        for side in (-1, 1):
            if k == 1 and side == -lead and rng.random() < 0.6:
                continue
            name = "colonnade_standing" if side == lead else "colonnade_broken"
            if k == 2:
                name = "colonnade_broken" if side == lead else "colonnade_standing"
            rot = 90.0 if side < 0 else 270.0
            _fit(L, Item(name, side * AVENUE_X, y + rng.uniform(-0.4, 0.4), rot, dz=0.0), -0.2)
    for y, name in ((-16.0, "mask_pillar"), (-42.0, "stele")):
        for side in (-1, 1):
            _fit(L, Item(name, side * 5.2, y, rng.uniform(-8, 8) + (0 if side < 0 else 180)))
    _fit(L, Item("column_fallen", 3.2, -30.0, 90.0 + rng.uniform(-12, 12)))
    _fit(L, Item("gate_ruin", 0.0, GATE_Y, 0.0))


def plaza_core(L: Lay, rng: random.Random) -> None:
    _fit(L, Item("altar", 0.0, 12.0, 0.0))
    _fit(L, Item("stone_bowl", -7.0, 4.0, rng.uniform(0, 360)))
    _fit(L, Item("stone_bowl", 8.5, 8.0, rng.uniform(0, 360)))
    for side in (-1, 1):
        _fit(
            L,
            Item("glyph_block", side * 13.0, 18.0, rng.uniform(-15, 15) + (0 if side < 0 else 90)),
        )
        _fit(L, Item("stele", side * 20.0, 6.0, rng.uniform(0, 360)))
        _fit(L, Item("mask_pillar", side * 6.0, 24.0, 0.0))
    _fit(L, Item("column_fallen", -17.0, 2.0, rng.uniform(-25, 25)))
    _fit(L, Item("column_fallen", 14.0, -7.0, 90.0 + rng.uniform(-20, 20)))
    _fit(L, Item("arch_corbel", -18.0, 28.0, 0.0))
    _fit(L, Item("arch_corbel", 20.0, -9.0, 90.0))
    for side in (-1, 1):
        for y in (31.0, 38.0):
            name = rng.choice(("colonnade_broken", "colonnade_standing"))
            _fit(L, Item(name, side * 20.5, y, 90.0 if side < 0 else 270.0))


def temple(L: Lay) -> Item:
    it = Item("temple_small", -43.0, 8.0, 90.0)
    L.pads.append(L.footprint_pad(it, 3.0, 3.0))
    return L.add(it)


def _edge_segments() -> list[Seg]:
    hw, hd = PLAZA.w / 2 + 1.5, PLAZA.d / 2 + 1.5
    cy = PLAZA.y
    segs: list[Seg] = []
    x = -hw + 2.0
    while x < hw - 2.0:
        if abs(x) > 10.0:
            segs.append((x, cy - hd, 180.0, 4.0, 0.0))
        x += 4.0
    y = cy - hd + 4.0
    while y < cy + hd - 4.0:
        if not (-8.0 < y < 2.0):
            segs.append((hw, y, 270.0, 4.0, 0.0))
        if not (-2.0 < y < 14.0):
            segs.append((-hw, y, 90.0, 4.0, 0.0))
        y += 4.0
    return segs


def perimeter_walls(L: Lay, rng: random.Random) -> list[Item]:
    out: list[Item] = []
    run = ""
    for x, y, rot, _, _ in _edge_segments():
        r = rng.random()
        if r < 0.24:
            run = ""
            continue
        name = "wall_intact" if r < 0.5 else "wall_broken"
        if name == run and rng.random() < 0.5:
            name = "wall_broken" if name == "wall_intact" else "wall_intact"
        run = name
        jitter = rng.uniform(-0.25, 0.25)
        it = Item(
            name,
            x + (jitter if rot in (180.0,) else 0.0),
            y + (0.0 if rot == 180.0 else jitter),
            rot,
        )
        got = _fit(L, it, -0.35)
        if got is not None:
            out.append(got)
    return out


def tower_hill(L: Lay, base_h: float, u_off: float, y: float, rx: float) -> tuple[Item, Item]:
    tower = Item("watch_tower_ruin", rx + u_off, y, -90.0)
    z = round(base_h + 2.0, 2)
    L.pads.append(Pad(tower.x, tower.y, 8.0, 8.0, 0.0, z, blend=3.0))
    sx, sy = tower.at(SIZES["watch_tower_ruin"][1] / 2 + 3.8, 0.0)
    stairs = Item("stairs_grand", sx, sy, face_rot(*tower.front), z=round(z - 2.0, 2))
    return L.add(tower), L.add(stairs)
