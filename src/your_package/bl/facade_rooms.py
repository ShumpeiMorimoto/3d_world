import random

from your_package.bl.facade_grid import floor_bounds
from your_package.bl.facade_layers import WALL_BACK
from your_package.bl.facade_materials import (
    F_COUNTER,
    F_GOODS0,
    F_LIGHT,
    F_LIGHT_SHOP,
    F_ROOM0,
    F_SHOP_WALL,
    F_WOOD,
)
from your_package.bl.facade_prims import Shell
from your_package.bl.facade_room_slabs import PARTS, slab_boxes
from your_package.bl.panel_light import CEILING, PANEL_D, PANEL_W, SHOP, PanelLamp

SLAB = 0.15
LIGHT_CHANCE = 0.5


def _ceiling_light(
    rooms: Shell,
    lamps: list[PanelLamp],
    uc: float,
    n_mid: float,
    top: float,
    mat: int = F_LIGHT,
) -> None:
    hw, hd = PANEL_W / 2, PANEL_D / 2
    rooms.box((uc - hw, uc + hw), (n_mid - hd, n_mid + hd), (top - 0.03, top), mat)
    lamps.append(PanelLamp(uc, n_mid, top - 0.03, SHOP if mat == F_LIGHT_SHOP else CEILING))


def _goods(rooms: Shell, a: float, n_back: float, h: float, rng: random.Random) -> None:
    v = 0.45
    while v + 0.3 < h:
        u = a + 0.05
        while u < a + 0.65:
            w, hh = rng.uniform(0.1, 0.2), rng.uniform(0.14, 0.28)
            rooms.box(
                (u, min(u + w, a + 0.72)),
                (n_back + 0.4, n_back + 0.4 + rng.uniform(0.1, 0.25)),
                (v, v + hh),
                F_GOODS0 + rng.randrange(3),
            )
            u += w + 0.03
        v += 0.5


def shop_interior(
    rooms: Shell, lamps: list[PanelLamp], u0: float, depth: float, rng: random.Random
) -> None:
    n_back = WALL_BACK - depth
    for i in range(3):
        a = u0 + 0.25 + i * 0.85
        h = rng.uniform(1.6, 2.4)
        rooms.box((a, a + 0.75), (n_back, n_back + 0.4), (0.02, h), F_WOOD)
        _goods(rooms, a, n_back, h, rng)
    rooms.box((u0 + 0.4, u0 + 2.3), (n_back + 1.2, n_back + 1.9), (0.02, 1.0), F_COUNTER)
    for i in range(2):
        a = u0 + 0.5 + i * 1.3
        rooms.box(
            (a, a + 0.9), (WALL_BACK - 1.0, WALL_BACK - 0.4), (0.02, rng.uniform(0.6, 0.9)), F_WOOD
        )
    for off in (0.2, 0.5, 0.8):
        _ceiling_light(
            rooms,
            lamps,
            u0 + 1.5,
            WALL_BACK - depth * off,
            floor_bounds(1)[0][1] - 0.15,
            F_LIGHT_SHOP,
        )


def furnish(
    floor: int,
    u0: float,
    depth: float,
    rng: random.Random,
    shop: bool,
    lobby: bool = False,
) -> tuple[dict[str, Shell], list[PanelLamp]]:
    f0, f1 = floor_bounds(floor + 1)[floor]
    bottom = 0.02 if floor == 0 else f0 + SLAB
    top = f1 - SLAB
    wall = F_SHOP_WALL if shop or lobby else F_ROOM0 + rng.randrange(3)
    parts = {name: Shell() for name in PARTS}
    for name, (bu, bn, bv) in slab_boxes((u0, u0 + 3.0), WALL_BACK, depth, (bottom, top)).items():
        parts[name].box(bu, bn, bv, wall)
    rooms = parts["fit"] = Shell()
    lamps: list[PanelLamp] = []
    if shop:
        shop_interior(rooms, lamps, u0, depth, rng)
    elif lobby:
        for off in (0.3, 0.7):
            _ceiling_light(
                rooms, lamps, u0 + 1.5, WALL_BACK - depth * off, top - 0.15, F_LIGHT_SHOP
            )
    elif rng.random() < LIGHT_CHANCE:
        _ceiling_light(rooms, lamps, u0 + 1.5, WALL_BACK - depth / 2, top)
    return parts, lamps
