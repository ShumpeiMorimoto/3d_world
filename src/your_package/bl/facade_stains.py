import random
from dataclasses import dataclass

from your_package.bl.facade_grid import FacePlan, bay_opening_u, eave_z, floor_bounds, openings
from your_package.bl.facade_layers import (
    CORNICE_H,
    CORNICE_STEP_H,
    PARAPET_H,
    PLINTH_H,
    PLINTH_OUT,
    WALL_FRONT,
)

LIFT = 0.004
TILES = 4
SILL_H = 0.07
BELT_DROP = 0.15
BELT_RISE = 0.2
MIN_LEN = 0.2
WALL_N = WALL_FRONT + LIFT
PLINTH_N = PLINTH_OUT + LIFT


@dataclass(frozen=True)
class Stain:
    u0: float
    u1: float
    v0: float
    v1: float
    n: float
    tile: int
    u_frac: float
    strong: bool
    flip: bool = False


def _make(
    rng: random.Random,
    span: tuple[float, float],
    top: float,
    length: float,
    n: float,
    strong: float,
    flip: bool = False,
    width: tuple[float, float] = (0.55, 1.0),
) -> Stain:
    w = (span[1] - span[0]) * rng.uniform(*width)
    c = rng.uniform(span[0] + w / 2, span[1] - w / 2)
    lo, hi = (top, top + length) if flip else (top - length, top)
    return Stain(
        c - w / 2,
        c + w / 2,
        lo,
        hi,
        n,
        rng.randrange(TILES),
        rng.random(),
        rng.random() < strong,
        flip,
    )


def _head(plan: FacePlan, floor: int, bay: int, fallback: float) -> float:
    kind = plan.ground[bay] if floor == 0 else plan.upper[floor - 1][bay]
    ops = openings(kind, floor, bay)
    return max((op.v1 for op in ops), default=fallback)


def _ledge_drips(
    rng: random.Random, plan: FacePlan, bounds: list[tuple[float, float]], out: list[Stain]
) -> None:
    for floor in range(1, plan.floors):
        for bay in range(plan.bays):
            kind = plan.upper[floor - 1][bay]
            for op in openings(kind, floor, bay):
                if kind == "sill_wall" or rng.random() > 0.55:
                    continue
                v1 = op.v0 - SILL_H
                gap = v1 - (bounds[floor][0] + BELT_RISE) - 0.02
                if gap >= MIN_LEN:
                    length = rng.uniform(MIN_LEN, min(0.6, gap))
                    out.append(
                        _make(rng, (op.u0, op.u1), v1, length, WALL_N, 0.4, width=(0.5, 1.0))
                    )
    for floor in range(2, plan.floors):
        belt_bottom = bounds[floor][0] - BELT_DROP
        for bay in range(plan.bays):
            head = _head(plan, floor - 1, bay, belt_bottom - 1.0)
            gap = belt_bottom - head - 0.03
            if gap >= MIN_LEN and rng.random() < 0.45:
                length = rng.uniform(MIN_LEN, min(0.7, gap))
                out.append(_make(rng, bay_opening_u(bay), belt_bottom, length, WALL_N, 0.35))


def _eave_drips(
    rng: random.Random, plan: FacePlan, bounds: list[tuple[float, float]], out: list[Stain]
) -> None:
    eave = eave_z(plan.floors)
    drop = CORNICE_H + CORNICE_STEP_H if plan.cornice else CORNICE_H
    for bay in range(plan.bays):
        head = _head(plan, plan.floors - 1, bay, eave - drop - 1.0)
        gap = eave - drop - head - 0.03
        if gap >= MIN_LEN and rng.random() < 0.7:
            length = rng.uniform(MIN_LEN, min(1.0, gap))
            out.append(_make(rng, bay_opening_u(bay), eave - drop, length, WALL_N, 0.5))
    top = eave + PARAPET_H
    lo, hi = bay_opening_u(0)[0], bay_opening_u(plan.bays - 1)[1]
    for _ in range(max(2, round(plan.bays * 0.9))):
        length = rng.uniform(0.25, 0.7)
        out.append(_make(rng, (lo, hi), top, length, WALL_N, 0.55, width=(0.1, 0.35)))


def _base_dirt(rng: random.Random, plan: FacePlan, out: list[Stain]) -> None:
    for bay, kind in enumerate(plan.ground):
        if kind == "entrance" or rng.random() > 0.75:
            continue
        length = rng.uniform(0.2, PLINTH_H - 0.05)
        out.append(_make(rng, bay_opening_u(bay), 0.0, length, PLINTH_N, 0.6, True, (0.4, 1.0)))


def plan_stains(plan: FacePlan, seed: int) -> list[Stain]:
    rng = random.Random(seed)
    bounds = floor_bounds(plan.floors)
    out: list[Stain] = []
    _ledge_drips(rng, plan, bounds, out)
    _eave_drips(rng, plan, bounds, out)
    _base_dirt(rng, plan, out)
    return out
