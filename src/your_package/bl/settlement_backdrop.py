import random
from collections.abc import Sequence

from .footprint import Box, overlaps
from .settlement_layout import BuildingSpec, Placed, Plan, _row


def _end_blocks(
    rng: random.Random, pool: Sequence[BuildingSpec], plan: Plan, existing: list[Placed]
) -> list[Placed]:
    out: list[Placed] = []
    for sign, face in ((1.0, 180.0), (-1.0, 0.0)):
        for spec in rng.sample(list(pool), len(pool)):
            x = sign * (plan.street_len + spec.d / 2 + 2.0)
            box = Box(x, 0.0, face - spec.front_deg, spec.w, spec.d)
            if all(not overlaps(box, p.box, 1.0) for p in existing + out):
                out.append(Placed(spec.key, box, face))
                break
    return out


def layout_backdrop(
    rng: random.Random, pool: Sequence[BuildingSpec], plan: Plan, existing: list[Placed]
) -> list[Placed]:
    placed = list(existing)
    back = _end_blocks(rng, pool, plan, placed)
    placed += back
    reach = plan.street_len + 6.0
    half = plan.plaza_half
    spans = ((-reach, -half - 4.0), (-half - 2.0, half + 2.0), (half + 4.0, reach))
    for side in (1, -1):
        for x0, x1 in spans:
            row = _row(rng, pool, x0, x1, side * (half + 16.0), side, plan, placed)
            placed += row
            back += row
    return back
