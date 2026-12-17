import math
import random

from your_package.bl.cove_place import Layout
from your_package.bl.cove_terrain import BAY, BAY_R, BEACH_W, WATER_Z
from your_package.bl.cove_types import SIZES, Item, face_rot
from your_package.bl.cove_village import CORRIDOR_Y

SLOTS: dict[str, tuple[tuple[str, float, float], ...]] = {
    "tavern": (
        ("barrel", -0.40, 1.1),
        ("barrel", -0.30, 1.8),
        ("crate", 0.38, 1.2),
        ("lantern_post", 0.52, 1.0),
        ("signpost", -0.58, 2.4),
        ("chest", 0.2, 2.2),
    ),
    "warehouse": (
        ("cargo_pile", -0.30, 2.4),
        ("crate", 0.05, 1.3),
        ("crate", 0.14, 1.4),
        ("barrel", 0.38, 1.3),
        ("cargo_pile", 0.44, 2.8),
    ),
    "smithy": (("anchor", -0.3, 1.8), ("barrel", 0.2, 1.3), ("chest", 0.42, 1.8)),
    "hut_a": (("barrel", 0.62, 1.0), ("rope_coil", -0.6, 1.3)),
    "hut_b": (("crate", 0.72, 1.0), ("barrel", -0.72, 1.2)),
}
PROP_R = {"lantern_post": 0.5, "signpost": 0.6, "cargo_pile": 1.3, "anchor": 0.8}


def _radius(name: str) -> float:
    return PROP_R.get(name, max(SIZES[name][:2]) / 2)


def _put(L: Layout, name: str, x: float, y: float, rot: float, dz: float = 0.0) -> Item | None:
    r = _radius(name)
    if not L.land(x, y, 0.5) or L.slope(x, y) > 0.35 or not L.clear(x, y, r):
        return None
    return L.add(Item(name, round(x, 2), round(y, 2), round(rot, 1), dz=dz), disc=r)


def dress_buildings(L: Layout, buildings: list[Item], rng: random.Random) -> None:
    for b in buildings:
        w, d, _ = SIZES[b.name]
        fx, fy = b.front
        rx, ry = b.right
        for name, t, out in SLOTS.get(b.name, ()):
            px = b.x + rx * t * w + fx * (d / 2 + out)
            py = b.y + ry * t * w + fy * (d / 2 + out)
            _put(L, name, px, py, b.rot_deg + rng.uniform(-30, 30))


def pier_landing(L: Layout, y_land: float, rng: random.Random) -> None:
    for x, y, name, rot in (
        (-5.4, y_land + 2.0, "signpost", 0.0),
        (5.4, y_land + 3.0, "rope_coil", 20.0),
        (-5.6, y_land + 7.0, "anchor", 70.0),
        (5.6, y_land + 8.5, "chest", 0.0),
    ):
        _put(L, name, x, y, rot)
    y = CORRIDOR_Y[0] + 2.0
    side = 1
    while y < CORRIDOR_Y[1] - 2.0:
        x = 3.6 * side
        item = Item("lantern_post", x, y, 0.0 if side < 0 else 180.0)
        if L.land(x, y, 0.5):
            L.add(item, disc=0.5)
        side, y = -side, y + 6.5


def beach_gear(L: Layout, rng: random.Random) -> None:
    plan = (
        ("net_rack", 0.78, (35, 48, 118, 133, 146), 8.0),
        ("fish_rack", 0.62, (42, 126, 140), 8.0),
        ("campfire", 0.52, (52, 123), 8.0),
        ("cargo_pile", 0.9, (62, 114), 6.0),
        ("crate", 0.88, (64, 66, 112), 5.0),
        ("barrel", 0.88, (63, 113, 115), 5.0),
    )
    for name, frac, phis, _ in plan:
        r = BAY_R + BEACH_W * frac
        for phi in phis:
            p = math.radians(phi + rng.uniform(-2, 2))
            x, y = BAY[0] + r * math.cos(p), BAY[1] + r * math.sin(p)
            rot = face_rot(BAY[0] - x, BAY[1] - y) + (
                90.0 if name in ("net_rack", "fish_rack") else 0
            )
            if name in ("net_rack", "fish_rack"):
                rot = face_rot(BAY[0] - x, BAY[1] - y)
            _put(L, name, x, y, rot + rng.uniform(-8, 8))


def pier_flags(L: Layout, y_end: float) -> None:
    L.add(Item("flag_pole", -1.7, y_end + 0.5, 0.0, z=WATER_Z), disc=0.5)
