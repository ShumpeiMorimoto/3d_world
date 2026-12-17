from your_package.bl.osm_geo_roads import crossing_stripes
from your_package.bl.osm_plan_types import CrossingPlan

Stripe = tuple[float, float, float, float, float, float]
OVERLAP_EPS_M = 0.02
DROP_WHOLE_SHARE = 0.5
MIN_FRAGMENT = 4


def _radius(s: Stripe, ax: float, ay: float) -> float:
    return s[4] * abs(s[2] * ax + s[3] * ay) + s[5] * abs(-s[3] * ax + s[2] * ay)


def stripes_overlap(a: Stripe, b: Stripe) -> bool:
    for s in (a, b):
        for ax, ay in ((s[2], s[3]), (-s[3], s[2])):
            gap = abs((b[0] - a[0]) * ax + (b[1] - a[1]) * ay)
            if gap >= _radius(a, ax, ay) + _radius(b, ax, ay) - OVERLAP_EPS_M:
                return False
    return True


def visible_stripes(crossings: tuple[CrossingPlan, ...]) -> list[Stripe]:
    """Where crossings overlap only the longer is drawn; a mostly covered one is dropped whole."""
    kept: list[Stripe] = []
    for c in sorted(crossings, key=lambda c: -c.length):
        mine = crossing_stripes(c)
        free = [s for s in mine if not any(stripes_overlap(s, k) for k in kept)]
        if len(free) == len(mine) or (
            len(free) >= MIN_FRAGMENT and len(free) > len(mine) * (1 - DROP_WHOLE_SHARE)
        ):
            kept += free
    return kept
