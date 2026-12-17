import math
import random

from your_package.bl.footprint import Box
from your_package.bl.height_pads import Pad
from your_package.bl.jungr_layout import Lay
from your_package.bl.jungr_types import Item, face_rot

CAMP = (26.0, -80.0)
CAMP_R = 12.0


def _toward(x: float, y: float, tx: float, ty: float) -> float:
    return face_rot(tx - x, ty - y)


def camp(L: Lay, rng: random.Random) -> list[Item]:
    cx, cy = CAMP
    z = sum(L.h(cx + dx, cy + dy) for dx in (-9, 0, 9) for dy in (-9, 0, 9)) / 9
    L.pads.append(Pad(cx, cy, 24.0, 24.0, 0.0, round(z, 2), blend=5.0))
    out: list[Item] = []
    fire = Item("campfire", cx, cy, rng.uniform(0, 360))
    L.items.append(fire)
    out.append(fire)
    angles = [rng.uniform(95, 125), rng.uniform(190, 215), rng.uniform(250, 280)]
    for a in angles:
        r = rng.uniform(7.0, 8.0)
        x, y = cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))
        tent = Item(
            "tent_camp", round(x, 2), round(y, 2), _toward(x, y, cx, cy) + rng.uniform(-12, 12)
        )
        if L.free(tent.box, 0.4):
            out.append(L.add(tent))
    lx, ly = cx - 3.0, cy + 9.5
    look = Item("lookout_wood", lx, ly, _toward(lx, ly, cx, cy))
    for _ in range(12):
        if L.free(look.box, 0.2):
            out.append(L.add(look))
            break
        lx, ly = lx + rng.uniform(-2, 2), ly + rng.uniform(0, 2)
        look = Item("lookout_wood", round(lx, 2), round(ly, 2), _toward(lx, ly, cx, cy))
    sign = Item("signpost", cx - 6.5, cy + 10.5, -20.0)
    L.items.append(sign)
    out.append(sign)
    mx, my = cx + 4.2, cy - 3.0
    table = Item("map_table", mx, my, _toward(mx, my, cx, cy) + 15.0)
    out.append(L.add(table))
    ring = (
        ("crate", 3.6, 40.0),
        ("crate", 3.9, 68.0),
        ("barrel", 4.3, 22.0),
        ("barrel", 4.6, 2.0),
        ("pack_pile", 4.0, 150.0),
        ("pack_pile", 3.8, 200.0),
        ("lantern", 2.6, 100.0),
        ("torch_stand", 5.4, 300.0),
        ("torch_stand", 5.6, 62.0),
        ("crate", 5.0, 335.0),
    )
    for name, r, a in ring:
        a += rng.uniform(-6, 6)
        x, y = cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))
        if all(math.hypot(o.x - x, o.y - y) > 1.1 for o in out):
            it = Item(name, round(x, 2), round(y, 2), rng.uniform(0, 360))
            L.items.append(it)
            out.append(it)
    L.no_go.append(Box(cx, cy, 0.0, 2 * CAMP_R + 3.0, 2 * CAMP_R + 3.0))
    return out
