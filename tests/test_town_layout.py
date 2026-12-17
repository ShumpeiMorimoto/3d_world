import math

from your_package.bl import frontage_layout, parked_cars, street_furniture
from your_package.bl.footprint import corners, distance, overlaps
from your_package.bl.town_grid import ROAD_HALF, X_HALF, Y_HALF, road_rects

SEEDS = (1, 11, 42)


def _inside_road(x: float, y: float, margin: float = 0.0) -> bool:
    return any(
        r.x0 - margin < x < r.x1 + margin and r.y0 - margin < y < r.y1 + margin
        for r in road_rects()
    )


def test_lots_stay_off_roads_and_sidewalks():
    for seed in SEEDS:
        for lot in frontage_layout.layout(seed):
            in_town = abs(lot.box.x) < X_HALF and abs(lot.box.y) < Y_HALF
            margin = 3.9 if in_town else -0.05
            assert not any(_inside_road(x, y, margin) for x, y in corners(lot.box)), lot


def test_lots_never_overlap_and_neighbours_differ():
    for seed in SEEDS:
        lots = frontage_layout.layout(seed)
        assert len(lots) > 60
        for i, a in enumerate(lots):
            for b in lots[i + 1 :]:
                assert not overlaps(a.box, b.box, 0.2)
                near = math.hypot(a.box.x - b.box.x, a.box.y - b.box.y) < 12.0
                assert not (near and a.spec.name == b.spec.name)


def test_parked_cars_stay_in_road_and_apart():
    for seed in SEEDS:
        cars = parked_cars.plan_cars(seed)
        assert len(cars) > 15
        for i, a in enumerate(cars):
            assert all(_inside_road(x, y, 0.05) for x, y in corners(a.box))
            for b in cars[i + 1 :]:
                assert not overlaps(a.box, b.box, 0.3)


def test_street_props_avoid_buildings_and_roadway():
    for seed in SEEDS:
        lots = frontage_layout.layout(seed)
        for p in street_furniture.plan_furniture(seed, lots):
            assert all(distance(p.x, p.y, lot.box) > 0.3 for lot in lots)
            assert not (p.kind != "signal" and _inside_road(p.x, p.y, -0.01)), p
    assert ROAD_HALF == 4.0
