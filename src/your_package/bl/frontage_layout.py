import math
import random
from collections.abc import Sequence
from dataclasses import dataclass

from .city_layout import Rect
from .footprint import Box, overlaps
from .town_buildings import (
    STREET_POOL,
    WALL_FAR_POOL,
    WALL_NEAR_POOL,
    Spec,
)
from .town_grid import ROAD_HALF, WALK, X_HALF, Y_HALF, Block, blocks

SAME_KIND_CLEARANCE = 14.0


@dataclass(frozen=True)
class Frontage:
    x: float
    y: float
    length: float
    face_deg: float
    max_depth: float
    gap: tuple[float, float]


@dataclass(frozen=True)
class Lot:
    spec: Spec
    box: Box
    face_deg: float


def _dir(deg: float) -> tuple[float, float]:
    return math.cos(math.radians(deg)), math.sin(math.radians(deg))


def _candidates(
    rng: random.Random, pool: Sequence[Spec], fr: Frontage, cursor: float, prev: str
) -> list[Spec]:
    fits = [
        s
        for s in pool
        if s.name != prev and s.d <= fr.max_depth and cursor + s.w <= fr.length + 1e-6
    ]
    rng.shuffle(fits)
    return fits


def _lot(fr: Frontage, spec: Spec, cursor: float) -> Lot:
    fx, fy = _dir(fr.face_deg)
    tx, ty = -fy, fx
    along = cursor + spec.w / 2
    cx = fr.x + tx * along - fx * spec.d / 2
    cy = fr.y + ty * along - fy * spec.d / 2
    return Lot(spec, Box(cx, cy, fr.face_deg - spec.front_deg, spec.w, spec.d), fr.face_deg)


def _clashes(lot: Lot, existing: list[Lot]) -> bool:
    for q in existing:
        if overlaps(lot.box, q.box, 0.4):
            return True
        far = math.hypot(lot.box.x - q.box.x, lot.box.y - q.box.y)
        if q.spec.name == lot.spec.name and far < SAME_KIND_CLEARANCE:
            return True
    return False


def fill(rng: random.Random, pool: Sequence[Spec], fr: Frontage, existing: list[Lot]) -> list[Lot]:
    out: list[Lot] = []
    cursor = 0.0
    while cursor < fr.length - 1.0:
        prev = out[-1].spec.name if out else ""
        chosen: Lot | None = None
        for spec in _candidates(rng, pool, fr, cursor, prev):
            lot = _lot(fr, spec, cursor)
            if not _clashes(lot, existing + out):
                chosen = lot
                break
        if chosen is None:
            cursor += 1.0
            continue
        out.append(chosen)
        cursor += chosen.spec.w + rng.uniform(*fr.gap)
    return out


def _wall_frontages() -> list[tuple[Frontage, str]]:
    ext = X_HALF + 12.0
    rows: list[tuple[Frontage, str]] = []
    for off, kind in ((0.0, "near"), (16.0, "far")):
        rows += [
            (Frontage(-ext, Y_HALF + off, 2 * ext, -90.0, 16.0, (0.0, 0.5)), kind),
            (Frontage(ext, -Y_HALF - off, 2 * ext, 90.0, 16.0, (0.0, 0.5)), kind),
            (Frontage(X_HALF + off, Y_HALF, 2 * Y_HALF, 180.0, 16.0, (0.0, 0.5)), kind),
            (Frontage(-X_HALF - off, -Y_HALF, 2 * Y_HALF, 0.0, 16.0, (0.0, 0.5)), kind),
        ]
    return rows


def _block_frontages(b: Block) -> list[Frontage]:
    if b.park:
        return []
    r: Rect = b.rect
    gap = (0.5, 2.0)
    depth = 16.0
    out: list[Frontage] = []
    if r.y0 > 0:
        out.append(Frontage(r.x0, r.y0, r.w, -90.0, depth, gap))
    else:
        out.append(Frontage(r.x1, r.y1, r.w, 90.0, depth, gap))
    if r.x1 < -ROAD_HALF - WALK:
        out.append(Frontage(r.x1, r.y0, r.d, 0.0, depth, gap))
    elif r.x0 > ROAD_HALF + WALK:
        out.append(Frontage(r.x0, r.y1, r.d, 180.0, depth, gap))
    else:
        out.append(Frontage(r.x0, r.y1, r.d, 180.0, depth, gap))
        out.append(Frontage(r.x1, r.y0, r.d, 0.0, depth, gap))
    return out


def layout(seed: int) -> list[Lot]:
    rng = random.Random(seed)
    lots: list[Lot] = []
    for fr, kind in _wall_frontages():
        pool = WALL_NEAR_POOL if kind == "near" else WALL_FAR_POOL
        lots += fill(rng, pool, fr, lots)
    for b in blocks():
        for fr in _block_frontages(b):
            lots += fill(rng, STREET_POOL, fr, lots)
    return lots
