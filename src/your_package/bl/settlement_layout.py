import math
import random
from collections.abc import Sequence
from dataclasses import dataclass

from .footprint import Box, distance, overlaps


@dataclass(frozen=True)
class BuildingSpec:
    key: str
    w: float
    d: float
    front_deg: float


@dataclass(frozen=True)
class Placed:
    key: str
    box: Box
    face_deg: float


@dataclass(frozen=True)
class Plan:
    street_half: float = 4.5
    plaza_half: float = 15.0
    street_len: float = 64.0
    setback: float = 1.2
    gap: tuple[float, float] = (1.8, 3.2)
    margin: float = 1.2


def _row(
    rng: random.Random,
    pool: Sequence[BuildingSpec],
    x0: float,
    x1: float,
    line_y: float,
    side: int,
    plan: Plan,
    existing: list[Placed],
) -> list[Placed]:
    out: list[Placed] = []
    face = -90.0 if side > 0 else 90.0
    cursor = x0
    last: list[str] = []
    while cursor < x1:
        choices = [s for s in pool if s.key not in last[-2:]] or list(pool)
        spec = rng.choice(choices)
        if cursor + spec.w > x1:
            fits = [s for s in pool if cursor + s.w <= x1]
            if not fits:
                break
            spec = rng.choice(fits)
        jitter = rng.uniform(-1.5, 1.5)
        box = Box(
            cursor + spec.w / 2,
            line_y + side * spec.d / 2,
            face - spec.front_deg + jitter,
            spec.w,
            spec.d,
        )
        if any(overlaps(box, p.box, plan.margin) for p in existing + out):
            cursor += 1.0
            continue
        out.append(Placed(spec.key, box, face))
        last.append(spec.key)
        cursor += spec.w + rng.uniform(*plan.gap)
    return out


def layout_buildings(rng: random.Random, pool: Sequence[BuildingSpec], plan: Plan) -> list[Placed]:
    placed: list[Placed] = []
    line = plan.street_half + plan.setback
    inner = plan.plaza_half + 2.0
    for side in (1, -1):
        placed += _row(rng, pool, inner, plan.street_len, side * line, side, plan, placed)
        west = _row(rng, pool, -plan.street_len, -inner, side * line, side, plan, placed)
        placed += west
    plaza_line = plan.plaza_half + 0.5
    for side in (1, -1):
        placed += _row(
            rng,
            pool,
            -plan.plaza_half + 1.0,
            plan.plaza_half - 1.0,
            side * plaza_line,
            side,
            plan,
            placed,
        )
    return placed


@dataclass(frozen=True)
class PropSpec:
    key: str
    radius: float
    scale: tuple[float, float] = (1.0, 1.0)
    weight: float = 1.0


@dataclass(frozen=True)
class PlacedProp:
    key: str
    x: float
    y: float
    rot_deg: float
    scale: float
    radius: float


class PropField:
    def __init__(self, buildings: Sequence[Placed], clear: float = 0.4) -> None:
        self.boxes = [b.box for b in buildings]
        self.items: list[PlacedProp] = []
        self.clear = clear
        self.keepout: list[Box] = []

    def free(self, x: float, y: float, radius: float) -> bool:
        if any(distance(x, y, b) < radius + self.clear for b in self.boxes):
            return False
        if any(distance(x, y, b) < radius for b in self.keepout):
            return False
        return all(
            math.hypot(x - p.x, y - p.y) >= radius + p.radius + self.clear * 0.5 for p in self.items
        )

    def try_add(
        self, rng: random.Random, spec: PropSpec, x: float, y: float, rot_deg: float | None = None
    ) -> bool:
        scale = rng.uniform(*spec.scale)
        radius = spec.radius * scale
        if not self.free(x, y, radius):
            return False
        rot = rng.uniform(0.0, 360.0) if rot_deg is None else rot_deg
        self.items.append(PlacedProp(spec.key, x, y, rot, scale, radius))
        return True


def facade_clutter(
    rng: random.Random,
    field: PropField,
    buildings: Sequence[Placed],
    specs: Sequence[PropSpec],
    per_building: tuple[int, int] = (1, 3),
    door_clear: float = 1.8,
) -> None:
    weights = [s.weight for s in specs]
    for b in buildings:
        fx, fy = math.cos(math.radians(b.face_deg)), math.sin(math.radians(b.face_deg))
        tx, ty = -fy, fx
        half = b.box.w / 2
        for _ in range(rng.randint(*per_building)):
            for _try in range(12):
                t = rng.uniform(-half + 0.8, half - 0.8)
                if abs(t) < max(door_clear, half * 0.4):
                    continue
                out = rng.uniform(0.7, 1.6)
                dist = b.box.d / 2 + out
                x = b.box.x + fx * dist + tx * t
                y = b.box.y + fy * dist + ty * t
                spec = rng.choices(list(specs), weights)[0]
                if field.try_add(rng, spec, x, y):
                    break


def scatter_ring(
    rng: random.Random,
    field: PropField,
    spec: PropSpec,
    count: int,
    r_min: float,
    r_max: float,
    center_clear: Sequence[Box] = (),
    tries: int = 40,
) -> int:
    placed = 0
    for _ in range(count):
        for _try in range(tries):
            r = rng.uniform(r_min, r_max)
            a = rng.uniform(0.0, 2 * math.pi)
            x, y = r * math.cos(a), r * math.sin(a)
            if any(distance(x, y, c) < spec.radius for c in center_clear):
                continue
            if field.try_add(rng, spec, x, y):
                placed += 1
                break
    return placed
