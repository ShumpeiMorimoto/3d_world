from your_package.bl.city_layout import (
    AVENUE_HALF,
    SIDEWALK,
    STREET_FACADE_BANNED,
    STREET_FACADE_CYCLE,
    STREET_HALF,
    Rect,
    plan_city,
)

PLAN = plan_city(11)
AVENUE = Rect(-AVENUE_HALF, -1e4, AVENUE_HALF, 1e4)
STREET = Rect(-1e4, -STREET_HALF, 1e4, STREET_HALF)


def test_blocks_clear_of_central_roads_and_each_other() -> None:
    for b in PLAN.blocks:
        assert not b.rect.grow(SIDEWALK - 1e-3).overlaps(AVENUE)
        assert not b.rect.grow(SIDEWALK - 1e-3).overlaps(STREET)
    for i, a in enumerate(PLAN.blocks):
        for b in PLAN.blocks[i + 1 :]:
            assert not a.rect.grow(SIDEWALK).overlaps(b.rect.grow(SIDEWALK), eps=1e-3)


def test_towers_inside_lots_and_never_overlap() -> None:
    for t in PLAN.towers:
        assert t.block.rect.contains(t.lot)
        for tier in t.tiers:
            assert t.lot.contains(tier.rect)
            assert not tier.rect.overlaps(AVENUE) and not tier.rect.overlaps(STREET)
        for a, b in zip(t.tiers, t.tiers[1:], strict=False):
            assert a.rect.contains(b.rect)
            assert a.z1 <= b.z0 + 1e-6
        for u in t.roof_units:
            assert t.tiers[-1].rect.contains(u.rect)
    for i, a in enumerate(PLAN.towers):
        for b in PLAN.towers[i + 1 :]:
            assert not a.tiers[0].rect.overlaps(b.tiers[0].rect)


def test_central_blocks_have_three_to_five_towers_40_to_160m() -> None:
    central = [b for b in PLAN.blocks if b.central]
    assert len(central) == 4
    for b in central:
        towers = [t for t in PLAN.towers if t.block is b]
        assert 3 <= len(towers) <= 5
        assert {t.facade for t in towers} <= set(STREET_FACADE_CYCLE)
        assert not {t.facade for t in towers} & set(STREET_FACADE_BANNED)
        assert all(40.0 <= t.height <= 160.0 for t in towers)


def test_blocks_along_central_roads_use_modern_facades() -> None:
    for t in PLAN.towers:
        if t.block.nx == 0 or t.block.ny == 0:
            assert t.facade in STREET_FACADE_CYCLE
            assert t.facade not in STREET_FACADE_BANNED


def test_street_sides_touch_block_edge() -> None:
    for t in PLAN.towers:
        assert len(t.street_sides) >= 1
        for s in t.street_sides:
            edge = {"W": t.lot.x0, "E": t.lot.x1, "S": t.lot.y0, "N": t.lot.y1}[s]
            ref = {
                "W": t.block.rect.x0,
                "E": t.block.rect.x1,
                "S": t.block.rect.y0,
                "N": t.block.rect.y1,
            }[s]
            assert abs(edge - ref) < 1e-6


def test_furniture_stays_on_sidewalks() -> None:
    assert PLAN.furniture
    for f in PLAN.furniture:
        p = Rect(f.x - 0.1, f.y - 0.1, f.x + 0.1, f.y + 0.1)
        assert not p.overlaps(Rect(-AVENUE_HALF, -1e4, AVENUE_HALF, 1e4))
        assert not p.overlaps(Rect(-1e4, -STREET_HALF, 1e4, STREET_HALF))
        assert not any(p.overlaps(t.lot) for t in PLAN.towers)
