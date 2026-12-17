from math import hypot

from your_package.bl.osm_plan_assets import DIMS
from your_package.bl.osm_plan_fine import swapped
from your_package.bl.osm_plan_mounts import rot_for_front
from your_package.bl.osm_plan_types import Attach, Point
from your_package.bl.osm_plan_viaduct_line import arc_length, point_at

COUPLING_M = 0.5
EDGE_M = 0.3
RAIL_TOP_M = 0.45


def train_length(names: list[str]) -> float:
    return sum(DIMS[n][1] for n in names) + COUPLING_M * (len(names) - 1)


def place_train(
    track: tuple[Point, ...], centre: float, names: list[str], forward: bool, z: float
) -> list[Attach]:
    """Cars in order front to back on `track`; heading follows increasing arc when `forward`."""
    total = train_length(names)
    length = arc_length(track)
    centre = max(total / 2 + EDGE_M, min(length - total / 2 - EDGE_M, centre))
    sign = 1.0 if forward else -1.0
    cursor = centre + sign * total / 2
    out: list[Attach] = []
    for k, name in enumerate(names):
        car = DIMS[name][1]
        front, back = cursor, cursor - sign * car
        pf, pb = point_at(track, front)[0], point_at(track, back)[0]
        d = hypot(pf[0] - pb[0], pf[1] - pb[1]) or 1.0
        head = ((pf[0] - pb[0]) / d, (pf[1] - pb[1]) / d)
        if k == len(names) - 1 and k > 0:
            head = (-head[0], -head[1])
        out.append(
            Attach(
                name, (pf[0] + pb[0]) / 2, (pf[1] + pb[1]) / 2, z + RAIL_TOP_M, rot_for_front(head)
            )
        )
        cursor = back - sign * COUPLING_M
    return out


def green_set(cars: int) -> list[str]:
    cab, mid = swapped("train_green_cab"), swapped("train_green")
    return [cab, *[mid] * (cars - 2), cab]
