import random

from your_package.bl.footprint import Box
from your_package.bl.height_pads import Pad
from your_package.bl.jungr_layout import Lay
from your_package.bl.jungr_terrain import (
    FALLS_Y,
    HALF,
    bank_z,
    river_dx,
    river_x,
    water_half,
    water_z,
)
from your_package.bl.jungr_types import SIZES, Item, axis_rot

STONE_Y = -4.0
ROPE_Y = FALLS_Y - 24.0
LEDGE_Y = FALLS_Y - 0.5
TREASURY_U = 35.0
TREASURY_Y = -24.0


def _across(y: float) -> float:
    return axis_rot(1.0, -river_dx(y))


def bridges(L: Lay) -> tuple[Item, Item]:
    s = Item(
        "bridge_stone",
        river_x(STONE_Y),
        STONE_Y,
        _across(STONE_Y),
        z=round(bank_z(STONE_Y) - 1.65, 2),
    )
    r = Item(
        "bridge_rope", river_x(ROPE_Y), ROPE_Y, _across(ROPE_Y), z=round(bank_z(ROPE_Y) - 0.06, 2)
    )
    L.items.extend([s, r])
    L.no_go.extend([Box(s.x, s.y, s.rot_deg, 10.0, 6.0), Box(r.x, r.y, r.rot_deg, 12.0, 4.0)])
    return s, r


def ledge(L: Lay) -> Item:
    y = LEDGE_Y
    z = water_z(FALLS_Y + 2.0) - SIZES["ledge_falls"][2] + 0.1
    it = Item("ledge_falls", river_x(y), y, 0.0, z=round(z, 2))
    L.add(it)
    h = SIZES["ledge_falls"][2]
    for k in (1, 2):
        sign = 1 if k == 1 else -1
        low = Item(
            "ledge_falls", river_x(y), y - 0.3 * k, 4.0 * sign, z=round(z - (h - 0.1) * k, 2)
        )
        L.items.append(low)
    pool = water_z(FALLS_Y - 6.0) - 0.5
    for name, dx, dy, rot in (
        ("rock_moss_m", -4.6, -2.2, 20.0),
        ("rock_moss_m", 4.4, -2.0, 140.0),
        ("rock_moss_m", -6.4, -4.4, 80.0),
        ("rock_moss_s", 2.9, -3.8, 10.0),
        ("rock_moss_s", -2.6, -4.2, 200.0),
        ("rock_moss_m", 6.5, -3.4, 300.0),
    ):
        L.items.append(
            Item(name, round(river_x(y) + dx, 2), round(y + dy, 2), rot, z=round(pool, 2))
        )
    return it


def cliff_wall(L: Lay, rng: random.Random) -> int:
    n, x, last = 0, -118.0, ""
    while x < HALF - 12.0:
        name = "cliff_moss_b" if last == "cliff_moss_a" else "cliff_moss_a"
        w = SIZES[name][0]
        x += w * 0.7 if last else 0.0
        last = name
        y = FALLS_Y + rng.uniform(-0.8, 1.6)
        if abs(x - river_x(y)) < 3.9 + w / 2 - 0.6:
            continue
        it = Item(name, round(x, 2), round(y, 2), rng.uniform(-9, 9))
        z = min(L.h(x + dx, FALLS_Y - 2.6) for dx in (-w / 2, 0.0, w / 2)) - 0.8
        L.add(Item(name, it.x, it.y, it.rot_deg, z=round(z, 2)))
        n += 1
    return n


def treasury(L: Lay, rng: random.Random) -> list[Item]:
    y = TREASURY_Y
    x = river_x(y) + TREASURY_U
    w, d, _ = SIZES["treasury_entrance"]
    front_z = L.h(x - d / 2 - 1.0, y)
    L.pads.append(Pad(x + 1.5, y, w + 3.0, d + 5.0, -90.0, round(front_z, 2), blend=4.0, cut=True))
    it = Item("treasury_entrance", round(x, 2), y, -90.0, z=round(front_z, 2))
    out = [L.add(it)]
    for k, dy in enumerate((-5.6, 0.0, 5.6)):
        name = "cliff_moss_b" if k % 2 == 0 else "cliff_moss_a"
        out.append(
            L.add(
                Item(
                    name,
                    round(x + 5.2, 2),
                    y + dy,
                    -90.0 + rng.uniform(-6, 6),
                    z=round(front_z - 0.9, 2),
                )
            )
        )
    for dy in (-(w / 2 + 3.2), w / 2 + 3.2):
        out.append(
            L.add(
                Item(
                    "cliff_moss_a",
                    round(x + 1.5, 2),
                    y + dy,
                    -90.0 + rng.uniform(-10, 10),
                    z=round(front_z - 1.0, 2),
                )
            )
        )
    return out


def river_life(L: Lay, rng: random.Random) -> int:
    n = 0
    ys = [y for y in range(-135, 88, 3) if abs(y - STONE_Y) > 7 and abs(y - ROPE_Y) > 8]
    rng.shuffle(ys)
    for y in ys[:42]:
        side = rng.choice((-1, 1))
        off = water_half(y) + rng.uniform(0.2, 1.2)
        x = river_x(y) + side * off
        L.items.append(
            Item("reeds", round(x, 2), y + rng.uniform(-1, 1), rng.uniform(0, 360), dz=-0.15)
        )
        n += 1
    pads = [y for y in range(-130, 84, 5) if abs(y - STONE_Y) > 8 and abs(y - ROPE_Y) > 8]
    rng.shuffle(pads)
    for y in pads[:24]:
        x = river_x(y) + rng.uniform(-1.2, 1.2)
        L.items.append(
            Item("lily_pad", round(x, 2), y, rng.uniform(0, 360), z=round(water_z(y) - 0.02, 2))
        )
        n += 1
    for y in rng.sample(range(-130, 84, 4), 14):
        if abs(y - STONE_Y) < 9 or abs(y - ROPE_Y) < 9:
            continue
        name = rng.choice(("rock_moss_s", "rock_moss_m", "rock_moss_m"))
        x = river_x(y) + rng.uniform(-1.4, 1.4)
        L.items.append(
            Item(name, round(x, 2), y, rng.uniform(0, 360), z=round(water_z(y) - 0.5, 2))
        )
        n += 1
    cy = -84.0
    cx = river_x(cy) - water_half(cy) + 0.9
    L.items.append(
        Item("canoe", round(cx, 2), cy, _across(cy) + 90.0 + 8.0, z=round(water_z(cy) - 0.12, 2))
    )
    L.items.append(
        Item(
            "canoe", round(river_x(-40.0) + 1.0, 2), -40.0, 84.0, z=round(water_z(-40.0) - 0.12, 2)
        )
    )
    return n + 2
