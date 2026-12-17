from your_package.bl.city_layout import Rect
from your_package.bl.footprint import Box

X_W = -92.0
X_E = 100.0
AV_HALF = 9.0
MEDIAN_HALF = 2.5
FRONT = 15.5
CROSS_X = (-64.0, 64.0)
CROSS_HALF = 6.0
CROSS_WALK = 4.0
CROSS_END = 56.0
PLAZA = Rect(-26.0, -62.0, 26.0, -15.0)
FOUNTAIN = (0.0, -38.5)
SIZE = 300.0

AVENUE = Rect(X_W, -AV_HALF, X_E, AV_HALF)
MEDIAN = Rect(X_W, -MEDIAN_HALF, X_E, MEDIAN_HALF)
AVENUE_WALKS = (
    Rect(X_W, AV_HALF, X_E, FRONT - 0.5),
    Rect(X_W, -FRONT + 0.5, X_E, -AV_HALF),
)


def _cross_roads() -> list[Rect]:
    out: list[Rect] = []
    for cx in CROSS_X:
        out.append(Rect(cx - CROSS_HALF, AV_HALF, cx + CROSS_HALF, CROSS_END))
        out.append(Rect(cx - CROSS_HALF, -CROSS_END, cx + CROSS_HALF, -AV_HALF))
    return out


def _cross_walks() -> list[Rect]:
    out: list[Rect] = []
    w = CROSS_HALF + CROSS_WALK
    for cx in CROSS_X:
        for y0, y1 in ((FRONT - 0.5, CROSS_END), (-CROSS_END, -FRONT + 0.5)):
            out.append(Rect(cx - w, y0, cx - CROSS_HALF, y1))
            out.append(Rect(cx + CROSS_HALF, y0, cx + w, y1))
    return out


CROSS_ROADS = _cross_roads()
CROSS_WALKS = _cross_walks()
ROADS = [AVENUE, *CROSS_ROADS]
WALKS = [*AVENUE_WALKS, *CROSS_WALKS]


def _inside(r: Rect, x: float, y: float) -> bool:
    return r.x0 <= x <= r.x1 and r.y0 <= y <= r.y1


def zone(x: float, y: float) -> str:
    if _inside(PLAZA, x, y):
        return "plaza"
    if _inside(MEDIAN, x, y):
        return "median"
    if any(_inside(r, x, y) for r in ROADS):
        return "road"
    if any(_inside(r, x, y) for r in WALKS):
        return "walk"
    return "block"


def to_box(r: Rect) -> Box:
    return Box((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2, 0.0, r.x1 - r.x0, r.y1 - r.y0)


def reserved() -> list[Box]:
    return [to_box(r) for r in (*ROADS, *WALKS, PLAZA)]
