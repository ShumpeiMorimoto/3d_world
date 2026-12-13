from dataclasses import dataclass

from your_package.bl.street_plan import GUTTER_W, StreetPlan

DASH = 3.0
DASH_PERIOD = 6.0
DASH_W = 0.15
EDGE_W = 0.12
SEG = 5.0
ZEBRA_W = 0.45
ZEBRA_LEN = 3.0
STOP_W = 0.45
WALK_RANGE = (-58.0, 88.0)
Kind = str


@dataclass(frozen=True)
class Mark:
    kind: Kind
    cx: float
    cy: float
    w: float
    d: float
    z_on_walk: bool = False


def _line_x(kind: Kind, x0: float, x1: float, y: float, width: float, seg: float) -> list[Mark]:
    out: list[Mark] = []
    x = x0
    while x < x1 - 1e-6:
        end = min(x + seg, x1)
        out.append(Mark(kind, (x + end) / 2, y, end - x, width))
        x = end
    return out


def _dashes_x(x0: float, x1: float, y: float) -> list[Mark]:
    out: list[Mark] = []
    x = x0
    while x + DASH <= x1:
        out.append(Mark("paint", x + DASH / 2, y, DASH, DASH_W))
        x += DASH_PERIOD
    return out


def _zebra_x(x0: float, y_lo: float, y_hi: float) -> list[Mark]:
    out: list[Mark] = []
    y = y_lo + ZEBRA_W / 2
    while y + ZEBRA_W / 2 <= y_hi + 1e-6:
        out.append(Mark("paint", x0 + ZEBRA_LEN / 2, y, ZEBRA_LEN, ZEBRA_W))
        y += ZEBRA_W * 2
    return out


def _zebra_y(y0: float, x_lo: float, x_hi: float) -> list[Mark]:
    return [Mark("paint", m.cy, m.cx, m.d, m.w) for m in _zebra_x(y0, x_lo, x_hi)]


def plan_marks(street: StreetPlan) -> list[Mark]:
    ys0, ys1 = street.south_road_y
    xe0, xe1 = street.east_road_x
    lane = (ys0 + GUTTER_W + 0.25, ys1 - GUTTER_W - 0.25)
    mid = (ys0 + ys1) / 2
    cross_x = xe0 - ZEBRA_LEN - 3.2
    side_mid = (xe0 + xe1) / 2
    out: list[Mark] = []
    out += _dashes_x(WALK_RANGE[0], cross_x - 4.0, mid)
    out += _dashes_x(xe1 + 2.0, WALK_RANGE[1], mid)
    for y in lane:
        out += _line_x("paint", WALK_RANGE[0], cross_x - 1.0, y, EDGE_W, SEG)
        out += _line_x("paint", xe1, WALK_RANGE[1], y, EDGE_W, SEG)
    out += _zebra_x(cross_x, lane[0] - 0.1, lane[1] + 0.1)
    out.append(Mark("paint", cross_x - 1.2, (mid + lane[1]) / 2, STOP_W, lane[1] - mid - 0.4))
    side_y = ys1 + 1.2
    out += _zebra_y(side_y, xe0 + GUTTER_W + 0.3, xe1 - GUTTER_W - 0.3)
    y = ys1 + 6.5
    while y + DASH <= 58.0:
        out.append(Mark("paint", side_mid, y + DASH / 2, DASH_W, DASH))
        y += DASH_PERIOD
    out += [Mark("manhole_round", 6.5, ys0 + 2.3, 0.7, 0.7)]
    out += [Mark("manhole_round", -14.0, ys1 - 2.0, 0.7, 0.7)]
    out += [Mark("manhole_round", 47.0, ys0 + 2.5, 0.7, 0.7)]
    out += [Mark("manhole_rect", 4.5, -2.0, 0.9, 0.9, True)]
    out += [Mark("patch", -6.0, ys0 + 1.8, 2.6, 1.5), Mark("patch", 13.0, ys1 - 1.6, 1.8, 1.2)]
    out += [Mark("patch", 41.0, mid - 0.8, 2.2, 1.4), Mark("patch", xe0 + 2.0, 12.0, 1.6, 2.4)]
    return out
