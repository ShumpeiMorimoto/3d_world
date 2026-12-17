import math
from collections.abc import Callable
from dataclasses import dataclass

from your_package.bl.footprint import Box
from your_package.bl.layout_core import Layout
from your_package.bl.snowv_nature import base_z
from your_package.bl.snowv_types import SIZES, Item

Lay = Layout[Item]
STATION_CABLE_Z = 4.4
PYLON_CABLE_Z = 11.05
HOOK_Z = 3.6
CABLE_Y = 1.2
WHEEL_Y = 3.1
SPAN = 28.0
PYLONS = 3
GONDOLA_FRACS = (0.34, 0.62)
GONDOLA_CLEARANCE = 1.5

Point = tuple[float, float, float]


@dataclass(frozen=True)
class Ropeway:
    station: Item
    pylons: list[Item]
    cables: list[list[Point]]
    gondolas: list[Item]
    backstop: list[Item]


def _cable_z(pts: list[Point], x: float) -> float:
    for (x0, _, z0), (x1, _, z1) in zip(pts, pts[1:], strict=False):
        if x0 <= x <= x1:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0)
    return pts[-1][2]


def plan_ropeway(L: Lay, station: Item) -> Ropeway:
    zs = next(p.z0 for p in reversed(L.pads) if p.x == station.x and p.y == station.y)
    x0 = station.x + WHEEL_Y
    pylons: list[Item] = []
    zs_pyl: list[float] = []
    for k in range(1, PYLONS + 1):
        px = x0 + SPAN * k
        it = Item("ropeway_pylon", round(px, 2), round(station.y, 2), 0.0)
        pad = L.footprint_pad(it, 2.0, 3.0)
        L.add(it, pad)
        pylons.append(it)
        zs_pyl.append(pad.z0)
    cables: list[list[Point]] = []
    last = pylons[-1]
    end_x = last.x + 2.0
    for c in (-CABLE_Y, CABLE_Y):
        y = station.y + c
        pts: list[Point] = [(x0, y, zs + STATION_CABLE_Z)]
        pts += [(p.x, y, z + PYLON_CABLE_Z) for p, z in zip(pylons, zs_pyl, strict=True)]
        pts.append((end_x, y, pts[-1][2] + 0.4))
        cables.append(pts)
    L.no_go.append(Box((x0 + end_x) / 2, station.y, 0.0, end_x - x0, 8.0))
    gondolas: list[Item] = []
    span = pylons[-1].x - x0
    for i, f in enumerate(GONDOLA_FRACS):
        gx = x0 + span * f
        pts = cables[i % 2]
        gz = _cable_z(pts, gx) - HOOK_Z
        gondolas.append(Item("gondola", round(gx, 2), round(pts[0][1], 2), 0.0, z=round(gz, 2)))
    dock = Item(
        "gondola",
        station.x,
        round(station.y + CABLE_Y, 2),
        0.0,
        z=round(zs + STATION_CABLE_Z - HOOK_Z, 2),
    )
    gondolas.append(dock)
    bx = end_x + SIZES["cliff_block"][1] / 2 - 0.2
    base = base_z(L, Item("cliff_block", bx, station.y, -90.0)) - 1.1
    backstop = [
        Item("cliff_block", round(bx, 2), station.y, -90.0, z=round(base, 2)),
        Item("cliff_block_b", round(bx + 0.3, 2), station.y, -90.0, z=round(base + 6.4, 2)),
    ]
    for b in backstop:
        L.add(b)
    return Ropeway(station, pylons, cables, gondolas, backstop)


def cable_ground_gap(h: Callable[[float, float], float], rw: Ropeway, step: float = 3.0) -> float:
    gap = math.inf
    for pts in rw.cables:
        x = pts[0][0]
        while x < pts[-2][0]:
            gap = min(gap, _cable_z(pts, x) - HOOK_Z - h(x, pts[0][1]))
            x += step
    return gap
