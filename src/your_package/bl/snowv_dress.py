import math
import random

from your_package.bl.layout_core import Layout
from your_package.bl.snowv_terrain import river_x, spine, spine_normal
from your_package.bl.snowv_types import SIZES, Item, axis_rot, face_rot

Lay = Layout[Item]
Pt = tuple[float, float]


def put(
    L: Lay, name: str, p: Pt, rot: float, slope: float = 0.4, sink: float = 0.0, extra: float = 0.0
) -> Item | None:
    r = max(SIZES[name][:2]) / 2 * 0.75 + extra
    if L.slope(*p) > slope or not L.clear(p[0], p[1], r):
        return None
    return L.add(Item(name, round(p[0], 2), round(p[1], 2), round(rot, 1), dz=sink), disc=r)


def dress_house(L: Lay, rng: random.Random, it: Item) -> None:
    w, d, _ = SIZES[it.name]
    s = rng.choice((-1, 1))
    if it.name != "barn" and rng.random() < 0.6:
        put(L, "lantern_post", it.at(d / 2 + 1.4, s * (w / 2 - 0.9)), it.rot_deg)
    if rng.random() < 0.75:
        put(L, "woodpile", it.at(d * 0.1, -s * (w / 2 + 1.4)), it.rot_deg + 90 + rng.uniform(-8, 8))
    if it.name in ("cabin_small", "cabin_two", "cabin_l") and rng.random() < 0.55:
        put(L, "mailbox", it.at(d / 2 + 4.2, s * 2.6), it.rot_deg + 180)
    if rng.random() < 0.6:
        put(L, "snow_pile", it.at(-d / 2 - 1.2, s * (w / 2 - 1.0)), rng.uniform(0, 360))
    if it.name in ("inn", "barn", "workshop"):
        put(L, "barrel", it.at(d / 2 + 1.3, s * (w / 2 - 1.6)), rng.uniform(0, 360))
        put(L, "crate", it.at(d / 2 + 1.3, s * (w / 2 - 3.0)), it.rot_deg + rng.uniform(-12, 12))
        put(L, "barrel", it.at(d / 2 + 1.4, s * (w / 2 - 0.6)), rng.uniform(0, 360))
    if it.name in ("inn", "cabin_two") or rng.random() < 0.15:
        put(L, "ski_rack", it.at(d / 2 + 1.1, -s * (w / 2 - 0.9)), it.rot_deg)
    if rng.random() < 0.18:
        put(L, "snowman", it.at(d / 2 + 3.4, -s * 3.6), it.rot_deg + rng.uniform(-30, 30))
    if rng.random() < 0.3:
        put(L, "axe_stump", it.at(d / 2 + 1.4, -s * 2.4), rng.uniform(0, 360))


def woodsheds(L: Lay, rng: random.Random, houses: list[Item], count: int = 2) -> list[Item]:
    out: list[Item] = []
    cabins = [h for h in houses if h.name.startswith("cabin")]
    rng.shuffle(cabins)
    for c in cabins:
        if len(out) >= count:
            break
        d = SIZES[c.name][1]
        for k in range(3):
            x, y = c.at(-(d / 2 + 5.4 + k), rng.uniform(-1.5, 1.5))
            it = Item(
                "woodshed", round(x, 2), round(y, 2), round(c.rot_deg + rng.uniform(-6, 6), 1)
            )
            if L.free(it.box, 1.2) and L.max_slope(it) < 0.4:
                L.add(it, L.footprint_pad(it, 1.0, 1.5))
                out.append(it)
                put(L, "axe_stump", it.at(SIZES["woodshed"][1] / 2 + 1.4, 1.5), 0.0)
                put(L, "woodpile", it.at(SIZES["woodshed"][1] / 2 + 1.0, -2.8), it.rot_deg + 90)
                break
    return out


def plaza_dress(L: Lay, rng: random.Random, c: Pt) -> None:
    for ox, oy in ((0, 3.6), (3.6, 0), (0, -3.6), (-3.6, 0)):
        p = (c[0] + ox, c[1] + oy)
        put(L, "bench", p, face_rot(c[0] - p[0], c[1] - p[1]) + rng.uniform(-6, 6))
    for ox, oy in ((-6.2, -6.2), (6.2, -6.2), (-6.2, 6.2), (6.2, 6.2)):
        put(L, "lantern_post", (c[0] + ox, c[1] + oy), rng.choice((0.0, 90.0, 180.0, 270.0)))
    put(L, "flag_pole", (c[0] - 6.4, c[1] + 0.5), 0.0)
    put(L, "snowman", (c[0] + 4.6, c[1] - 4.8), face_rot(-1.0, 1.0))
    put(L, "waypost", (c[0] - 5.4, c[1] - 5.6), 40.0)
    put(L, "snow_pile", (c[0] + 5.8, c[1] + 4.6), rng.uniform(0, 360))
    put(L, "crate", (c[0] - 3.2, c[1] + 5.9), rng.uniform(0, 360))
    put(L, "barrel", (c[0] - 4.3, c[1] + 6.2), 0.0)


