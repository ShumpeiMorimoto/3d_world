import math
import random
from dataclasses import dataclass, field

from your_package.bl.footprint import Box, distance, overlaps
from your_package.bl.person import Person
from your_package.bl.village_houses import (
    CELL,
    DEPTH,
    FRONT_X,
    HOUSE_TYPES,
    HouseType,
    door_lateral,
    footprint,
)

PLAZA_HALF = 9.0
ROAD_HALF = 2.25
ROAD_END = 58.0
FRONT_YARD = 2.0
NEIGHBOR_DIST = 15.0
HOUSE_OFFSET = ROAD_HALF + FRONT_YARD + DEPTH * CELL / 2


@dataclass(frozen=True)
class PlacedHouse:
    type: HouseType
    box: Box
    row: int

    @property
    def face_deg(self) -> float:
        return self.box.rot_deg


@dataclass(frozen=True)
class Prop:
    kind: str
    x: float
    y: float
    face_deg: float
    scale: float = 1.0


@dataclass
class Plan:
    houses: list[PlacedHouse] = field(default_factory=list)
    props: list[Prop] = field(default_factory=list)
    solids: list[Box] = field(default_factory=list)
    people: list[Person] = field(default_factory=list)
    roads: list[Box] = field(default_factory=list)
    fields: list[Box] = field(default_factory=list)


def _road_boxes() -> list[Box]:
    length = ROAD_END - PLAZA_HALF
    mid = (ROAD_END + PLAZA_HALF) / 2
    return [
        Box(mid, 0.0, 0.0, length, 2 * ROAD_HALF),
        Box(-mid, 0.0, 0.0, length, 2 * ROAD_HALF),
        Box(0.0, mid, 0.0, 2 * ROAD_HALF, length),
        Box(0.0, -(PLAZA_HALF + 20.0), 0.0, 3.0, 40.0),
    ]


def _unit(deg: float) -> tuple[float, float]:
    return math.cos(math.radians(deg)), math.sin(math.radians(deg))


def _pick_type(rng: random.Random, plan: Plan, x: float, y: float, prev: HouseType | None):
    near = {
        h.type.name for h in plan.houses if math.hypot(h.box.x - x, h.box.y - y) < NEIGHBOR_DIST
    }
    options = [t for t in HOUSE_TYPES if t.name not in near and t != prev]
    options = options or [t for t in HOUSE_TYPES if t != prev]
    return rng.choice(options)


def _free(box: Box, plan: Plan, keepouts: list[Box]) -> bool:
    if any(overlaps(box, k, 0.8) for k in keepouts):
        return False
    return not any(overlaps(box, h.box, 1.2) for h in plan.houses)


def _row(
    rng: random.Random,
    plan: Plan,
    keepouts: list[Box],
    start: tuple[float, float],
    theta: float,
    side: int,
    row: int,
):
    ux, uy = _unit(theta)
    nx, ny = -uy * side, ux * side
    face = theta - 90.0 * side
    offset = HOUSE_OFFSET
    s = PLAZA_HALF + 2.0
    prev: HouseType | None = None
    while s < ROAD_END - 8.0:
        probe = rng.choice(HOUSE_TYPES)
        w = footprint(probe)[1]
        cx = start[0] + ux * (s + w / 2) + nx * offset
        cy = start[1] + uy * (s + w / 2) + ny * offset
        t = _pick_type(rng, plan, cx, cy, prev)
        w = footprint(t)[1]
        cx = start[0] + ux * (s + w / 2) + nx * offset
        cy = start[1] + uy * (s + w / 2) + ny * offset
        box = Box(cx, cy, face, DEPTH * CELL, w)
        if _free(box, plan, keepouts):
            plan.houses.append(PlacedHouse(t, box, row))
            prev = t
        s += w + rng.uniform(1.5, 3.5)


def _plaza_fixtures(plan: Plan) -> None:
    plan.props.append(Prop("fountain", 0.0, 0.0, 0.0))
    plan.solids.append(Box(0.0, 0.0, 0.0, 3.4, 3.4))
    stalls = (
        (-6.2, 5.0, -45.0, "stall_red"),
        (6.2, 5.2, -135.0, "stall_green"),
        (-6.0, -5.2, 45.0, "stall_green"),
    )
    for x, y, face, kind in stalls:
        plan.props.append(Prop(kind, x, y, face))
        plan.solids.append(Box(x, y, face, 2.4, 2.4))
    for x, y, face in ((0.0, 3.9, -90.0), (0.0, -3.9, 90.0)):
        plan.props.append(Prop("bench", x, y, face))
        plan.solids.append(Box(x, y, face, 0.8, 2.3))
    for x, y in ((-8.0, -8.0), (8.0, 8.0), (-8.0, 8.0), (8.0, -8.0)):
        plan.props.append(Prop("lantern", x, y, 0.0))
        plan.solids.append(Box(x, y, 0.0, 0.5, 0.5))
    for x, y, kind in (
        (-7.6, 3.4, "barrel"),
        (-4.6, 6.6, "box"),
        (7.8, 3.6, "barrel"),
        (4.8, 6.9, "box"),
        (-7.6, -3.6, "barrel"),
    ):
        plan.props.append(Prop(kind, x, y, 0.0))
        plan.solids.append(Box(x, y, 0.0, 0.8, 0.8))
    plan.props.append(Prop("cart", 7.0, -4.6, 20.0))
    plan.solids.append(Box(7.0, -4.6, 20.0, 2.2, 3.2))


