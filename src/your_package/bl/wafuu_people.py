import random

from your_package.bl.footprint import distance
from your_package.bl.person import Person, make
from your_package.bl.wafuu_types import Item

R = 0.45


def plan_people(seed: int, items: list[Item]) -> list[Person]:
    rng = random.Random(seed + 5)
    solids = [i.box for i in items if i.name not in ("ishidatami", "taikobashi", "ishidan")]
    people: list[Person] = []

    def add(x: float, y: float, face: float, pose: str, z_off: float = 0.0) -> None:
        if pose != "sit" and any(distance(x, y, b) < R for b in solids):
            return
        if any((p.x - x) ** 2 + (p.y - y) ** 2 < 0.7**2 for p in people):
            return
        people.append(make(rng, x, y, face, pose, z_off))

    for s in (it for it in items if it.name == "yatai"):
        fx = 90.0 if s.y > 0 else -90.0
        back = 1.8 if s.y > 0 else -1.8
        if abs(s.x - 2.0) < 0.1:
            add(s.x - 1.3, s.y - back, -20.0, "chat")
            add(s.x + 0.7, s.y - back, 200.0, "stand")
        else:
            add(s.x - 0.7, s.y - back, fx, "stand")
    chaya = next(i for i in items if i.name == "chaya" and i.y > 0)
    for dx in (-0.45, 0.45):
        add(chaya.x - 1.5 + dx, chaya.y - 3.55 + 0.1, -90.0, "sit", 0.05)
    add(-31.0, -3.5, 10.0, "chat")
    add(-29.9, -3.3, 190.0, "chat")
    add(-14.0, 1.7, 5.0, "carry")
    add(40.0, 2.2, 180.0, "walk_b")
    add(67.0, -2.4, 0.0, "stand")
    add(67.0, 2.4, 0.0, "idle")
    add(54.0, -7.1, -90.0, "hold")
    add(63.0, -2.0, 180.0, "walk_b")
    return people
