import math
import random
from dataclasses import dataclass

from .frontage_layout import Lot
from .town_grid import in_block

SHARE = 0.75
MIN_WIDTH = 4.0


@dataclass(frozen=True)
class Shopfront:
    x: float
    y: float
    face_deg: float
    width: float
    awning: int
    sign: int
    panes: bool


def plan_shopfronts(seed: int, lots: list[Lot], colors: int) -> list[Shopfront]:
    rng = random.Random(seed + 505)
    out: list[Shopfront] = []
    for lot in lots:
        b = lot.box
        if in_block(b.x, b.y, 2.0) is None or b.w < MIN_WIDTH * 1.4 or rng.random() > SHARE:
            continue
        fx, fy = math.cos(math.radians(lot.face_deg)), math.sin(math.radians(lot.face_deg))
        d = b.d / 2
        width = min(b.w * 0.62, 6.5)
        awning = rng.randrange(colors)
        sign = (awning + rng.randrange(1, colors)) % colors
        out.append(
            Shopfront(b.x + fx * d, b.y + fy * d, lot.face_deg, width, awning, sign, b.w > 7.0)
        )
    return out