def _people_plaza(plan: Plan) -> None:
    plan.people += [
        Person("character-male-a", 2.6, -2.0, -115.0),
        Person("character-female-b", 1.5, -2.9, -65.0),
        Person("character-male-d", -4.8, 3.5, 135.0),
        Person("character-female-d", -7.6, 6.5, -45.0),
        Person("character-female-a", 4.8, 3.7, 45.0),
        Person("character-male-g", 7.6, 6.6, -135.0),
    ]


def _at(h: PlacedHouse, d: float, side: float) -> tuple[float, float]:
    ux, uy = _unit(h.box.rot_deg)
    return h.box.x + ux * d - uy * side, h.box.y + uy * d + ux * side


def _house_dress(rng: random.Random, plan: Plan) -> None:
    for h in plan.houses:
        lat = door_lateral(h.type)
        door_d = FRONT_X * CELL

        side = rng.choice((-1.0, 1.0))
        px, py = _at(h, door_d + 0.8, lat + side * 1.7)
        kind = rng.choice(("barrel", "box", "lantern", "pot"))
        plan.props.append(Prop(kind, px, py, h.face_deg))
        plan.solids.append(Box(px, py, 0.0, 0.7, 0.7))
        if rng.random() < 0.5:
            fx, fy = _at(h, door_d + 1.7, lat - side * 2.4)
            plan.props.append(Prop(rng.choice(("log_stack", "box", "barrel")), fx, fy, h.face_deg))
            plan.solids.append(Box(fx, fy, 0.0, 0.9, 0.9))
        if rng.random() < 0.55:
            _fence(plan, h, HOUSE_OFFSET - 3.4, lat)


def _fence(plan: Plan, h: PlacedHouse, dist: float, lat: float) -> None:
    ux, uy = _unit(h.box.rot_deg)
    vx, vy = -uy, ux
    for k in range(h.type.width):
        side = (k - h.type.width / 2 + 0.5) * CELL
        kind = "fence_gate" if abs(side - lat) < 0.1 else "fence"
        x = h.box.x + ux * dist + vx * side
        y = h.box.y + uy * dist + vy * side
        plan.props.append(Prop(kind, x, y, h.face_deg))
        if kind == "fence":
            plan.solids.append(Box(x, y, h.face_deg, 0.2, CELL))


def _people_street(rng: random.Random, plan: Plan) -> None:
    kinds = ("character-male-b", "character-female-c", "character-male-e", "character-female-e")
    targets = ((26.0, -7.0), (-25.0, -7.0), (7.0, 21.0), (-16.0, 7.0))
    for kind, (tx, ty) in zip(kinds, targets, strict=True):
        h = min(plan.houses, key=lambda q: math.hypot(q.box.x - tx, q.box.y - ty))
        spots = [
            _at(h, FRONT_X * CELL + d, door_lateral(h.type) + side * lat)
            for d in (1.9, 2.4)
            for lat in (2.6, 1.7)
            for side in (-1.0, 1.0)
        ]
        spot = next((q for q in spots if all(distance(*q, b) > 0.9 for b in plan.solids)), None)
        if spot is not None:
            plan.people.append(Person(kind, *spot, h.box.rot_deg + 180.0 + rng.uniform(-20, 20)))


def _fields(plan: Plan) -> None:
    for x, y, w, d in ((-24.0, -34.0, 20.0, 12.0), (20.0, -36.0, 16.0, 12.0)):
        plan.fields.append(Box(x, y, 0.0, w, d))


def plan_village(seed: int) -> Plan:
    rng = random.Random(seed)
    plan = Plan()
    plan.roads = _road_boxes()
    keepouts = plan.roads + [Box(0.0, 0.0, 0.0, 2 * PLAZA_HALF + 2, 2 * PLAZA_HALF + 2)]
    keepouts += [
        Box(x, y, 0.0, w + 8, d + 8) for x, y, w, d in ((-24, -34, 20, 12), (20, -36, 16, 12))
    ]
    rows = ((0.0, 1.0), (0.0, -1.0), (90.0, 1.0), (90.0, -1.0), (180.0, 1.0), (180.0, -1.0))
    for i, (theta, side) in enumerate(rows):
        _row(rng, plan, keepouts, (0.0, 0.0), theta, int(side), i)
    for x, face in ((-6.8, 90.0), (6.8, 90.0)):
        t = _pick_type(rng, plan, x, -14.6, None)
        box = Box(x, -(PLAZA_HALF + 3.0 + DEPTH * CELL / 2), face, DEPTH * CELL, footprint(t)[1])
        if _free(box, plan, keepouts[:-2]):
            plan.houses.append(PlacedHouse(t, box, 6))
    plan.solids += [h.box for h in plan.houses]
    _plaza_fixtures(plan)
    _house_dress(rng, plan)
    _fields(plan)
    _people_plaza(plan)
    _people_street(rng, plan)
    return plan
