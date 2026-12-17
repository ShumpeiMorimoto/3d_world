import math
import random
from collections.abc import Sequence

from .footprint import Box, distance
from .person import RADIUS, Person, make
from .settlement_layout import Placed, PlacedProp, Plan


class _Space:
    def __init__(self, boxes: Sequence[Box], items: Sequence[PlacedProp], plan: Plan) -> None:
        self.boxes = list(boxes)
        self.items = items
        self.plan = plan
        self.people: list[Person] = []

    def free(self, x: float, y: float, gap: float) -> bool:
        half, ph = self.plan.street_half - 0.8, self.plan.plaza_half - 0.5
        in_street = abs(y) <= half and abs(x) <= self.plan.street_len - 2.0
        if not (in_street or (abs(x) <= ph and abs(y) <= ph)):
            return False
        if any(distance(x, y, b) < 0.8 for b in self.boxes):
            return False
        if any(math.hypot(p.x - x, p.y - y) < p.radius + RADIUS for p in self.items):
            return False
        return all(math.hypot(q.x - x, q.y - y) >= gap for q in self.people)

    def add(self, persons: list[Person], gap: float = 1.1) -> bool:
        spots = [(p.x, p.y) for p in persons]
        for i, (x, y) in enumerate(spots):
            others = spots[:i]
            if not self.free(x, y, gap) or any(
                math.hypot(x - ox, y - oy) < 0.7 for ox, oy in others
            ):
                return False
        self.people.extend(persons)
        return True


def _stalls(rng: random.Random, sp: _Space, stalls: Sequence[tuple[float, float, float]]) -> None:
    for i, (x, y, face) in enumerate(stalls):
        fx, fy = math.cos(math.radians(face)), math.sin(math.radians(face))
        side = rng.uniform(-0.6, 0.6)
        px, py = x + fx * 2.6 - fy * side, y + fy * 2.6 + fx * side
        people = [make(rng, px, py, face + 180.0, rng.choice(("hold", "stand")))]
        if i == 0:
            people.append(make(rng, px + fy * 1.4, py - fx * 1.4, face + 195.0, "chat"))
        sp.add(people)


def _well(rng: random.Random, sp: _Space, wx: float, wy: float) -> None:
    for a, pose in ((200.0, "carry"), (320.0, "stand"), (95.0, "hold")):
        x, y = wx + 2.5 * math.cos(math.radians(a)), wy + 2.5 * math.sin(math.radians(a))
        if sp.add([make(rng, x, y, a + 180.0, pose)]):
            return


def _doorsteps(rng: random.Random, sp: _Space, placed: Sequence[Placed]) -> None:
    order = [p for p in placed if abs(p.box.x) < 55.0]
    rng.shuffle(order)
    made = 0
    for b in order:
        if made >= 3:
            break
        fx, fy = math.cos(math.radians(b.face_deg)), math.sin(math.radians(b.face_deg))
        tx, ty = -fy, fx
        dist = b.box.d / 2 + rng.uniform(1.6, 2.3)
        lat = rng.choice((-1.0, 1.0)) * rng.uniform(1.4, 2.4)
        x, y = b.box.x + fx * dist + tx * lat, b.box.y + fy * dist + ty * lat
        face = b.face_deg + 180.0 + rng.uniform(-30.0, 30.0)
        if sp.add([make(rng, x, y, face, rng.choice(("stand", "idle", "hold")))], 2.0):
            made += 1


def _walkers(rng: random.Random, sp: _Space) -> None:
    made = 0
    for _ in range(60):
        if made >= 2:
            break
        x, y = rng.uniform(-50.0, 50.0), rng.uniform(-1.8, 1.8)
        if abs(x) < 16.0:
            continue
        heading = 0.0 if y < 0 else 180.0
        if sp.add([make(rng, x, y, heading, rng.choice(("walk_a", "walk_b")))], 6.0):
            made += 1


def _sitters(rng: random.Random, sp: _Space, placed: Sequence[Placed]) -> None:
    order = [p for p in placed if abs(p.box.x) < 40.0]
    rng.shuffle(order)
    made = 0
    for b in order:
        if made >= 1:
            break
        fx, fy = math.cos(math.radians(b.face_deg)), math.sin(math.radians(b.face_deg))
        dist = b.box.d / 2 + 1.1
        x, y = b.box.x + fx * dist - fy * b.box.w * 0.3, b.box.y + fy * dist + fx * b.box.w * 0.3
        if sp.add([make(rng, x, y, b.face_deg + rng.uniform(-20.0, 20.0), "sit")], 2.5):
            made += 1


def plan_desert_people(
    seed: int,
    placed: Sequence[Placed],
    boxes: Sequence[Box],
    items: Sequence[PlacedProp],
    plan: Plan,
    stalls: Sequence[tuple[float, float, float]],
    well: tuple[float, float],
) -> list[Person]:
    rng = random.Random(seed + 404)
    sp = _Space(boxes, items, plan)
    _stalls(rng, sp, stalls)
    _well(rng, sp, *well)
    _doorsteps(rng, sp, placed)
    _walkers(rng, sp)
    _sitters(rng, sp, placed)
    return sp.people
