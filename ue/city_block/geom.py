import math
from dataclasses import dataclass

R_END = 13450.0
SW_END = 13400.0
ROAD_HALF = 650.0
SW_MID = 950.0
FRONT = 1250.0
CAP_SPAN = 6000.0

Z_ROAD = 8.0
Z_SIDEWALK = 53.0
Z_CURB = 59.0
Z_DECAL = 64.0
Z_CAR = 60.0
Z_PROP = 63.0

Rect = tuple[float, float, float, float]


@dataclass(frozen=True)
class Placement:
    kind: str
    assets: tuple[str, ...]
    x: float
    y: float
    z: float
    yaw: float
    footprint: Rect | None = None
    label: str = ""
    scale: float = 1.0


def rotate(x: float, y: float, deg: float) -> tuple[float, float]:
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return x * c - y * s, x * s + y * c


def rotate_rect(r: Rect, deg: float) -> Rect:
    a = rotate(r[0], r[1], deg)
    b = rotate(r[2], r[3], deg)
    return min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])


def turn(p: Placement, deg: float) -> Placement:
    x, y = rotate(p.x, p.y, deg)
    fp = rotate_rect(p.footprint, deg) if p.footprint else None
    return Placement(p.kind, p.assets, x, y, p.z, p.yaw + deg, fp, p.label, p.scale)


def rects_overlap(a: Rect, b: Rect, tol: float = 1.0) -> bool:
    return a[0] < b[2] - tol and b[0] < a[2] - tol and a[1] < b[3] - tol and b[1] < a[3] - tol


def street_rects() -> list[Rect]:
    reach = R_END
    return [(-reach, -FRONT, reach, FRONT), (-FRONT, -reach, FRONT, reach)]
