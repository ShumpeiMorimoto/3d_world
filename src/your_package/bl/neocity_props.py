import math
import random

from your_package.bl import neocity_layout as lay
from your_package.bl.footprint import Box, distance, overlaps
from your_package.bl.neocity_rows import STREET_ROWS, Row, frontage_slots
from your_package.bl.neocity_types import BUILDINGS, Item

TRACK_PITCH = 12.0
TRACK_Z = 8.1
CURB_Y = 9.6
FRONT_PROPS = (
    "vending_machine",
    "terminal",
    "bench",
    "charging_stand",
    "planter_pot",
    "trash_bin",
    "sign_board",
    "robot",
    "bench",
    "terminal",
)
ROOFS = {
    "shop_a": (("roof_green", -2.0, 0.5), ("solar_panel", 3.8, -2.5), ("antenna", 3.8, 4.0)),
    "shop_b": (("roof_green", -1.5, 0.0), ("solar_panel", 3.2, -1.8), ("antenna", 3.2, 2.8)),
}


def track() -> list[Item]:
    n = int((lay.X_E - lay.X_W) / TRACK_PITCH)
    out = [Item("track_span", lay.X_W + TRACK_PITCH * (i + 0.5), 0.0) for i in range(n)]
    out += [Item("maglev_car", x, 0.0, 90.0, TRACK_Z) for x in (-34.0, -15.4, 80.0)]
    return out


def median() -> list[Item]:
    out: list[Item] = []
    for s in track():
        if s.name != "track_span":
            continue
        out.append(Item("street_tree", s.x + 6.0, 0.0))
        for dx in (-3.4, 3.4):
            out += [Item("hedge_trim", s.x + dx, sy * 1.7) for sy in (-1, 1)]
    return out


def _clear(box: Box, placed: list[Item], margin: float = 0.2) -> bool:
    return not any(overlaps(box, p.box, margin) for p in placed)


def _try(out: list[Item], it: Item, allowed: tuple[str, ...], blocked: list[Item]) -> bool:
    if lay.zone(it.x, it.y) not in allowed or not _clear(it.box, out + blocked):
        return False
    out.append(it)
    return True


def lamps_and_trees(blocked: list[Item]) -> list[Item]:
    out: list[Item] = []
    xs = [lay.X_W + 6.0 + 14.0 * i for i in range(int((lay.X_E - lay.X_W) / 14.0))]
    for x in xs:
        _try(out, Item("street_lamp", x, CURB_Y, -90.0), ("walk",), blocked)
        _try(out, Item("street_lamp", x + 7.0, -CURB_Y, 90.0), ("walk",), blocked)
    for cx in lay.CROSS_X:
        for k in range(5):
            for sy in (1, -1):
                y = sy * (24.0 + 8.0 * k)
                inner = lay.CROSS_HALF + 0.6
                _try(out, Item("street_lamp", cx - inner, y, 0.0), ("walk",), blocked)
                _try(out, Item("street_lamp", cx + inner, y + 4 * sy, 180.0), ("walk",), blocked)
    return out


def _backed(it: Item, row: Row, buildings: list[Item]) -> bool:
    px, py = (it.x, it.y + row.inward * 1.0) if row.axis == "x" else (it.x + row.inward * 1.0, it.y)
    return any(distance(px, py, b.box) < 0.0 for b in buildings)


def frontage(seed: int, buildings: list[Item], blocked: list[Item]) -> list[Item]:
    rng = random.Random(seed + 3)
    out: list[Item] = []
    solid = [b for b in blocked if b.name in BUILDINGS]
    for row in STREET_ROWS:
        for i, (x, y) in enumerate(frontage_slots(row, 7.5, 0.0)):
            name = FRONT_PROPS[(i + int(abs(row.line))) % len(FRONT_PROPS)]
            if rng.random() < 0.3:
                continue
            d = {"bench": 0.6, "vending_machine": 0.8, "terminal": 0.6}.get(name, 0.7)
            ox, oy = (
                (0.0, -row.inward * (0.3 + d / 2))
                if row.axis == "x"
                else (-row.inward * (0.3 + d / 2), 0.0)
            )
            it = Item(name, x + ox, y + oy, row.rot, row=row.name)
            if _backed(it, row, solid):
                _try(out, it, ("walk", "plaza"), blocked)
    return out


def plaza() -> list[Item]:
    fx, fy = lay.FOUNTAIN
    out: list[Item] = []
    for k in range(8):
        a = 22.5 + 45.0 * k
        x, y = fx + 13.5 * math.cos(math.radians(a)), fy + 13.5 * math.sin(math.radians(a))
        out.append(Item("bench", x, y, a + 180.0 + 90.0, row="plaza_bench"))
    for k in range(12):
        a = 15.0 + 30.0 * k
        x, y = fx + 19.5 * math.cos(math.radians(a)), fy + 19.5 * math.sin(math.radians(a))
        if lay.PLAZA.x0 + 2 < x < lay.PLAZA.x1 - 2 and y < lay.PLAZA.y1 - 3:
            out.append(Item("planter_pot" if k % 2 else "trash_bin", x, y, a + 270.0))
    out += [
        Item("street_tree", x, y)
        for x, y in ((-21.0, -57.0), (21.0, -57.0), (-22.0, -19.0), (22.0, -19.0))
    ]
    out += [Item("bench", x, -20.2, 0.0, row="plaza_bench") for x in (-16.0, -9.0, 9.0, 16.0)]
    out += [Item("bench", -24.0, y, 90.0, row="plaza_bench") for y in (-48.0, -37.0, -26.0)]
    out += [Item("bench", 24.0, y, -90.0, row="plaza_bench") for y in (-48.0, -37.0, -26.0)]
    out += [
        Item("street_tree", x, y)
        for x, y in ((-24.0, -43.0), (24.0, -43.0), (-24.0, -31.0), (24.0, -31.0))
    ]
    out += [Item("hedge_trim", x, -52.0, 0.0) for x in (-21.5, 21.5)]
    out += [Item("robot", -8.0, -24.0, 20.0), Item("charging_stand", 9.0, -52.5, 0.0)]
    return out


def roofs(buildings: list[Item]) -> list[Item]:
    out: list[Item] = []
    for b in buildings:
        c, s = math.cos(math.radians(b.rot_deg)), math.sin(math.radians(b.rot_deg))
        for name, lx, ly in ROOFS.get(b.name, ()):
            out.append(
                Item(name, b.x + c * lx - s * ly, b.y + s * lx + c * ly, b.rot_deg, b.height)
            )
    return out


def drones(seed: int) -> list[Item]:
    rng = random.Random(seed + 9)
    spots = [(-70, 3, 17), (-35, -6, 22), (-5, 4, 30), (12, -30, 19), (-14, -44, 24)]
    spots += [(38, 5, 26), (72, -5, 20), (90, 4, 14), (64, 30, 18), (-64, -28, 21), (6, -22, 12)]
    return [Item("drone", x, y, rng.uniform(0, 360), z) for x, y, z in spots]
