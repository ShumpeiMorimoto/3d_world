from dataclasses import dataclass

SIDEWALK_W = 3.5
CURB_W = 0.2
CURB_H = 0.15
GUTTER_W = 0.4
ROAD_W = 8.0
WORLD_X = (-60.0, 90.0)
WORLD_Y = (-70.0, 60.0)
FOOT_X = (-0.25, 24.25)
FOOT_Y = (0.0, 15.5)


@dataclass(frozen=True)
class Rect:
    x0: float
    y0: float
    x1: float
    y1: float

    @property
    def w(self) -> float:
        return self.x1 - self.x0

    @property
    def d(self) -> float:
        return self.y1 - self.y0

    @property
    def cx(self) -> float:
        return (self.x0 + self.x1) / 2

    @property
    def cy(self) -> float:
        return (self.y0 + self.y1) / 2

    def contains(self, x: float, y: float) -> bool:
        return self.x0 <= x <= self.x1 and self.y0 <= y <= self.y1


@dataclass(frozen=True)
class StreetPlan:
    blocks: tuple[Rect, ...]
    curbs: tuple[Rect, ...]
    paves: tuple[Rect, ...]
    gutters: tuple[Rect, ...]
    south_road_y: tuple[float, float]
    east_road_x: tuple[float, float]


def plan_street() -> StreetPlan:
    ys1 = FOOT_Y[0] - SIDEWALK_W - CURB_W
    ys0 = ys1 - ROAD_W
    xe0 = FOOT_X[1] + SIDEWALK_W + CURB_W
    xe1 = xe0 + ROAD_W
    (wx0, wx1), (wy0, wy1) = WORLD_X, WORLD_Y
    nw = Rect(wx0, ys1, xe0, wy1)
    ne = Rect(xe1, ys1, wx1, wy1)
    sw = Rect(wx0, wy0, xe0, ys0)
    se = Rect(xe1, wy0, wx1, ys0)
    c = CURB_W
    curbs = (
        Rect(nw.x0, nw.y0, nw.x1, nw.y0 + c),
        Rect(nw.x1 - c, nw.y0 + c, nw.x1, nw.y1),
        Rect(ne.x0, ne.y0, ne.x1, ne.y0 + c),
        Rect(ne.x0, ne.y0 + c, ne.x0 + c, ne.y1),
        Rect(sw.x0, sw.y1 - c, sw.x1, sw.y1),
        Rect(sw.x1 - c, sw.y0, sw.x1, sw.y1 - c),
        Rect(se.x0, se.y1 - c, se.x1, se.y1),
        Rect(se.x0, se.y0, se.x0 + c, se.y1 - c),
    )
    paves = (
        Rect(nw.x0, nw.y0 + c, nw.x1 - c, nw.y1),
        Rect(ne.x0 + c, ne.y0 + c, ne.x1, ne.y1),
        Rect(sw.x0, sw.y0, sw.x1 - c, sw.y1 - c),
        Rect(se.x0 + c, se.y0, se.x1, se.y1 - c),
    )
    g = GUTTER_W
    gutters = (
        Rect(wx0, ys1 - g, xe0, ys1),
        Rect(xe1, ys1 - g, wx1, ys1),
        Rect(wx0, ys0, xe0, ys0 + g),
        Rect(xe1, ys0, wx1, ys0 + g),
        Rect(xe0, ys1, xe0 + g, wy1),
        Rect(xe0, wy0, xe0 + g, ys0),
        Rect(xe1 - g, ys1, xe1, wy1),
        Rect(xe1 - g, wy0, xe1, ys0),
    )
    return StreetPlan((nw, ne, sw, se), curbs, paves, gutters, (ys0, ys1), (xe0, xe1))
