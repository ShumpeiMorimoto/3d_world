import math
import random
from collections import Counter
from functools import lru_cache

from your_package.bl.footprint import Box, corners, overlaps
from your_package.bl.snowv_nature import CLIFF_WEIGHTS, pick_cliff
from your_package.bl.snowv_plan import Plan, plan_snow
from your_package.bl.snowv_ropeway import (
    GONDOLA_CLEARANCE,
    HOOK_Z,
    PYLON_CABLE_Z,
    STATION_CABLE_Z,
    cable_ground_gap,
)
from your_package.bl.snowv_terrain import BANK_HALF, ICE_HALF, river_dist, river_x
from your_package.bl.snowv_types import (
    BRIDGES,
    BUILDINGS,
    CLIFFS,
    PEAKS,
    SIZES,
    SOLID,
    STANDING,
    TOWERS,
    Item,
)


@lru_cache(maxsize=1)
def _plan() -> Plan:
    return plan_snow()


def _shrunk(b: Box, by: float) -> Box:
    return Box(b.x, b.y, b.rot_deg, b.w - by, b.d - by)


def _points(it: Item) -> list[tuple[float, float]]:
    b = it.box
    return [(b.x, b.y), *corners(b)]


def test_every_asset_is_used() -> None:
    assert set(i.name for i in _plan().items) == set(SIZES)


def test_house_count_is_in_range() -> None:
    n = sum(1 for i in _plan().items if i.name in BUILDINGS - {"station_valley"})
    assert 15 <= n <= 22, n


def test_solids_do_not_overlap() -> None:
    solids = [i for i in _plan().items if i.name in SOLID and i.name not in CLIFFS]
    bad = [
        (a.name, b.name)
        for k, a in enumerate(solids)
        for b in solids[k + 1 :]
        if overlaps(_shrunk(a.box, 0.3), _shrunk(b.box, 0.3))
    ]
    assert not bad, bad


def test_cliffs_do_not_cover_buildings() -> None:
    p = _plan()
    cliffs = [i for i in p.items if i.name in CLIFFS]
    solids = [i for i in p.items if i.name in (BUILDINGS | TOWERS | BRIDGES)]
    bad = [(c.name, s.name) for c in cliffs for s in solids if overlaps(c.box, s.box)]
    assert not bad, bad


def test_buildings_are_off_the_river() -> None:
    for it in _plan().items:
        if it.name in BUILDINGS | TOWERS:
            for x, y in _points(it):
                assert river_dist(x, y) > BANK_HALF + 0.5, (it.name, it.x, it.y)


def test_bridges_span_the_river() -> None:
    bridges = [i for i in _plan().items if i.name in BRIDGES]
    assert len(bridges) == 2
    for b in bridges:
        assert abs(b.x - river_x(b.y)) < 0.01
        half = SIZES[b.name][0] / 2
        ends = [
            (
                b.x + s * half * math.cos(math.radians(b.rot_deg)),
                b.y + s * half * math.sin(math.radians(b.rot_deg)),
            )
            for s in (-1, 1)
        ]
        for x, y in ends:
            assert river_dist(x, y) > BANK_HALF - 0.5, (b.name, x, y)
        assert (ends[0][0] - river_x(ends[0][1])) * (ends[1][0] - river_x(ends[1][1])) < 0
        assert half > ICE_HALF


def test_standing_things_are_on_level_ground() -> None:
    p = _plan()
    for it in p.items:
        if it.name not in STANDING:
            continue
        z = p.z_of(it)
        for x, y in _points(it):
            h = p.heights(x, y)
            assert abs(h - z) < 0.7, (it.name, it.x, it.y, h, z)


def test_rocks_touch_the_ground_without_floating_or_sinking() -> None:
    p = _plan()
    for it in p.items:
        if it.name in CLIFFS or it.name.startswith("rock_"):
            z = p.z_of(it)
            if any(
                o is not it
                and o.name in CLIFFS
                and o.z is not None
                and o.z < z
                and overlaps(o.box, it.box)
                for o in p.items
            ):
                continue
            low = min(p.heights(x, y) for x, y in _points(it))
            assert -2.6 < z - low < 0.7, (it.name, it.x, it.y, z, low)


def test_nothing_stands_on_the_ice_except_ice_blocks() -> None:
    for it in _plan().items:
        if it.name in BRIDGES | PEAKS | {"ice_block", "gondola"}:
            continue
        assert river_dist(it.x, it.y) > BANK_HALF - 0.5, (it.name, it.x, it.y)


def test_ropeway_cables_meet_station_and_pylons() -> None:
    p = _plan()
    rw = p.ropeway
    for pts in rw.cables:
        assert abs(pts[0][2] - (p.z_of(rw.station) + STATION_CABLE_Z)) < 0.2
        for pylon, pt in zip(rw.pylons, pts[1:-1], strict=True):
            assert abs(pt[2] - (p.z_of(pylon) + PYLON_CABLE_Z)) < 0.2
            assert abs(pt[0] - pylon.x) < 0.01
    assert cable_ground_gap(p.heights, rw) > 0.5


def test_gondolas_hang_on_a_cable_with_ground_below() -> None:
    p = _plan()
    rw = p.ropeway
    assert 2 <= len(rw.gondolas) <= 3
    for g in rw.gondolas:
        assert g.z is not None
        top = g.z + HOOK_Z
        on = [
            pts
            for pts in rw.cables
            if abs(pts[0][1] - g.y) < 0.01 and pts[0][0] - 0.01 <= g.x <= pts[-1][0]
        ]
        if g.x == rw.station.x:
            assert not on
            continue
        assert on, (g.x, g.y)
        assert p.heights(g.x, g.y) < g.z - GONDOLA_CLEARANCE
        assert top > g.z


def test_cliff_variants_do_not_repeat_three_times() -> None:
    rng = random.Random(3)
    run: list[str] = []
    for _ in range(400):
        run.append(pick_cliff(rng, run))
    assert not any(run[i] == run[i + 1] == run[i + 2] for i in range(len(run) - 2))
    assert set(run) == set(CLIFF_WEIGHTS)
    assert Counter(i.name for i in _plan().items)["cliff_block"] > 5
