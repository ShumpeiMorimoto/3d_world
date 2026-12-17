import random

from your_package.bl import neocity_layout as lay
from your_package.bl.footprint import distance
from your_package.bl.neocity_rows import STREET_ROWS, Row, frontage_slots
from your_package.bl.neocity_types import BUILDINGS, Item
from your_package.bl.person import Person, make

R = 0.55
SPACING = 11.0
TARGET = 16
INSET = 1.0
POSES = ("stand", "idle", "carry", "hold", "stand", "idle", "walk_a")
SIT_Z = 0.2


def _free(x: float, y: float, items: list[Item], people: list[Person], gap: float) -> bool:
    if any(distance(x, y, i.box) < R for i in items):
        return False
    return all((p.x - x) ** 2 + (p.y - y) ** 2 >= gap**2 for p in people)


def _backed(x: float, y: float, row: Row, buildings: list[Item]) -> bool:
    px, py = (x, y + row.inward * 2.0) if row.axis == "x" else (x + row.inward * 2.0, y)
    return any(distance(px, py, b.box) < 0.0 for b in buildings)


def _sitters(rng: random.Random, items: list[Item]) -> list[Person]:
    benches = [i for i in items if i.row == "plaza_bench"]
    return [make(rng, b.x, b.y, b.rot_deg - 90.0, "sit", SIT_Z) for b in benches[1:6:3]]


def plan_people(seed: int, items: list[Item]) -> list[Person]:
    rng = random.Random(seed + 5)
    solid = items
    buildings = [i for i in items if i.name in BUILDINGS]
    people = _sitters(rng, items)
    slots: list[tuple[float, float, Row]] = []
    for row in STREET_ROWS:
        slots += [(x, y, row) for x, y in frontage_slots(row, 3.0, INSET)]
    rng.shuffle(slots)
    pairs = 0
    for x, y, row in slots:
        if len(people) >= TARGET:
            break
        if lay.zone(x, y) not in ("walk", "plaza") or not _backed(x, y, row, buildings):
            continue
        if not _free(x, y, solid, people, SPACING):
            continue
        face = row.rot - 90.0
        if pairs < 2 and row.axis == "x":
            dx = 1.6
            if _free(x + dx, y, solid, people, 0.0):
                people.append(make(rng, x, y, 0.0, "chat"))
                people.append(make(rng, x + dx, y, 180.0, "chat"))
                pairs += 1
                continue
        people.append(make(rng, x, y, face + rng.uniform(-25, 25), rng.choice(POSES)))
    return people
