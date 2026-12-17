import math
from functools import lru_cache

from your_package.bl.footprint import Box, corners, distance, overlaps
from your_package.bl.jungr_jungle import TRUNK, seg_distance
from your_package.bl.jungr_plan import Plan, plan_jungle
from your_package.bl.jungr_terrain import river_dist, river_x, water_half
from your_package.bl.jungr_types import (
    BRIDGES,
    CLIFFS,
    PYRAMID,
    PYRAMID_Z,
    SIZES,
    SOLID,
    STANDING,
    TREES,
    VINES,
    WALLS,
    Item,
)


@lru_cache(maxsize=1)
def _plan() -> Plan:
    return plan_jungle()


def _points(it: Item) -> list[tuple[float, float]]:
    b = it.box
    return [(b.x, b.y), *corners(b)]


def _shrunk(b: Box, by: float) -> Box:
    return Box(b.x, b.y, b.rot_deg, b.w - by, b.d - by)


def _in_plaza(x: float, y: float) -> bool:
    return distance(x, y, _plan().plaza) < 0.0


def test_every_asset_is_used() -> None:
    assert {i.name for i in _plan().items} == set(SIZES)


def test_pyramid_tiers_are_stacked_on_one_axis() -> None:
    parts = {i.name: i for i in _plan().items if i.name in PYRAMID}
    assert set(parts) == set(PYRAMID)
    for name, z in zip(PYRAMID, PYRAMID_Z, strict=True):
        assert (parts[name].x, parts[name].y) == (parts[PYRAMID[0]].x, parts[PYRAMID[0]].y)
        assert parts[name].rot_deg == 0.0
        assert parts[name].z == z


def test_solids_do_not_overlap() -> None:
    solids = [
        i
        for i in _plan().items
        if i.name in SOLID and i.name not in CLIFFS | {"ledge_falls"} and i.name not in PYRAMID[1:]
    ]
    bad = [
        (a.name, b.name)
        for k, a in enumerate(solids)
        for b in solids[k + 1 :]
        if not (a.name in WALLS and b.name in WALLS)
        and overlaps(_shrunk(a.box, 0.3), _shrunk(b.box, 0.3))
    ]
    assert not bad, bad


def test_nothing_stands_in_the_river() -> None:
    for it in _plan().items:
        if (
            it.name
            in BRIDGES
            | CLIFFS
            | {"ledge_falls", "canoe", "lily_pad", "reeds", "rock_moss_s", "rock_moss_m"}
            | TREES
        ):
            continue
        pts = _points(it) if it.name in SOLID else [(it.x, it.y)]
        for x, y in pts:
            assert river_dist(x, y) > water_half(y), (it.name, it.x, it.y)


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
            assert river_dist(x, y) > water_half(y) - 0.3, (b.name, x, y)
        assert (ends[0][0] - river_x(ends[0][1])) * (ends[1][0] - river_x(ends[1][1])) < 0
        assert half > water_half(b.y)


def test_trees_keep_off_buildings_paths_river_and_plaza() -> None:
    p = _plan()
    solids = [i for i in p.items if i.name in SOLID and i.name not in CLIFFS]
    trees = [i for i in p.items if i.name in TREES]
    inside = 0
    for t in trees:
        if _in_plaza(t.x, t.y):
            inside += 1
            continue
        assert river_dist(t.x, t.y) > water_half(t.y) + 2.0, (t.name, t.x, t.y)
        assert distance(t.x, t.y, p.avenue) > 0.0, (t.name, t.x, t.y)
        for s in solids:
            assert distance(t.x, t.y, s.box) > TRUNK[t.name], (t.name, s.name, t.x, t.y)
        for seg in p.trails:
            assert seg_distance(t.x, t.y, seg) > TRUNK[t.name], (t.name, t.x, t.y)
    assert 3 <= inside <= 6, inside
    assert len(trees) > 1000


def test_standing_things_are_on_level_ground() -> None:
    p = _plan()
    for it in p.items:
        if it.name not in STANDING or it.name in {*PYRAMID[1:], "stairs_grand"}:
            continue
        z = p.z_of(it)
        for x, y in _points(it):
            h = p.heights(x, y)
            assert abs(h - z) < 0.9 or it.name in {"treasury_entrance"}, (it.name, it.x, it.y, h, z)


def test_rocks_touch_the_ground_without_floating_or_sinking() -> None:
    p = _plan()
    for it in p.items:
        if it.name.startswith("rock_moss") or it.name in CLIFFS:
            z = p.z_of(it)
            low = min(p.heights(x, y) for x, y in _points(it))
            assert (it.name in CLIFFS or z - low > -2.8) and z - low < 0.9, (it.name, it.x, it.y)


def test_plants_and_props_are_not_buried_or_floating() -> None:
    p = _plan()
    for it in p.items:
        if it.name in TREES or it.name in VINES or it.name in {"lily_pad", "canoe"}:
            continue
        if it.z is not None or it.name in SOLID:
            continue
        assert abs(it.dz) < 1.0, it


def test_same_species_trees_are_not_neighbours() -> None:
    trees = [i for i in _plan().items if i.name in TREES]
    cells: dict[tuple[int, int], list[Item]] = {}
    for t in trees:
        cells.setdefault((int(t.x // 8), int(t.y // 8)), []).append(t)
    for t in trees:
        cx, cy = int(t.x // 8), int(t.y // 8)
        for i in range(cx - 1, cx + 2):
            for j in range(cy - 1, cy + 2):
                for o in cells.get((i, j), ()):
                    if o is not t and math.hypot(o.x - t.x, o.y - t.y) < 6.0:
                        assert o.name != t.name, (t, o)


def test_lily_pads_float_on_the_water() -> None:
    for it in _plan().items:
        if it.name == "lily_pad":
            assert river_dist(it.x, it.y) < water_half(it.y)
