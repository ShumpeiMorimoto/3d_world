import math
from collections import Counter
from functools import lru_cache

from your_package.bl.cove_pier import DECK_ABOVE_WATER
from your_package.bl.cove_plan import Plan, plan_cove
from your_package.bl.cove_terrain import WATER_Z
from your_package.bl.cove_types import DRAFT, SIZES, SOLID, STANDING, Item
from your_package.bl.footprint import Box, corners, overlaps

ROCK_WALL = ("cliff_block", "cliff_block_b", "cliff_block_c", "sea_arch")


@lru_cache(maxsize=1)
def _plan() -> Plan:
    return plan_cove()


def _shrunk(b: Box, by: float) -> Box:
    return Box(b.x, b.y, b.rot_deg, b.w - by, b.d - by)


def _points(it: Item) -> list[tuple[float, float]]:
    b = it.box
    return [(b.x, b.y), *corners(b)]


def test_every_asset_is_used() -> None:
    assert set(i.name for i in _plan().items) == set(SIZES)


def test_solids_do_not_overlap() -> None:
    solids = [i for i in _plan().items if i.name in SOLID]
    bad = [
        (a.name, b.name)
        for k, a in enumerate(solids)
        for b in solids[k + 1 :]
        if overlaps(_shrunk(a.box, 0.3), _shrunk(b.box, 0.3))
    ]
    assert not bad, bad


def test_standing_things_are_on_land_and_level() -> None:
    p = _plan()
    for it in p.items:
        if it.name not in STANDING:
            continue
        z = p.z_of(it)
        for x, y in _points(it):
            h = p.heights(x, y)
            assert h > WATER_Z + 0.1, (it.name, it.x, it.y, h)
            assert abs(h - z) < 0.7, (it.name, it.x, it.y, h, z)


def test_ships_float_in_deep_enough_water() -> None:
    p = _plan()
    for it in p.items:
        if it.name not in DRAFT:
            continue
        need = DRAFT[it.name] + (0.4 if it.name != "raft" else 0.3)
        for x, y in _points(it):
            assert WATER_Z - p.heights(x, y) >= need, (it.name, x, y)


def test_pier_runs_from_beach_to_sea() -> None:
    p = _plan()
    segs = sorted((i for i in p.items if i.name == "pier_straight"), key=lambda i: -i.y)
    deck_z = WATER_Z + DECK_ABOVE_WATER
    land = segs[0]
    assert p.heights(land.x, land.y + 3.0) >= deck_z - 0.3
    ys = [s.y for s in segs]
    assert all(abs((a - b) - 6.0) < 1e-6 for a, b in zip(ys, ys[1:], strict=False))
    end = next(i for i in p.items if i.name == "pier_end")
    assert WATER_Z - p.heights(end.x, end.y) > 2.0
    assert all(s.z == end.z for s in segs)


def test_things_touch_the_ground() -> None:
    p = _plan()
    for it in p.items:
        if it.z is not None or it.name in ROCK_WALL:
            continue
        assert -0.8 <= it.dz <= 0.0, it
        h = p.heights(it.x, it.y)
        assert h > WATER_Z - 2.0, (it.name, it.x, it.y, h)


def test_fixed_height_things_sit_on_terrain() -> None:
    p = _plan()
    for it in p.items:
        if (
            it.z is None
            or it.name in DRAFT
            or it.name.startswith("pier")
            or it.name in ("sea_arch", "bridge_wood")
        ):
            continue
        h = p.heights(it.x, it.y)
        expected = it.z + (1.6 if it.name == "cliff_stairs" else 0.0)
        assert abs(h - expected) < 1.3, (it.name, it.x, it.y, h, expected)


def test_counts_are_plausible() -> None:
    c = Counter(i.name for i in _plan().items)
    assert c["tavern"] == 1 and c["galleon"] == 1 and c["lighthouse"] == 1
    assert c["hut_a"] + c["hut_b"] >= 8
    assert sum(c[n] for n in ("palm_lean", "palm_straight")) >= 30
    assert math.isfinite(sum(i.x for i in _plan().items))


def test_bridge_spans_a_ravine_between_two_banks() -> None:
    p = _plan()
    br = next(i for i in p.items if i.name == "bridge_wood" and i.z is not None)
    assert br.z is not None
    ux, uy = br.right
    assert br.z - p.heights(br.x, br.y) > 3.0
    for s in (-1, 1):
        assert abs(p.heights(br.x + s * ux * 4.3, br.y + s * uy * 4.3) - br.z) < 1.0


def test_cliff_blocks_mix_variants_without_adjacent_repeats() -> None:
    import random

    from your_package.bl import cove_nature

    for ring in (0, 1):
        rng = random.Random(3)
        seq: list[str] = []
        prev = None
        for _ in range(60):
            prev = cove_nature.pick_block(rng, ring, prev)
            seq.append(prev)
        assert set(seq) == set(cove_nature.BLOCK_NAMES)
        assert all(a != b for a, b in zip(seq, seq[1:], strict=False))


def test_plan_uses_all_cliff_variants() -> None:
    names = Counter(i.name for i in _plan().items)
    assert all(names[n] >= 8 for n in ROCK_WALL[:3]), names
