import math
from dataclasses import dataclass

Color = tuple[float, float, float]

PANEL_W = 1.2
PANEL_D = 0.6
PANEL_AREA = PANEL_W * PANEL_D
DROP = 0.05
CONE_DEG = 160.0
CONE_BLEND = 1.0


@dataclass(frozen=True)
class Emitter:
    color: Color
    strength: float


CEILING = Emitter((1.0, 0.95, 0.85), 3.0)
SHOP = Emitter((1.0, 0.82, 0.58), 14.0)


@dataclass(frozen=True)
class PanelLamp:
    u: float
    n: float
    v: float
    emitter: Emitter


def panel_intensity(strength: float, area: float = PANEL_AREA) -> float:
    return strength * area


def spot_watts(candela: float) -> float:
    return candela * 4.0 * math.pi
