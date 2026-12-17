import math
from dataclasses import dataclass

Pt = tuple[float, float]

NOSE_LEN = 1.3
NOSE_FRONT_Z = 2.55
WALL0 = 0.4
SAG = 0.14
NOSE_E = (0.0, 0.02, 0.06, 0.12, 0.2, 0.3, 0.45, 0.65, 0.9, 1.3)
REAR_E = (0.0, 0.015, 0.05, 0.12, 0.25)


@dataclass(frozen=True)
class TrainDef:
    w: float
    length: float
    z0: float
    sh: float
    top: float
    roof: str
    body: str
    skirt: str
    band: str
    band_z: float
    band_h: float
    door: str
    glass: str
    doors: tuple[float, ...]
    bogie_y: float
    ac: tuple[float, ...]
    ac_w: float
    ac_h: float
    panto: float | None
    door_w: float = 1.3
    win_z: float = 1.82
    win_h: float = 1.08
    shoulder: float = 0.95
    wheel_r: float = 0.43
    body_dark: str = "graphite"
    trim: str = "silver"
    lofted_band: bool = False
    cab_window: tuple[float, float] = (-9.4, -8.0)


def smooth_top(d: TrainDef, e: float) -> float:
    u = min(1.0, e / NOSE_LEN)
    return NOSE_FRONT_Z + (d.top - NOSE_FRONT_Z) * (1 - (1 - u) ** 2)


def crown(d: TrainDef, hw: float, top: float) -> list[Pt]:
    sh = min(d.sh, top - 0.45)
    a = min(d.shoulder, hw - 0.3)
    b = top - sh - SAG
    out: list[Pt] = []
    for deg in (22.5, 45, 67.5, 90):
        t = math.radians(deg)
        out.append((hw - a + a * math.cos(t), sh + b * math.sin(t)))
    out.append(((hw - a) * 0.48, top - 0.055))
    out.append((0.0, top))
    return out


def ring(d: TrainDef, hw: float, top: float) -> list[Pt]:
    sh = min(d.sh, top - 0.45)
    right: list[Pt] = [
        (hw - 0.75, d.z0),
        (hw - 0.4, d.z0 + 0.09),
        (hw - 0.15, d.z0 + 0.2),
        (hw - 0.03, d.z0 + 0.3),
        (hw, d.z0 + WALL0),
    ]
    if d.lofted_band:
        right.append((hw, d.band_z + d.band_h))
    right.append((hw, sh))
    right += crown(d, hw, top)
    return right + [(-x, z) for x, z in reversed(right[:-1])]


def inset(e: float, depth: float, span: float) -> float:
    u = 1 - min(1.0, e / span)
    return depth * (1 - math.sqrt(max(0.0, 1 - u * u)))


def stations(d: TrainDef, cab: bool) -> tuple[list[float], list[list[Pt]]]:
    hw0 = d.w / 2
    half = d.length / 2
    ys: list[float] = []
    rings: list[list[Pt]] = []
    if cab:
        for e in NOSE_E:
            ys.append(-half + e)
            rings.append(ring(d, hw0 - inset(e, 0.2, 0.35), smooth_top(d, e)))
    else:
        for e in REAR_E:
            ys.append(-half + 0.12 + e)
            rings.append(ring(d, hw0 - inset(e, 0.07, 0.25), d.top))
    for e in reversed(REAR_E):
        ys.append(half - 0.12 - e)
        rings.append(ring(d, hw0 - inset(e, 0.07, 0.25), d.top))
    return ys, rings
