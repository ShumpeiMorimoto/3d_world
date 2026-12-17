import math
import random

from .footprint import distance
from .frontage_layout import Lot
from .parked_cars import Car
from .person import RADIUS as PERSON_R
from .person import Person, facing_pair, make
from .street_furniture import RADIUS as PROP_R
from .street_furniture import Prop
from .town_grid import ROAD_HALF, V_STREETS, WALK, on_road

SEAT_Z = 0.75
CROSS_X = (-44.0, -28.0, 28.0, 44.0)
EXTENT_X = 62.0
EXTENT_Y = 32.0


class _Space:
    def __init__(self, lots: list[Lot], props: list[Prop], cars: list[Car]) -> None:
        self.boxes = [lot.box for lot in lots] + [c.box for c in cars]
        self.props = props
        self.people: list[Person] = []

    def free(self, x: float, y: float, gap: float = 1.1) -> bool:
        if abs(x) > EXTENT_X or abs(y) > EXTENT_Y:
            return False
        if not on_road(x, y, WALK - 0.5) or on_road(x, y, 0.7):
            return False
        if any(distance(x, y, b) < 0.9 for b in self.boxes):
            return False
        if any(
            math.hypot(p.x - x, p.y - y) < PROP_R[p.kind] * p.scale + PERSON_R for p in self.props
        ):
            return False
        return all(math.hypot(q.x - x, q.y - y) >= gap for q in self.people)

    def add(self, persons: list[Person], gap: float = 1.1) -> bool:
        placed: list[Person] = []
        for p in persons:
            self.people.extend(placed)
            ok = self.free(p.x, p.y, gap if not placed else 0.0)
            del self.people[len(self.people) - len(placed) :]
            if not ok:
                return False
            placed.append(p)
        self.people.extend(placed)
        return True


def _crossings(rng: random.Random, sp: _Space) -> None:
    spots = []
    for cx in CROSS_X:
        for side in (1, -1):
            spots.append((cx, side * (ROAD_HALF + 0.9), -90.0 * side))
    for vx in V_STREETS:
        for side in (1, -1):
            for sy in (8.0, -8.0):
                spots.append((vx + side * (ROAD_HALF + 0.9), sy, 180.0 if side > 0 else 0.0))
    rng.shuffle(spots)
    pairs = singles = 0
    for x, y, face in spots:
        jx = rng.uniform(-1.2, 1.2)
        axis = face + 90.0
        if pairs < 2 and sp.add(facing_pair(rng, x + jx, y, axis, 1.6, ("stand", "chat")), 0.0):
            pairs += 1
        elif singles < 2 and sp.add([make(rng, x + jx, y, face, "stand")]):
            singles += 1


def _shoppers(rng: random.Random, sp: _Space, lots: list[Lot]) -> None:
    order = [lot for lot in lots if abs(lot.box.x) < 60 and abs(lot.box.y) < 40]
    rng.shuffle(order)
    count = 0
    for lot in order:
        if count >= 5:
            break
        fx, fy = math.cos(math.radians(lot.face_deg)), math.sin(math.radians(lot.face_deg))
        tx, ty = -fy, fx
        along = rng.uniform(-lot.box.w * 0.35, lot.box.w * 0.35)
        dist = lot.box.d / 2 + rng.uniform(1.9, 2.5)
        x = lot.box.x + fx * dist + tx * along
        y = lot.box.y + fy * dist + ty * along
        if count % 3 == 2:
            people = facing_pair(rng, x, y, lot.face_deg + 90.0, 1.6, ("chat", "stand"))
        else:
            face = lot.face_deg + 180.0 + rng.uniform(-25, 25)
            people = [make(rng, x, y, face, rng.choice(("stand", "idle", "hold")))]
        if sp.add(people):
            count += len(people)


def _walkers(rng: random.Random, sp: _Space) -> None:
    lanes = [(y, 0) for y in (5.6, -5.6)] + [
        (x, 1) for vx in V_STREETS for x in (vx + 5.6, vx - 5.6)
    ]
    made = 0
    for _ in range(80):
        if made >= 4:
            break
        pos, vertical = rng.choice(lanes)
        s = rng.uniform(-30.0, 30.0) if vertical else rng.uniform(-58.0, 58.0)
        x, y = (pos, s) if vertical else (s, pos)
        heading = rng.choice((0.0, 180.0)) + (90.0 if vertical else 0.0)
        if sp.add([make(rng, x, y, heading, rng.choice(("walk_a", "walk_b")))], 3.0):
            made += 1


def _seated(rng: random.Random, sp: _Space, props: list[Prop]) -> None:
    benches = [p for p in props if p.kind == "bench"]
    rng.shuffle(benches)
    made = 0
    for b in benches:
        if made >= 2:
            break
        if abs(b.x) > EXTENT_X or abs(b.y) > EXTENT_Y:
            continue
        sp.people.append(make(rng, b.x, b.y, b.face_deg, "sit", SEAT_Z))
        made += 1


def _parasols(rng: random.Random, sp: _Space, props: list[Prop]) -> None:
    for p in props[:]:
        if len(sp.people) > 15:
            return
        if p.kind != "parasol" or abs(p.x) > EXTENT_X or abs(p.y) > EXTENT_Y:
            continue
        a = rng.uniform(0.0, 360.0)
        x, y = p.x + 1.9 * math.cos(math.radians(a)), p.y + 1.9 * math.sin(math.radians(a))
        sp.add([make(rng, x, y, a + 180.0, rng.choice(("stand", "chat")))])


def plan_city_people(
    seed: int, lots: list[Lot], props: list[Prop], cars: list[Car]
) -> list[Person]:
    rng = random.Random(seed + 303)
    sp = _Space(lots, props, cars)
    _crossings(rng, sp)
    _shoppers(rng, sp, lots)
    _walkers(rng, sp)
    _parasols(rng, sp, props)
    _seated(rng, sp, props)
    return sp.people
