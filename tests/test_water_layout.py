from your_package.bl import water_layout as W


def test_river_bands_cover_the_width_with_shallow_edges_and_deep_centre() -> None:
    bands = W.bands(3.6)
    assert bands[0].lo == -3.6 and bands[-1].hi == 3.6
    assert all(a.hi == b.lo for a, b in zip(bands, bands[1:], strict=False))
    assert bands[0].tier == 0 and bands[-1].tier == 0
    assert {b.tier for b in bands} == set(range(len(W.TIER_COLORS)))
    assert len({W.TIER_COLORS[b.tier] for b in bands}) >= 2


def test_pond_rings_shrink_towards_the_centre() -> None:
    scales = W.ring_scales()
    assert scales == sorted(scales, reverse=True) and scales[-1] == 0.0
