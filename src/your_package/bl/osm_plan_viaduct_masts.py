from math import hypot

from your_package.bl.osm_plan_fine import swapped
from your_package.bl.osm_plan_mounts import rot_for_front
from your_package.bl.osm_plan_types import Attach
from your_package.bl.osm_plan_viaduct_bundle import Bundle

MAST = swapped("catenary_mast")
MAST_STEP_M = 40.0
MAST_EDGE_M = 12.0
PAIR_GAP_M = (3.0, 7.5)


def plan_masts(b: Bundle, kept: list[tuple[float, float]], z: float) -> list[Attach]:
    """One gantry per adjacent track pair, pairs staggered by half a step."""
    out: list[Attach] = []
    for lo, hi in kept:
        k = 0
        s = lo + MAST_EDGE_M
        while s <= hi - MAST_EDGE_M:
            ls = b.lateral(s)
            i = pair = 0
            while i + 1 < len(ls):
                if PAIR_GAP_M[0] <= ls[i + 1] - ls[i] <= PAIR_GAP_M[1]:
                    if pair % 2 == k % 2:
                        out.append(_mast(b, s, (ls[i] + ls[i + 1]) / 2, z))
                    pair += 1
                    i += 2
                else:
                    i += 1
            k += 1
            s += MAST_STEP_M / 2
    return out


def _mast(b: Bundle, s: float, lat: float, z: float) -> Attach:
    a, c = b.world(s - 2, lat), b.world(s + 2, lat)
    d = hypot(c[0] - a[0], c[1] - a[1])
    p = b.world(s, lat)
    return Attach(MAST, p[0], p[1], z, rot_for_front(((c[0] - a[0]) / d, (c[1] - a[1]) / d)))
