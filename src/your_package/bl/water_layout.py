import math
from dataclasses import dataclass

Rgb = tuple[float, float, float]

TIER_COLORS: tuple[Rgb, ...] = (
    (0.42, 0.66, 0.70),
    (0.30, 0.55, 0.64),
    (0.20, 0.42, 0.56),
)
TIER_EDGES = (0.0, 0.28, 0.6, 1.0)
ROUGHNESS = 0.85
DROP = 0.08
POND_SEG = 20


@dataclass(frozen=True)
class Band:
    lo: float
    hi: float
    tier: int


def bands(half: float) -> list[Band]:
    """Cross-section of a river from the left bank to the right bank, tiers shallow-deep-shallow."""
    left = [Band(-half * (1 - a), -half * (1 - b), i) for i, (a, b) in enumerate(_pairs())]
    right = [
        Band(half * (1 - b), half * (1 - a), i) for i, (a, b) in reversed(list(enumerate(_pairs())))
    ]
    return left + right


def _pairs() -> list[tuple[float, float]]:
    return list(zip(TIER_EDGES[:-1], TIER_EDGES[1:], strict=True))


def ring_scales() -> list[float]:
    return [1.0 - e for e in TIER_EDGES]


def ellipse(cx: float, cy: float, rx: float, ry: float, scale: float) -> list[tuple[float, float]]:
    return [
        (
            cx + rx * scale * math.cos(2 * math.pi * i / POND_SEG),
            cy + ry * scale * math.sin(2 * math.pi * i / POND_SEG),
        )
        for i in range(POND_SEG)
    ]
