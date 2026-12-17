import math
import random
from dataclasses import dataclass

from .footprint import distance
from .frontage_layout import Lot
from .town_grid import (
    PARK_PATH_X,
    PARK_PATH_Y,
    ROAD_HALF,
    V_STREETS,
    X_HALF,
    Y_HALF,
    blocks,
    in_block,
)

RADIUS = {
    "lamp": 0.5,
    "tree": 1.3,
    "bench": 1.3,
    "bin": 0.5,
    "hydrant": 0.4,
    "planter": 1.0,
    "parasol": 1.2,
    "signal": 0.4,
    "sign": 0.4,
    "bush": 0.9,
    "dumpster": 1.5,
}
INTERSECTION_CLEAR = 11.0


@dataclass(frozen=True)
class Prop:
    kind: str
    x: float
    y: float
    face_deg: float
    scale: float = 1.0


@dataclass(frozen=True)
class Curb:
    horizontal: bool
    pos: float
    inward: float
    lo: float
    hi: float
    crossings: tuple[float, ...]

    def point(self, s: float, off: float) -> tuple[float, float]:
        if self.horizontal:
            return s, self.pos + self.inward * off
        return self.pos + self.inward * off, s

    def road_face_deg(self) -> float:
        if self.horizontal:
            return -90.0 if self.inward > 0 else 90.0
        return 180.0 if self.inward > 0 else 0.0


def curbs() -> list[Curb]:
    out = [
        Curb(True, ROAD_HALF, 1.0, -X_HALF, X_HALF, V_STREETS),
        Curb(True, -ROAD_HALF, -1.0, -X_HALF, X_HALF, V_STREETS),
    ]
    for vx in V_STREETS:
        out.append(Curb(False, vx + ROAD_HALF, 1.0, -Y_HALF, Y_HALF, (0.0,)))
        out.append(Curb(False, vx - ROAD_HALF, -1.0, -Y_HALF, Y_HALF, (0.0,)))
    return out


@dataclass(frozen=True)
class Rule:
    kind: str
    off: float
    spacing: float
    phase: float
    scale: tuple[float, float] = (1.0, 1.0)
    jitter: float = 1.5
    skip: float = 0.0
    wobble_deg: float = 0.0


RULES = (
    Rule("lamp", 1.0, 22.0, 4.0, jitter=1.5),
    Rule("tree", 2.2, 15.0, 13.0, (0.9, 1.15), 2.0, 0.2),
    Rule("bench", 3.1, 34.0, 25.0, jitter=3.0, skip=0.4),
    Rule("bin", 1.2, 30.0, 9.0, jitter=3.0, skip=0.3),
    Rule("hydrant", 0.8, 55.0, 40.0, jitter=4.0, skip=0.4),
    Rule("planter", 3.3, 26.0, 18.0, (0.9, 1.1), 3.0, 0.3),
)


class Field:
    def __init__(self, lots: list[Lot]) -> None:
        self.boxes = [lot.box for lot in lots]
        self.props: list[Prop] = []

    def free(self, kind: str, x: float, y: float) -> bool:
        r = RADIUS[kind]
        if any(distance(x, y, b) < r + 0.5 for b in self.boxes):
            return False
        return all(math.hypot(p.x - x, p.y - y) >= r + RADIUS[p.kind] + 0.3 for p in self.props)

    def add(self, kind: str, x: float, y: float, face_deg: float, scale: float = 1.0) -> bool:
        if not self.free(kind, x, y):
            return False
        self.props.append(Prop(kind, x, y, face_deg, scale))
        return True


def _along(rng: random.Random, curb: Curb, rule: Rule, index: int) -> list[Prop]:
    flip = 0.0 if (index % 2 == 0 or rule.kind != "lamp") else rule.spacing / 2
    out: list[Prop] = []
    s = curb.lo + rule.phase + flip
    while s < curb.hi:
        pos = s + rng.uniform(-rule.jitter, rule.jitter)
        s += rule.spacing
        if any(abs(pos - c) < INTERSECTION_CLEAR for c in curb.crossings):
            continue
        if rng.random() < rule.skip:
            continue
        x, y = curb.point(pos, rule.off)
        wob = rng.uniform(-rule.wobble_deg, rule.wobble_deg)
        out.append(Prop(rule.kind, x, y, curb.road_face_deg() + wob, rng.uniform(*rule.scale)))
    return out


def _corner_signals(field: Field) -> None:
    faces = {(1, 1): 180.0, (-1, -1): 0.0, (-1, 1): -90.0, (1, -1): 90.0}
    for vx in V_STREETS:
        for (sx, sy), face in faces.items():
            field.add("signal", vx + sx * (ROAD_HALF + 0.9), sy * (ROAD_HALF + 0.9), face)
        field.add("sign", vx - (ROAD_HALF + 1.6), ROAD_HALF + 0.7, 0.0)


def _shopfront(rng: random.Random, field: Field, lots: list[Lot]) -> None:
    for lot in lots:
        b = lot.box
        if lot.spec.h > 12.0 or in_block(b.x, b.y, 2.0) is None or rng.random() < 0.5:
            continue
        fx, fy = math.cos(math.radians(lot.face_deg)), math.sin(math.radians(lot.face_deg))
        px, py = b.x + fx * (lot.spec.d / 2 + 2.0), b.y + fy * (lot.spec.d / 2 + 2.0)
        field.add("parasol", px, py, rng.uniform(0, 360))


def plan_furniture(seed: int, lots: list[Lot]) -> list[Prop]:
    rng = random.Random(seed)
    field = Field(lots)
    _corner_signals(field)
    _shopfront(rng, field, lots)
    for rule in RULES:
        for i, curb in enumerate(curbs()):
            for p in _along(rng, curb, rule, i):
                field.add(p.kind, p.x, p.y, p.face_deg, p.scale)
    return field.props


def _off_path(x: float, y: float) -> bool:
    return not (PARK_PATH_X[0] - 1.5 < x < PARK_PATH_X[1] + 1.5) and not (
        PARK_PATH_Y[0] - 1.5 < y < PARK_PATH_Y[1] + 1.5
    )


def plan_park(seed: int, field_props: list[Prop], lots: list[Lot]) -> list[Prop]:
    rng = random.Random(seed + 101)
    field = Field(lots)
    field.props = list(field_props)
    before = len(field.props)
    for x, y, face in (
        (-3.4, 14.0, 0.0),
        (3.4, 31.0, 180.0),
        (-14.0, 19.2, 90.0),
        (13.0, 26.8, -90.0),
    ):
        field.add("bench", x, y, face)
    for _ in range(500):
        x, y = rng.uniform(-26.5, 26.5), rng.uniform(10.5, 34.5)
        if not _off_path(x, y):
            continue
        kind = rng.choices(("tree", "bush"), weights=(5, 3))[0]
        field.add(kind, x, y, rng.uniform(0, 360), rng.uniform(0.9, 1.2))
    return field.props[before:]


def plan_yards(seed: int, placed: list[Prop], lots: list[Lot]) -> list[Prop]:
    rng = random.Random(seed + 202)
    field = Field(lots)
    field.props = list(placed)
    before = len(field.props)
    for b in blocks():
        if b.park:
            continue
        r = b.rect
        for _ in range(60):
            x, y = rng.uniform(r.x0 + 1, r.x1 - 1), rng.uniform(r.y0 + 1, r.y1 - 1)
            kind = rng.choices(("tree", "bush"), weights=(3, 2))[0]
            field.add(kind, x, y, rng.uniform(0, 360), rng.uniform(0.9, 1.2))
    return field.props[before:]
