import random

from your_package.bl.footprint import Box
from your_package.bl.jungr_layout import Lay
from your_package.bl.jungr_ruins import PYR
from your_package.bl.jungr_types import SIZES, Item

HANG = {
    "arch_corbel": ((-2.6, 0.0, 5.5), (2.6, 0.0, 5.5)),
    "gate_ruin": ((-3.2, 1.9, 7.2), (-1.0, -1.9, 7.2)),
    "temple_small": ((-4.6, -3.6, 5.6), (4.6, -3.6, 5.6)),
    "watch_tower_ruin": ((-1.4, -2.9, 11.0), (1.8, -2.9, 11.0)),
}
WALL_FACES = (
    (-12.0, 0.0, 3.0, ((-8.5, 0.0), (-5.5, 0.0), (5.5, 0.0), (8.5, 0.0))),
    (-9.5, 3.0, 3.0, ((-6.0, 0.0), (6.0, 0.0), (-1.0, 0.0))),
    (-7.0, 6.0, 3.0, ((-4.0, 0.0), (4.0, 0.0))),
)
SIDE_Y = (-6.0, 4.0, 8.0)


def pyramid_vines(L: Lay, rng: random.Random) -> None:
    px, py = PYR
    for fwd, z0, _, lats in WALL_FACES:
        half = -fwd
        for lat, _ in lats:
            L.items.append(Item("vine_wall", px + lat, py + fwd - 0.17, 0.0, z=z0))
        for sgn in (-1, 1):
            for k, dy in enumerate(SIDE_Y):
                if rng.random() < 0.35 or k > 2:
                    continue
                L.items.append(
                    Item(
                        "vine_wall", px + sgn * (half + 0.17), py + dy * half / 12, 90.0 * sgn, z=z0
                    )
                )
    for sgn in (-1, 1):
        L.items.append(Item("vine_hang", px + sgn * 4.0, py - 7.0, 0.0, z=3.0))
    L.items.append(Item("rope_ladder", px + 12.1, py - 3.0, 90.0, z=0.0))


def hang_vines(L: Lay, rng: random.Random) -> None:
    for it in list(L.items):
        for lat, fwd, face in HANG.get(it.name, ()):
            x, y = it.at(fwd, lat)
            z = None if it.z is None else round(it.z + face - 6.0, 2)
            dz = face - 6.0 if it.z is None else 0.0
            L.items.append(Item("vine_hang", round(x, 2), round(y, 2), it.rot_deg, z=z, dz=dz))
        if it.name in ("wall_intact", "wall_broken") and rng.random() < 0.6:
            d = SIZES[it.name][1]
            x, y = it.at(d / 2 + 0.17, rng.uniform(-1.0, 1.0))
            L.items.append(Item("vine_wall", round(x, 2), round(y, 2), it.rot_deg, dz=0.0))
        if it.name in ("colonnade_standing", "arch_corbel", "gate_ruin") and rng.random() < 0.5:
            d = SIZES[it.name][1]
            x, y = it.at(d / 2 + 0.17, rng.uniform(-1.8, 1.8))
            L.items.append(Item("vine_wall", round(x, 2), round(y, 2), it.rot_deg, dz=0.0))


def plaza_props(L: Lay, rng: random.Random, walls: list[Item]) -> None:
    for w in rng.sample(walls, min(7, len(walls))):
        x, y = w.at(1.6, rng.uniform(-1.5, 1.5))
        L.items.append(
            Item(
                rng.choice(("urn_whole", "urn_broken")),
                round(x, 2),
                round(y, 2),
                rng.uniform(0, 360),
            )
        )
    px, py = PYR
    for sgn in (-1, 1):
        L.items.append(Item("torch_stand", px + sgn * 5.0, py - 15.6, 0.0))
    for dx in (-1.6, 1.2):
        L.items.append(Item("urn_broken", dx + 2.0, 15.0, rng.uniform(0, 360)))
    L.items.append(Item("gold_pile", 1.4, 9.2, 0.0))


def plaza_rubble(L: Lay, rng: random.Random, plaza: Box) -> None:
    picks = ["rock_moss_s"] * 9 + ["rock_moss_m"] * 4 + ["fern_big"] * 6 + ["shrub_b"] * 4
    picks += ["log_fallen"] * 2
    for name in picks:
        for _ in range(12):
            x = plaza.x + rng.uniform(-0.46, 0.46) * plaza.w
            y = plaza.y + rng.uniform(-0.46, 0.46) * plaza.d
            it = Item(name, round(x, 2), round(y, 2), rng.uniform(0, 360))
            if L.free(it.box, 0.6):
                L.add(it)
                break
