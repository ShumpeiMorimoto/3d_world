import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Box:
    x: float
    y: float
    rot_deg: float
    w: float
    d: float


def corners(b: Box, margin: float = 0.0) -> list[tuple[float, float]]:
    hw, hd = b.w / 2 + margin, b.d / 2 + margin
    c, s = math.cos(math.radians(b.rot_deg)), math.sin(math.radians(b.rot_deg))
    return [
        (b.x + c * lx - s * ly, b.y + s * lx + c * ly)
        for lx, ly in ((-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd))
    ]


def _axes(b: Box) -> list[tuple[float, float]]:
    c, s = math.cos(math.radians(b.rot_deg)), math.sin(math.radians(b.rot_deg))
    return [(c, s), (-s, c)]


def overlaps(a: Box, b: Box, margin: float = 0.0) -> bool:
    ca, cb = corners(a, margin), corners(b)
    for ax, ay in _axes(a) + _axes(b):
        pa = [px * ax + py * ay for px, py in ca]
        pb = [px * ax + py * ay for px, py in cb]
        if max(pa) < min(pb) or max(pb) < min(pa):
            return False
    return True


def distance(px: float, py: float, b: Box) -> float:
    c, s = math.cos(math.radians(b.rot_deg)), math.sin(math.radians(b.rot_deg))
    dx, dy = px - b.x, py - b.y
    lx, ly = c * dx + s * dy, -s * dx + c * dy
    qx, qy = abs(lx) - b.w / 2, abs(ly) - b.d / 2
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0)
