import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass


def smooth(e0: float, e1: float, x: float) -> float:
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


@dataclass(frozen=True)
class Pad:
    x: float
    y: float
    w: float
    d: float
    rot_deg: float
    z0: float
    z1: float | None = None
    blend: float = 3.0
    cut: bool = False

    @property
    def reach(self) -> float:
        return math.hypot(self.w, self.d) / 2 + self.blend


def apply_pad(p: Pad, x: float, y: float, h: float) -> float:
    dx, dy = x - p.x, y - p.y
    r = math.radians(p.rot_deg)
    c, s = math.cos(r), math.sin(r)
    lx, ly = c * dx + s * dy, -s * dx + c * dy
    qx, qy = abs(lx) - p.w / 2, abs(ly) - p.d / 2
    sd = math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0)
    m = 1.0 - smooth(0.0, p.blend, sd)
    if m <= 0.0:
        return h
    target = (
        p.z0 if p.z1 is None else p.z0 + (p.z1 - p.z0) * min(1.0, max(0.0, (ly + p.d / 2) / p.d))
    )
    if p.cut:
        return h - m * max(h - target, 0.0)
    return h * (1 - m) + target * m


class PadMap:
    def __init__(self, raw: Callable[[float, float], float], pads: Sequence[Pad] = ()) -> None:
        self.raw = raw
        self.pads = list(pads)

    def __call__(self, x: float, y: float) -> float:
        h = self.raw(x, y)
        for p in self.pads:
            if abs(x - p.x) <= p.reach and abs(y - p.y) <= p.reach:
                h = apply_pad(p, x, y, h)
        return h

    def slope(self, x: float, y: float, step: float = 1.0) -> float:
        dx = (self(x + step, y) - self(x - step, y)) / (2 * step)
        dy = (self(x, y + step) - self(x, y - step)) / (2 * step)
        return math.hypot(dx, dy)