def vehicles(L: Lay, rng: random.Random, houses: list[Item]) -> None:
    for name, kinds in (
        ("sleigh_horse", ("barn", "inn")),
        ("sled_cargo", ("workshop", "barn", "inn", "cabin_l")),
    ):
        done = False
        for h in houses:
            if h.name not in kinds or done:
                continue
            d = SIZES[h.name][1]
            for k in range(4):
                s = rng.choice((-1, 1))
                p = h.at(d / 2 + 3.6 + 1.3 * k, s * (3.5 + k))
                done = put(L, name, p, h.rot_deg + rng.uniform(-25, 25)) is not None
                if done:
                    break


def road_lights(L: Lay, rng: random.Random) -> None:
    y = -88.0
    while y < 90.0:
        y += rng.uniform(17.0, 27.0)
        side = rng.choice((-1, 1))
        sx, sy = spine(y)
        nx, ny = spine_normal(y)
        p = (sx + nx * side * 2.7, sy + ny * side * 2.7)
        put(L, "lantern_post", p, axis_rot(-nx * side, -ny * side))
        if rng.random() < 0.3:
            put(
                L,
                "bench",
                (sx - nx * side * 2.9, sy - ny * side * 2.9),
                face_rot(nx * side, ny * side),
            )


def roadside(L: Lay, rng: random.Random) -> None:
    y = -90.0
    while y < 92.0:
        y += rng.uniform(4.0, 9.0)
        side = rng.choice((-1, 1))
        sx, sy = spine(y)
        nx, ny = spine_normal(y)
        off = side * rng.uniform(3.0, 5.2)
        p = (sx + nx * off, sy + ny * off)
        name = rng.choice(
            (
                "snow_shrub",
                "snow_shrub",
                "snow_pile",
                "rock_small",
                "woodpile",
                "barrel",
                "pine_small",
            )
        )
        put(L, name, p, rng.uniform(0, 360))


def wayposts(L: Lay, rng: random.Random, bridge_ys: list[float]) -> None:
    for y in bridge_ys:
        sx, sy = spine(y)
        nx, ny = spine_normal(y)
        put(L, "waypost", (sx + nx * 3.4, sy + ny * 3.4), rng.uniform(0, 360))
    sx, sy = spine(-84.0)
    put(L, "waypost", (sx + 3.4, sy), 30.0)


def sign_gate(L: Lay) -> None:
    sx, sy = spine(-93.0)
    nx, ny = spine_normal(-93.0)
    it = Item("sign_gate", round(sx, 2), round(sy, 2), round(axis_rot(nx, ny), 1))
    if L.free(it.box, 0.5):
        L.add(it, L.footprint_pad(it, 1.0, 2.0))


def fence_run(L: Lay, name: str, a: Pt, b: Pt) -> int:
    step = 3.0 if name == "fence" else 4.0
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = max(1, int(math.hypot(dx, dy) / step))
    rot = axis_rot(dx, dy)
    ok = 0
    for k in range(n):
        t = (k + 0.5) * step / math.hypot(dx, dy)
        x, y = a[0] + dx * t, a[1] + dy * t
        if L.clear(x, y, 0.45) and L.slope(x, y) < 0.5:
            L.add(Item(name, round(x, 2), round(y, 2), round(rot, 1)))
            ok += 1
    return ok


def fences(L: Lay, rng: random.Random, houses: list[Item]) -> None:
    for h in houses:
        if not h.name.startswith("cabin") or rng.random() > 0.8:
            continue
        w, d, _ = SIZES[h.name]
        f = d / 2 + 2.2
        fence_run(L, "fence", h.at(f, -w / 2 - 1.5), h.at(f, -1.8))
        fence_run(L, "fence", h.at(f, 1.8), h.at(f, w / 2 + 1.5))


def chapel_walls(L: Lay, chapel: Item) -> None:
    w, d, _ = SIZES["chapel"]
    for s in (-1, 1):
        fence_run(
            L,
            "stone_wall",
            chapel.at(-d / 2 + 1.0, s * (w / 2 + 2.6)),
            chapel.at(d / 2 - 0.5, s * (w / 2 + 2.6)),
        )


def west_bank_wall(L: Lay, y0: float, y1: float) -> None:
    fence_run(L, "stone_wall", (river_x(y0) - 12.0, y0), (river_x(y1) - 12.0, y1))
