import random
from dataclasses import dataclass

from .footprint import Box, overlaps
from .town_grid import ROAD_HALF, V_STREETS, X_HALF, Y_HALF

CAR_SCALE = 1.45
CLEAR_AT_CROSSING = 14.0
KINDS = (
    ("sedan", 1.5, 2.55),
    ("taxi", 1.5, 2.75),
    ("suv", 1.5, 2.7),
    ("van", 1.5, 2.75),
    ("hatchback-sports", 1.3, 2.85),
    ("police", 1.5, 3.1),
    ("suv-luxury", 1.5, 2.85),
    ("delivery", 1.5, 3.25),
    ("sedan-sports", 1.3, 2.55),
    ("truck", 1.5, 2.95),
)


@dataclass(frozen=True)
class Car:
    name: str
    box: Box
    face_deg: float


def _lanes() -> list[tuple[bool, float, float, float, float]]:
    lanes = [
        (True, ROAD_HALF, 1.0, 180.0, X_HALF),
        (True, -ROAD_HALF, -1.0, 0.0, X_HALF),
    ]
    for vx in V_STREETS:
        lanes.append((False, vx + ROAD_HALF, 1.0, 90.0, Y_HALF))
        lanes.append((False, vx - ROAD_HALF, -1.0, -90.0, Y_HALF))
    return lanes


def _crossings(horizontal: bool) -> tuple[float, ...]:
    return V_STREETS if horizontal else (0.0,)


def plan_cars(seed: int) -> list[Car]:
    rng = random.Random(seed + 303)
    cars: list[Car] = []
    for lane_i, (horizontal, curb, side, face, half) in enumerate(_lanes()):
        if not horizontal and lane_i % 2 == 1:
            continue
        s = -half + rng.uniform(2.0, 6.0)
        prev = ""
        while s < half - 6.0:
            name, w, length = rng.choice([k for k in KINDS if k[0] != prev])
            w, length = w * CAR_SCALE, length * CAR_SCALE
            c = s + length / 2
            s += length + rng.uniform(0.8, 5.0)
            if any(abs(c - x) < CLEAR_AT_CROSSING for x in _crossings(horizontal)):
                continue
            if rng.random() < 0.3:
                continue
            across = curb - side * (w / 2 + 0.4)
            box = Box(c, across, face, length, w) if horizontal else Box(across, c, face, length, w)
            if any(overlaps(box, o.box, 0.6) for o in cars):
                continue
            cars.append(Car(name, box, face))
            prev = name
    return cars
